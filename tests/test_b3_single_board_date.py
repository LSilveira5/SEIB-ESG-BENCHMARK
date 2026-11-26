"""Regras B3 v0.4 (motor 0.12.0): G01 e G03 do mesmo conselho (`single_board_date`).

Origem: auditoria da v0.14 (V14-02) e decisão do usuário de 2026-11-19. A lista de membros (7.3) da última versão
do FRE de um ano-ref é atualizada depois da assembleia do ano seguinte; a tabela de gênero (7.1D) não.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import polars as pl

from seib.scoring import b3_rules
from seib.scoring.b3_rules import build_rows, load_rules

ROOT = Path(__file__).resolve().parents[1]
V03 = ROOT / "config/scoring/b3_fre_rules_v0.3.yaml"
V04 = ROOT / "config/scoring/b3_fre_rules_v0.4.yaml"
G01_STEM = "partial:Conselho de Administração|cargo="
G03_STEM = "partial:Conselho de Administração - Efetivos|genero="


def _obs(ent, ind, ref, ver, received: date, cats: dict[str, float]) -> list[dict]:
    stem = G01_STEM if ind == "G01" else G03_STEM
    flag = f"FRE ano-ref {ref} versão {ver} recebida em {received.isoformat()}"
    return [
        {
            "version_id": f"{ent}-{ind}-{ref}-{c}",
            "entity_id": ent,
            "indicator_id": ind,
            "period_end": received,
            "period_type": "instant",
            "perimeter": stem + c,
            "value_normalized": float(n),
            "value_text": None,
            "comparability_flags": json.dumps([flag], ensure_ascii=False),
            "evidence_location": None,
            "is_current": True,
            "verification_status": "unverified",
            "in_conflict": False,
            "source_id": "cvm-fre",
            "basis": "na",
        }
        for c, n in cats.items()
    ]


def _board(ent, ref, ver, received, independents, others, women, men):
    return _obs(
        ent,
        "G01",
        ref,
        ver,
        received,
        {
            "27 - Conselho de Adm. Independente (Efetivo)": independents,
            "22 - Conselho de Administração (Efetivo)": others,
        },
    ) + _obs(ent, "G03", ref, ver, received, {"Feminino": women, "Masculino": men})


def _frame() -> pl.DataFrame:
    rows = []
    # a: lista de 2025 atualizada depois da assembleia (9 membros), tabela de gênero antiga (8); ano-ref 2026 com 9
    rows += _board("a", 2025, 18, date(2026, 5, 25), 4, 5, 1, 7)
    rows += _board("a", 2026, 8, date(2026, 9, 22), 4, 5, 1, 8)
    # b: totais iguais no próprio ano-ref
    rows += _board("b", 2025, 3, date(2026, 5, 10), 2, 4, 2, 4)
    rows += _board("b", 2026, 1, date(2026, 6, 1), 2, 4, 3, 3)
    # c: totais diferentes e nenhum ano-ref seguinte
    rows += _board("c", 2025, 2, date(2026, 5, 12), 3, 4, 1, 4)
    # d: totais diferentes e ano-ref seguinte com outro total
    rows += _board("d", 2025, 2, date(2026, 5, 12), 3, 4, 1, 4)
    rows += _board("d", 2026, 1, date(2026, 6, 2), 3, 5, 2, 4)
    return pl.DataFrame(rows)


def _rows(path):
    rules, _ = load_rules(path)
    out, _notes = build_rows(rules, ["a", "b", "c", "d"], _frame())
    return rules, {(r.indicator_id, r.entity_id, r.fiscal_year): r for r in out}


def test_v04_is_v03_plus_the_single_date_switch():
    r3, _ = load_rules(V03)
    r4, _ = load_rules(V04)
    assert (r3.single_board_date, r4.single_board_date) == (False, True) and r4.version == "0.4.0"
    d3, d4 = r3.model_dump(), r4.model_dump()
    for d in (d3, d4):
        d.pop("version")
        d.pop("single_board_date")
    assert d3 == d4


def test_v03_keeps_mixed_dates():
    _, rows = _rows(V03)
    g03 = rows[("G03", "a", 2025)]
    assert g03.status == "use" and g03.numerator_version_ids == ["a-G03-2025-Feminino"]
    assert not any("DATA ÚNICA" in f for f in g03.flags)
    assert rows[("G03", "c", 2025)].status == "use"


def test_v04_takes_the_gender_table_of_the_same_board():
    rules, rows = _rows(V04)
    g03 = rows[("G03", "a", 2025)]
    assert g03.status == "use"
    assert g03.numerator_version_ids == ["a-G03-2026-Feminino"]  # 1 de 9, não 1 de 8
    assert sorted(g03.denominator_version_ids) == ["a-G03-2026-Feminino", "a-G03-2026-Masculino"]
    assert any(f.startswith(f"DATA ÚNICA (regras B3 {rules.version})") and "9" in f and "8" in f for f in g03.flags)
    assert rows[("G01", "a", 2025)].numerator_version_ids == ["a-G01-2025-27 - Conselho de Adm. Independente (Efetivo)"]
    # o ano seguinte continua com a sua própria tabela
    assert rows[("G03", "a", 2026)].numerator_version_ids == ["a-G03-2026-Feminino"]


def test_v04_leaves_consistent_companies_alone():
    _, rows = _rows(V04)
    g03 = rows[("G03", "b", 2025)]
    assert g03.status == "use" and g03.numerator_version_ids == ["b-G03-2025-Feminino"]
    assert not any("DATA ÚNICA" in f for f in g03.flags)


def test_v04_excludes_when_no_table_matches_the_board():
    _, rows = _rows(V04)
    for ent, tail in (("c", "sem tabela"), ("d", "com 6")):
        g03 = rows[("G03", ent, 2025)]
        assert g03.status == "exclude" and "mesmo conselho" in g03.exclusion_reason
        assert any("DATA ÚNICA" in f and f.endswith(tail) for f in g03.flags), g03.flags
        assert rows[("G01", ent, 2025)].status == "use"  # G01 não é afetado


def test_switch_is_off_by_default():
    assert b3_rules.B3Rules.model_fields["single_board_date"].default is False
