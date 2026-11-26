"""Grupo B3 — regras v0.3 (Ciclo 2.1): indicadores exibidos SEM nota a partir de dados abertos da
CVM (FRE e Informe do Código de Governança), regressão da v0.2 e importador `b3_open_data`.
Dados SINTÉTICOS em tmp_path (mesmo laboratório de test_scoring_v03/v04)."""

from __future__ import annotations

import csv
import io
import json
import zipfile
from datetime import date
from pathlib import Path

import polars as pl
import pytest
import yaml
from pydantic import ValidationError

from seib.pipeline import b3_open_data as imp
from seib.scoring import engine, matrix, report
from seib.scoring.b3_rules import B3Rules, build_data_only, load_rules

from .conftest import ROOT
from .test_scoring import registry  # noqa: F401  (fixture)
from .test_scoring_v03 import _b3_lab
from .test_scoring_v04 import lab4  # noqa: F401  (fixture)

V02 = ROOT / "config/scoring/b3_fre_rules_v0.2.yaml"
V03 = ROOT / "config/scoring/b3_fre_rules_v0.3.yaml"
G = "b3_adjusted"
FL24 = "FRE ano-ref 2024 versão 3 recebida em 2025-05-10"
FL25_OLD = "FRE ano-ref 2025 versão 1 recebida em 2025-05-30"
FL25 = "FRE ano-ref 2025 versão 7 recebida em 2026-05-15"


# ============================================================================ arquivo de regras
def test_v03_keeps_v02_rules_literally_and_adds_only_data_only():
    v2 = yaml.safe_load(V02.read_text(encoding="utf-8"))
    v3 = yaml.safe_load(V03.read_text(encoding="utf-8"))
    for k in ("rules", "partial_pillar", "year_attribution", "group", "source_id", "basis", "status"):
        assert v3[k] == v2[k], k
    assert set(v3) - set(v2) == {"data_only"}
    rules, _ = load_rules(V03)
    assert all(r.direction == "none" for r in rules.data_only.values())  # nunca nota
    assert rules.partial_pillar.indicators == ["G01", "G03"]  # agregado inalterado
    assert not set(rules.data_only) & set(rules.rules)
    v2r, _ = load_rules(V02)
    assert v2r.data_only == {}  # v0.2: nada novo


@pytest.mark.parametrize(
    "patch, msg",
    [
        ({"direction": "higher_is_better"}, "direction"),
        ({"kind": "proxy", "of_indicator": "S08"}, "of_indicator"),  # id PX-S09-... ≠ S08
        ({"method": "share_of_counts", "numerator_regex": None}, "numerator_regex"),
    ],
)
def test_data_only_rule_validation(patch, msg):
    doc = yaml.safe_load(V03.read_text(encoding="utf-8"))
    doc["data_only"]["PX-S09-NEGROS"].update(patch)
    with pytest.raises(ValidationError, match=msg):
        B3Rules.model_validate(doc)


# ============================================================================ laboratório B3
def _fre(lab, e, ind, stem, key, cats, flag, pend, unit="empregados (headcount)"):
    for c, n in cats:
        lab.add(
            e,
            ind,
            n,
            unit=unit,
            ptype="instant",
            pend=pend,
            source="cvm-fre",
            flags=[flag],
            perimeter=f"{stem}|{key}={c}" if key else stem,
        )


def _board_basics(lab, e, d, fl):
    """G01/G03 mínimos (para o grupo existir como na v0.2)."""
    for g, n in (("Feminino", 2), ("Masculino", 4)):
        lab.add(
            e,
            "G03",
            n,
            unit="membros",
            ptype="instant",
            pend=d,
            source="cvm-fre",
            flags=[fl],
            perimeter=f"partial:Conselho de Administração - Efetivos|genero={g}",
        )
    for c, n in (("22 - Conselho de Administração (Efetivo)", 4), ("27 - Conselho de Adm. Independente (Efetivo)", 2)):
        lab.add(
            e,
            "G01",
            n,
            unit="membros",
            ptype="instant",
            pend=d,
            source="cvm-fre",
            flags=[fl],
            perimeter=f"partial:Conselho de Administração|cargo={c}",
        )


def _populate(lab):
    b3 = _b3_lab(lab)  # r0..r3 no grupo B3; "a" é a focal
    d25 = date(2026, 5, 15)
    for i, e in enumerate(["a", *b3]):
        _board_basics(lab, e, d25, FL25)
        if e == "r3":
            continue  # r3 sem dados novos -> linhas `missing`, nunca zero
        # S07/S01 (seção 10, ano-ref 2025 -> exercício 2024); categorias repetidas nos dois recortes
        sr = 30 if e == "r2" else 0
        for stem, fem, mas in (("partial:Liderança", 2 + i, 8), ("partial:Não-liderança", 50, 40 + i)):
            _fre(
                lab,
                e,
                "S07",
                stem,
                "genero",
                [("Feminino", fem), ("Masculino", mas), ("Sem resposta", sr)],
                FL25,
                date(2024, 12, 31),
            )
            tot = fem + mas + sr + (1 if e == "r1" and stem == "partial:Liderança" else 0)  # r1: tabelas divergem
            _fre(lab, e, "S01", stem, "regiao", [("Sudeste", tot - 5), ("Sul", 5)], FL25, date(2024, 12, 31))
            _fre(
                lab,
                e,
                "S09",
                stem,
                "raca",
                [("Branco", 6), ("Preto", 2), ("Pardo", 2), ("Sem resposta", 0)],
                FL25,
                date(2024, 12, 31),
            )
        # versão antiga do mesmo ano-ref: deve ser ignorada (S07 da versão 1 = 100% mulheres)
        if e == "a":
            _fre(
                lab,
                e,
                "S07",
                "partial:Liderança",
                "genero",
                [("Feminino", 9), ("Masculino", 0)],
                FL25_OLD,
                date(2023, 12, 31),
            )
        # diretoria e conselho (seção 7, ano-ref 2025)
        _fre(lab, e, "S08", "partial:Diretoria", "genero", [("Feminino", 1), ("Masculino", 3)], FL25, d25, "membros")
        _fre(
            lab,
            e,
            "G02",
            "partial:Conselho de Administração - Efetivos",
            "raca",
            [("Branco", 6), ("Pardo", 0 if e == "r0" else 1)],
            FL25,
            d25,
            "membros",
        )
        # G06: contagens por data de início do primeiro mandato (+1 sem data em r2)
        cats = [("2016-05-15", 2), ("2024-05-15", 2)] + ([("não informado", 1)] if e == "r2" else [])
        _fre(
            lab,
            e,
            "G06",
            "partial:Conselho de Administração - Efetivos",
            "inicio_primeiro_mandato",
            cats,
            FL25,
            d25,
            "membros (contagem de linhas)",
        )
        lab.add(
            e,
            "G10",
            40.0 + 10 * i,
            unit="% do total de ações",
            ptype="instant",
            pend=d25,
            source="cvm-fre",
            flags=[FL25],
            perimeter="partial:ações em circulação (free float)",
        )
        # item 8 (exercício 2024)
        rem = {
            "max_min_media.Valor_Maior_Remuneracao": 0.0 if e == "r0" else 1_000_000.0 * (i + 1),
            "total_orgao.Total_Remuneracao_Orgao": 1000.0,
            "total_orgao.Bonus": 200.0,
            "total_orgao.Participacao_Resultados": 100.0,
            "total_orgao.Participacao_Reunioes": 0.0,
            "total_orgao.Comissoes": 0.0,
            "total_orgao.Outros_Valores_Variaveis": 0.0,
            "total_orgao.Baseada_Acoes": 300.0,
        }
        if e == "r2":
            rem.pop("total_orgao.Comissoes")  # campo ausente -> métrica ausente
        for f, v in rem.items():
            lab.add(
                e,
                "CTX-REM-FRE-ITEM",
                v,
                unit="BRL",
                currency="BRL",
                source="cvm-fre",
                year=2024,
                perimeter=f"partial:Diretoria Estatutária|campo={f}",
                flags=["FRE ano-ref 2025 versão 7 recebida em 2026-05-15"],
            )
        # Informe do Código de Governança (exercício 2024)
        answers = {
            "2.3.1": "Sim",
            "4.1.1": "Parcialmente" if e == "r1" else "Sim",
            "5.1.3": "Não",
            "1.1.1": "Não se Aplica",
            "3.4.1": "Sim",
        }
        for item, ans in answers.items():
            lab.add(
                e,
                "CTX-CGVN-PRACTICE",
                None,
                vtype="categorical",
                vtext=ans,
                source="cvm-cgvn",
                year=2024,
                perimeter=f"partial:Informe do Código de Governança|item={item}",
            )
    # ano posterior ao último exercício encerrado (2025): fotografia em curso
    _fre(
        lab,
        "a",
        "G06",
        "partial:Conselho de Administração - Efetivos",
        "inicio_primeiro_mandato",
        [("2020-01-01", 3)],
        "FRE ano-ref 2026 versão 2 recebida em 2026-09-01",
        date(2026, 9, 1),
        "membros (contagem de linhas)",
    )
    lab.commit()
    return b3


def _run(lab, tmp_path, path):
    rules, rid = load_rules(path)
    return engine.run(
        lab.paths, lab.registry, lab.bundle(), controversies_path=tmp_path / "x.jsonl", b3_rules=(rules, rid)
    )


def _val(res, ind, e, year):
    t = res.tables["b3_indicator_values"].filter(
        (pl.col("indicator_id") == ind) & (pl.col("entity_id") == e) & (pl.col("fiscal_year") == year)
    )
    assert t.height == 1, t
    return t.row(0, named=True)


@pytest.fixture
def b3res(lab4, tmp_path):  # noqa: F811
    _populate(lab4)
    return lab4, _run(lab4, tmp_path, V03)


# ============================================================================ regressão da v0.2
def test_v02_regression_b3_output_unchanged_by_v03(lab4, tmp_path):  # noqa: F811
    _populate(lab4)
    r2 = _run(lab4, tmp_path, V02)
    r3 = _run(lab4, tmp_path, V03)
    assert "b3_indicator_values" not in r2.tables  # v0.2 não gera a tabela nova
    assert "b3_indicator_values" in r3.tables
    for name in ("indicator_scores", "pillar_scores", "rankings", "esg_performance", "in_progress_indicator_values"):
        a, b = r2.tables[name], r3.tables[name]
        if "group_id" in a.columns:
            a, b = a.filter(pl.col("group_id") == G), b.filter(pl.col("group_id") == G)
        cols = [c for c in a.columns if c not in ("flags",)]
        assert a.select(cols).sort(cols).equals(b.select(cols).sort(cols)), name
        if "flags" in a.columns:  # flags só diferem pela versão citada da regra
            fa = a.sort(cols)["flags"].fill_null("").str.replace_all("0.2.0", "V", literal=True)
            fb = b.sort(cols)["flags"].fill_null("").str.replace_all("0.3.0", "V", literal=True)
            assert fa.equals(fb), name
    assert set(r3.tables["indicator_scores"].filter(pl.col("group_id") == G)["indicator_id"]) <= {
        "G01",
        "G03",
        "G07",
        "S08",
    }


# ============================================================================ cada regra nova
def test_s07_sums_both_positions_and_excludes_no_answer(b3res):
    lab, res = b3res
    a = _val(res, "S07", "a", 2024)  # (2 + 50) ÷ (2+8 + 50+40) — versão 7, não a 1
    assert a["value_num"] == pytest.approx(100 * 52 / 100) and a["year_basis"] == "fre_reference_year_minus_1"
    assert a["status"] == "value" and a["direction"] == "none" and a["publication_state"] == "data_only_no_score"
    assert "2 versões no ano; usada a mais recente" in a["flags"]  # versão 1 do mesmo ano-ref ignorada
    r2 = _val(res, "S07", "r2", 2024)  # 'Sem resposta' fora do denominador, com marca
    assert r2["value_num"] == pytest.approx(100 * (5 + 50) / (5 + 8 + 50 + 43)) and "ENTIDADE MARCADA" in r2["flags"]
    m = _val(res, "S07", "r3", 2024)
    assert m["status"] == "missing" and m["value_num"] is None and "não é zero" in m["exclusion_reason"]


def test_s01_headcount_and_cross_check_between_tables(b3res):
    _, res = b3res
    assert _val(res, "S01", "a", 2024)["value_num"] == 100.0
    r1 = _val(res, "S01", "r1", 2024)
    assert r1["value_num"] == 105.0 and "105 (S01) × 104 (S07)" in r1["flags"]  # tabelas divergem
    assert "total diverge" not in (_val(res, "S01", "r0", 2024)["flags"] or "")


def test_proxies_race_and_board(b3res):
    _, res = b3res
    assert _val(res, "PX-S09-NEGROS", "a", 2024)["value_num"] == pytest.approx(100 * 8 / 20)
    g02 = _val(res, "PX-G02-NEGROS", "r0", 2025)  # conselho completo, ninguém na categoria -> 0%
    assert g02["value_num"] == 0.0 and g02["status"] == "value" and g02["year_basis"] == "fre_reference_year"
    assert _val(res, "PX-S08-DIRETORIA", "a", 2025)["value_num"] == pytest.approx(25.0)
    assert _val(res, "PX-G10-FREEFLOAT", "r2", 2025)["value_num"] == pytest.approx(70.0)


def test_g06_mean_tenure_from_delivery_date_and_unknown_dates(b3res):
    _, res = b3res
    a = _val(res, "G06", "a", 2025)
    exp = (
        (2 * (date(2026, 5, 15) - date(2016, 5, 15)).days + 2 * (date(2026, 5, 15) - date(2024, 5, 15)).days)
        / 4
        / 365.25
    )
    assert a["value_num"] == pytest.approx(exp) and a["kind"] == "indicator"
    r2 = _val(res, "G06", "r2", 2025)
    assert r2["value_num"] == pytest.approx(exp) and "sem data de início do primeiro mandato" in r2["flags"]
    prog = _val(res, "G06", "a", 2026)  # ano em curso: valor sem estatística nem ordem
    assert prog["publication_state"] == "in_progress_not_published" and prog["order_desc"] is None
    assert prog["group_median"] is None


def test_remuneration_zero_is_missing_and_absent_field_is_missing(b3res):
    _, res = b3res
    assert _val(res, "CTX-REM-DIR-MAX", "r1", 2024)["value_num"] == 3_000_000.0
    z = _val(res, "CTX-REM-DIR-MAX", "r0", 2024)
    assert z["status"] == "missing" and "zero" in z["exclusion_reason"]
    assert _val(res, "CTX-REM-DIR-VARIABLE-PCT", "a", 2024)["value_num"] == pytest.approx(60.0)
    f = _val(res, "CTX-REM-DIR-VARIABLE-PCT", "r2", 2024)
    assert f["status"] == "missing" and "total_orgao.Comissoes" in f["exclusion_reason"]


def test_cgvn_adherence_and_categorical_proxies(b3res):
    _, res = b3res
    a = _val(res, "CTX-CGVN-ADHERENCE", "a", 2024)  # Sim 3 ÷ (Sim 3 + Não 1); NA fora
    assert a["value_num"] == pytest.approx(75.0) and "Não se Aplica=1" in a["flags"]
    r1 = _val(res, "CTX-CGVN-ADHERENCE", "r1", 2024)
    assert r1["value_num"] == pytest.approx(50.0)  # 'Parcialmente' não é 'Sim'
    p = _val(res, "PX-G09-CGVN", "r1", 2024)
    assert p["value_text"] == "Parcialmente" and p["value_num"] is None and p["order_desc"] is None
    assert p["group_distribution"] == "Parcialmente: 1; Sim: 3" and p["kind"] == "proxy" and p["of_indicator"] == "G09"


def test_descriptive_order_is_labelled_and_never_a_score(b3res):
    _, res = b3res
    t = res.tables["b3_indicator_values"]
    assert "score" not in t.columns and "position" not in t.columns
    ff = t.filter(
        (pl.col("indicator_id") == "PX-G10-FREEFLOAT") & (pl.col("fiscal_year") == 2025) & (pl.col("status") == "value")
    ).sort("entity_id")
    assert ff["order_desc"].to_list() == [4, 3, 2, 1]  # a=40, r0=50, r1=60, r2=70
    assert set(ff["order_note"]) == {
        "ordem DESCRITIVA do maior para o menor valor (1 = maior); não é posição "
        "de desempenho: indicador sem direção, sem nota"
    }
    assert set(ff["n_with_value"]) == {4} and set(ff["n_entities"]) == {5}
    # nenhum indicador novo entra nas notas, no agregado parcial ou nos rankings
    for name in ("indicator_scores", "rankings"):
        df = res.tables[name]
        if "group_id" not in df.columns:
            continue
        df = df.filter(pl.col("group_id") == G)
        col = "indicator_id" if "indicator_id" in df.columns else "ranking"
        assert not set(df[col]) & set(t["indicator_id"]), name
    md = report.markdown(res)
    assert "EXIBIDOS SEM NOTA" in md and "ordem descritiva" in md


def test_dashboard_b3_additive_fields(b3res, tmp_path):
    lab, res = b3res
    report.write(res, lab.paths.gold, tmp_path / "exp")
    matrix.write(res, lab.paths, lab.registry, tmp_path / "exp")
    dash = json.loads((tmp_path / "exp" / "dashboard_data.json").read_text(encoding="utf-8"))
    b3 = dash["b3"]
    assert {"label", "cells", "indicator_scores", "pillars"} <= set(b3)  # campos antigos ficam
    assert {e["entity_id"] for e in b3["entities"]} == {"a", "r0", "r1", "r2", "r3"}
    assert set(b3["entities"][0]) == {"entity_id", "display_name", "subsector"}
    inds = {i["indicator_id"]: i for i in b3["indicators"]}
    assert inds["G01"]["scored"] and inds["G01"]["direction"] == "higher_is_better"
    assert not inds["S07"]["scored"] and inds["S07"]["direction"] == "none" and inds["S07"]["source_table"]
    assert set(inds["S07"]) == {
        "indicator_id",
        "kind",
        "of_indicator",
        "name",
        "unit",
        "direction",
        "scored",
        "source_table",
        "rule_note",
    }
    assert len(b3["values"]) == res.tables["b3_indicator_values"].height


def test_data_only_ignores_rejected_conflicted_and_other_sources(lab4, tmp_path):  # noqa: F811
    _b3_lab(lab4)
    d = date(2026, 5, 15)
    for e in ("a", "r0", "r1", "r2", "r3"):
        _board_basics(lab4, e, d, FL25)
    v = lab4.add(
        "r0",
        "G10",
        55.0,
        unit="%",
        ptype="instant",
        pend=d,
        source="cvm-fre",
        flags=[FL25],
        perimeter="partial:ações em circulação (free float)",
    )
    lab4.reject(v)
    lab4.add(
        "r1",
        "G10",
        66.0,
        unit="%",
        ptype="instant",
        pend=d,
        source="outra-fonte",
        flags=[FL25],
        perimeter="partial:ações em circulação (free float)",
    )
    lab4.add(
        "r2",
        "G10",
        77.0,
        unit="%",
        ptype="instant",
        pend=d,
        source="cvm-fre",
        flags=[FL25],
        perimeter="partial:ações em circulação (free float)",
    )
    lab4.commit()
    res = _run(lab4, tmp_path, V03)
    assert _val(res, "PX-G10-FREEFLOAT", "r0", 2025)["status"] == "missing"
    assert _val(res, "PX-G10-FREEFLOAT", "r1", 2025)["status"] == "missing"
    assert _val(res, "PX-G10-FREEFLOAT", "r2", 2025)["value_num"] == 77.0


def test_build_data_only_is_empty_for_v02():
    rules, _ = load_rules(V02)
    assert build_data_only(rules, ["a"], pl.DataFrame()) == ([], [])


# ============================================================================ importador
def _zip(path: Path, files: dict[str, list[dict]]):
    with zipfile.ZipFile(path, "w") as z:
        for name, rows in files.items():
            buf = io.StringIO()
            w = csv.DictWriter(buf, fieldnames=list(rows[0]), delimiter=";")
            w.writeheader()
            w.writerows(rows)
            z.writestr(name, buf.getvalue().encode("latin-1"))


def test_importer_counts_tenure_without_people_and_uses_latest_version(tmp_path):
    cnpjs = {"00.000.000/0001-00": "e1"}
    idx = [
        {"CNPJ_CIA": "00.000.000/0001-00", "VERSAO": "1", "ID_DOC": "10", "DT_RECEB": "2025-05-01"},
        {"CNPJ_CIA": "00.000.000/0001-00", "VERSAO": "2", "ID_DOC": "11", "DT_RECEB": "2025-08-01"},
        {"CNPJ_CIA": "99.999.999/0001-99", "VERSAO": "9", "ID_DOC": "12", "DT_RECEB": "2025-08-01"},
    ]
    base = {"Nome": "PESSOA X", "CPF": "000.000.000-00", "Data_Posse": "2024-05-01"}
    adm = [
        {
            **base,
            "ID_Documento": "11",
            "Orgao_Administracao": "Pertence apenas ao Conselho de Administração",
            "Cargo_Eletivo_Ocupado": c,
            "Data_Inicio_Primeiro_Mandato": d,
        }
        for c, d in (
            ("22 - Conselho de Administração (Efetivo)", "2020-04-29"),
            ("27 - Conselho de Adm. Independente (Efetivo)", "2020-04-29"),
            ("23 - Conselho de Administração (Suplente)", "2019-01-01"),  # suplente: fora
            ("29 - Outros Conselheiros", "2018-01-01"),  # genérico: fora
            ("20 - Presidente do Conselho de Administração", ""),
        )
    ]  # sem data: 'não informado'
    adm.append(
        {
            **base,
            "ID_Documento": "10",
            "Orgao_Administracao": "Pertence apenas ao Conselho de Administração",
            "Cargo_Eletivo_Ocupado": "22 - Conselho de Administração (Efetivo)",
            "Data_Inicio_Primeiro_Mandato": "2010-01-01",
        }
    )  # versão antiga: fora
    zp = tmp_path / "fre.zip"
    _zip(zp, {"fre_cia_aberta_2025.csv": idx, "fre_cia_aberta_administrador_membro_conselho_fiscal_2025.csv": adm})
    latest = imp.latest_fre_versions(zp, 2025, cnpjs)
    assert latest["e1"]["versao"] == 2 and latest["e1"]["id_doc"] == "11"
    s = imp.Summary()
    rows = imp.board_tenure_rows(zp, 2025, imp.FRE_DOCS[2025], latest, s)
    got = {r["perimeter"].split("=", 1)[1]: r["value_num"] for r in rows}
    assert got == {"2020-04-29": 2.0, "não informado": 1.0}
    blob = json.dumps(rows, ensure_ascii=False)
    assert "PESSOA X" not in blob and "000.000.000-00" not in blob  # nada pessoal além da contagem
    assert all(r["nature"] == "reported" and r["period_end"] == "2025-08-01" for r in rows)
    assert all("FRE ano-ref 2025 versão 2 recebida em 2025-08-01" in r["comparability_flags"] for r in rows)


def test_importer_remuneration_only_closed_year_and_blank_is_absent(tmp_path):
    cnpjs = {"00.000.000/0001-00": "e1"}
    idx = [{"CNPJ_CIA": "00.000.000/0001-00", "VERSAO": "1", "ID_DOC": "10", "DT_RECEB": "2025-05-01"}]
    common = {
        "ID_Documento": "10",
        "Orgao_Administracao": "Diretoria Estatutária",
        "Numero_Membros": "3.00",
        "Numero_Membros_Remunerados": "3.00",
    }
    tot = [
        {
            **common,
            "Data_Inicio_Exercicio_Social": f"{y}-01-01",
            "Data_Fim_Exercicio_Social": f"{y}-12-31",
            **{f: ("" if f == "Comissoes" else "10.00") for f in imp.REM_TOTAL_FIELDS},
        }
        for y in (2023, 2024, 2025)
    ]
    mx = [
        {
            **common,
            "Data_Inicio_Exercicio_Social": "2024-01-01",
            "Data_Fim_Exercicio_Social": "2024-12-31",
            "Valor_Maior_Remuneracao": "5.00",
            "Valor_Menor_Remuneracao": "1.00",
            "Valor_Medio_Remuneracao": "3.00",
        }
    ]
    zp = tmp_path / "fre.zip"
    _zip(
        zp,
        {
            "fre_cia_aberta_2025.csv": idx,
            "fre_cia_aberta_remuneracao_total_orgao_2025.csv": tot,
            "fre_cia_aberta_remuneracao_maxima_minima_media_2025.csv": mx,
        },
    )
    s = imp.Summary()
    rows = imp.remuneration_rows(zp, 2025, imp.FRE_DOCS[2025], imp.latest_fre_versions(zp, 2025, cnpjs), s)
    assert {r["period_end"] for r in rows} == {"2024-12-31"}  # nem 2023 nem a previsão 2025
    fields = {r["perimeter"].split("campo=")[1] for r in rows if r["indicator_id"] == "CTX-REM-FRE-ITEM"}
    assert "total_orgao.Comissoes" not in fields and "max_min_media.Valor_Maior_Remuneracao" in fields
    assert all(r["currency_reported"] == "BRL" for r in rows if r["indicator_id"] == "CTX-REM-FRE-ITEM")
    assert s.skipped["total_orgao.Comissoes: campo vazio"] == 1


def test_importer_cgvn_latest_version_and_blank_answer(tmp_path):
    cnpjs = {"00.000.000/0001-00": "e1"}
    idx = [
        {
            "CNPJ_Companhia": "00.000.000/0001-00",
            "Versao": v,
            "ID_Documento": i,
            "Data_Entrega": d,
            "Data_Inicio_Exercicio_Social": "2024-01-01",
            "Data_Fim_Exercicio_Social": "2024-12-31",
        }
        for v, i, d in (("1", "20", "2025-07-01"), ("2", "21", "2025-08-01"))
    ]
    pr = [
        {"ID_Documento": i, "ID_Item": it, "Pratica_Adotada": a, "Explicacao": "texto longo"}
        for i, it, a in (("20", "2.3.1", "Não"), ("21", "2.3.1", "Sim"), ("21", "4.1.1", ""))
    ]
    zp = tmp_path / "cgvn.zip"
    _zip(zp, {"cgvn_cia_aberta_2025.csv": idx, "cgvn_cia_aberta_praticas_2025.csv": pr})
    s = imp.Summary()
    rows = imp.cgvn_rows(zp, 2025, imp.CGVN_DOCS[2025], cnpjs, s)
    assert [(r["perimeter"], r["value_raw"]) for r in rows] == [
        ("partial:Informe do Código de Governança|item=2.3.1", "Sim")
    ]
    assert rows[0]["period_end"] == "2024-12-31" and rows[0]["value_type"] == "categorical"
    assert "texto longo" not in json.dumps(rows, ensure_ascii=False)  # explicação não copiada
    assert s.skipped["cgvn: resposta vazia"] == 1


def test_importer_entity_map_uses_cnpj_from_registry():
    m = imp.load_cnpj_map(ROOT / "registry")
    assert m["07.594.978/0001-78"] == "smartfit" and m["92.754.738/0001-62"] == "lojas-renner"
    assert len(set(m.values())) == 49
