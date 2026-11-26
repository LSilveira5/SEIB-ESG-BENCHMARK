"""Importação determinística de dados abertos da CVM para o grupo `b3_adjusted` (Ciclo 2.1).

Lê SÓ arquivos já guardados em `data/raw/<source_id>/` (públicos, por SHA-256) e grava, por
entidade, fichas NOVAS de staging com sufixo `.b3v3` (`observations.b3v3.jsonl` e
`documents.b3v3.jsonl`). Não ingere nada: a ingestão (`seib-data ingest`) é do architect.

O que gera (todas `nature: reported`, `extraction_method: structured_import`):

* G06 — contagens de conselheiros efetivos por `Data_Inicio_Primeiro_Mandato` (FRE item 7.3,
  `administrador_membro_conselho_fiscal`), da última versão de cada ano-ref do FRE. Contagem de
  linhas (agregação determinística), nunca nome ou CPF.
* CTX-REM-FRE-ITEM / CTX-REM-FRE-MEMBERS — campos do item 8 (remuneração reconhecida da
  Diretoria Estatutária) do exercício ano-ref − 1, na última versão do ano-ref. A coluna do
  exercício corrente (previsão) e as colunas de exercícios mais antigos ficam fora.
* CTX-CGVN-PRACTICE — resposta (`Pratica_Adotada`) do Informe do Código de Governança, última
  versão do informe de cada exercício (`Data_Fim_Exercicio_Social`).

Regras comuns: entidade identificada por CNPJ (registry), nunca por ticker; campo vazio não gera
observação (ausente não é zero); `0.00` publicado é observação de valor zero.

Uso: `uv run python -m seib.pipeline.b3_open_data [--data-dir DIR] [--dry-run]`.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from seib.pipeline.paths import Paths

SUFFIX = "b3v3"
EXTRACTOR = "seib.pipeline.b3_open_data (data-engineer, Ciclo 2.1)"
# instante do download dos lotes CGVN/META (2026-11-17); fixo para a saída ser reprodutível
COLLECTED_AT = "2026-11-17T15:14:00-03:00"
GROUP = "b3_adjusted"


@dataclass(frozen=True)
class RawDoc:
    document_id: str
    source_id: str
    origin_url: str
    title: str
    reference_period: str
    bytes: int
    doc_type: str = "structured_dataset"

    def local_path(self) -> str:
        return f"data/raw/{self.source_id}/{self.document_id[:2]}/{self.document_id}.zip"

    def staging_row(self) -> dict:
        return {
            "document_id": self.document_id,
            "source_id": self.source_id,
            "origin_url": self.origin_url,
            "title": self.title,
            "doc_type": self.doc_type,
            "issuer_entity_id": None,
            "reference_period": self.reference_period,
            "language": "pt",
            "published_at": None,
            "collected_at": COLLECTED_AT,
            "collected_by": "data-engineer (Ciclo 2.1, b3-open-data)",
            "local_path": self.local_path(),
            "bytes": self.bytes,
            "restriction_level": "internal",
        }


_BASE = "https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC"
# Lotes FRE já existentes (documentos registrados no staging do universo B3; não duplicados aqui)
FRE_DOCS = {
    2024: RawDoc(
        "a88fb746f9754791d110bdec1905de8fda0ce68c00697c5c6bcdd2590495a3d9",
        "cvm-fre",
        f"{_BASE}/FRE/DADOS/fre_cia_aberta_2024.zip",
        "",
        "FRE ano-ref 2024",
        8410569,
    ),
    2025: RawDoc(
        "d2961f8d4a13b289d7e28f1d50ad00ec13f9b5da2e6cba5f16ea8b959eb9a21d",
        "cvm-fre",
        f"{_BASE}/FRE/DADOS/fre_cia_aberta_2025.zip",
        "",
        "FRE ano-ref 2025",
        8513774,
    ),
    2026: RawDoc(
        "1ec3835aa8c953af3526e2c21a9b28c5292f9390ccba053488c9ca0c2331be66",
        "cvm-fre",
        f"{_BASE}/FRE/DADOS/fre_cia_aberta_2026.zip",
        "",
        "FRE ano-ref 2026",
        0,
    ),
}
# Arquivos NOVOS deste ciclo (baixados em 2026-11-17)
CGVN_DOCS = {
    2024: RawDoc(
        "0ca408184f15c58f1513235fbc6790ed64fc165441295d2292001f05204a32e8",
        "cvm-cgvn",
        f"{_BASE}/CGVN/DADOS/cgvn_cia_aberta_2024.zip",
        "CVM dados abertos cgvn_cia_aberta_2024.zip (Informe do Código de Governança; exercício 2023)",
        "Informe CGVN lote 2024 (exercício 2023)",
        4449323,
    ),
    2025: RawDoc(
        "1452c9ead33799afddb34776feb9135d6739a38d4f2fe1887eceb69dd87e2a16",
        "cvm-cgvn",
        f"{_BASE}/CGVN/DADOS/cgvn_cia_aberta_2025.zip",
        "CVM dados abertos cgvn_cia_aberta_2025.zip (Informe do Código de Governança; exercício 2024)",
        "Informe CGVN lote 2025 (exercício 2024)",
        4268180,
    ),
    2026: RawDoc(
        "56c4bbb3738facdf381cc9419af74628fa97d095aaa57110585d5767f6e4be96",
        "cvm-cgvn",
        f"{_BASE}/CGVN/DADOS/cgvn_cia_aberta_2026.zip",
        "CVM dados abertos cgvn_cia_aberta_2026.zip (Informe do Código de Governança; exercício 2025)",
        "Informe CGVN lote 2026 (exercício 2025)",
        4085996,
    ),
}
REFERENCE_DOCS = [  # guardados para reprodutibilidade do inventário; sem observações
    RawDoc(
        "b552814d0d21bd02546acbd7c524212010aa142d83d5fa2f0fff2476466461df",
        "cvm-cgvn",
        f"{_BASE}/CGVN/DADOS/cgvn_cia_aberta_2023.zip",
        "CVM dados abertos cgvn_cia_aberta_2023.zip (Informe do Código de Governança; exercício 2022)",
        "Informe CGVN lote 2023 (exercício 2022)",
        4604756,
    ),
    RawDoc(
        "64bd40014e3f7bb3308def68e93b9e50387104d112c623bc2e8e0b20e93d5b78",
        "cvm-fre",
        f"{_BASE}/FRE/DADOS/fre_cia_aberta_2023.zip",
        "CVM FRE dados abertos fre_cia_aberta_2023.zip (lote anual, todas as companhias)",
        "FRE ano-ref 2023",
        8133296,
    ),
    RawDoc(
        "4e6c3d3ef4d4e9737cbad4c143c8ad11ca3e815c669ea2527da8d3dbe70e1d85",
        "cvm-fre",
        f"{_BASE}/FRE/META/meta_fre_cia_aberta.zip",
        "CVM dicionário de dados do FRE (meta_fre_cia_aberta.zip)",
        "dicionário de dados",
        32148,
        doc_type="other",
    ),
    RawDoc(
        "6ca0940dfa45f294406635c3461644e289ad6fa96a80546d30840026d15bd72b",
        "cvm-cgvn",
        f"{_BASE}/CGVN/META/meta_cgvn_cia_aberta.zip",
        "CVM dicionário de dados do Informe do Código de Governança",
        "dicionário de dados",
        1147,
        doc_type="other",
    ),
]

BOARD_ORG = "Conselho de Administra"
BOARD_EXCLUDE = ("Suplente", "29 - ", "39 - ")  # suplentes e códigos genéricos (como em G01)
REM_ORGAN = "Diretoria Estatutária"
REM_TOTAL_FIELDS = (
    "Total_Remuneracao_Orgao",
    "Salario",
    "Beneficios_Diretos_Indiretos",
    "Participacoes_Comites",
    "Outros_Valores_Fixos",
    "Bonus",
    "Participacao_Resultados",
    "Participacao_Reunioes",
    "Comissoes",
    "Outros_Valores_Variaveis",
    "Pos_emprego",
    "Cessacao_Cargo",
    "Baseada_Acoes",
)
REM_MAX_FIELDS = ("Valor_Maior_Remuneracao", "Valor_Menor_Remuneracao", "Valor_Medio_Remuneracao")
CGVN_STEM = "partial:Informe do Código de Governança"


@dataclass
class Summary:
    observations: Counter = field(default_factory=Counter)
    entities_by_kind: dict[str, set] = field(default_factory=lambda: defaultdict(set))
    skipped: Counter = field(default_factory=Counter)


def _read_csv(zp: Path, name: str) -> list[dict]:
    with zipfile.ZipFile(zp) as z:
        match = [n for n in z.namelist() if n.lower() == name.lower()]
        if not match:
            return []
        with z.open(match[0]) as f:
            return list(csv.DictReader(io.TextIOWrapper(f, encoding="latin-1", newline=""), delimiter=";"))


def _num(x: str | None) -> float | None:
    if x is None or not str(x).strip():
        return None
    try:
        return float(str(x).strip().replace(",", "."))
    except ValueError:
        return None


def load_cnpj_map(registry_root: Path) -> dict[str, str]:
    """CNPJ -> entity_id para as entidades do grupo (peer_group b3_adjusted) e a Smart Fit."""
    out: dict[str, str] = {}
    for fname in ("b3_universe.yaml", "entities.yaml"):
        doc = yaml.safe_load((registry_root / "entities" / fname).read_text(encoding="utf-8"))
        for e in doc["entities"]:
            if e.get("peer_group") != GROUP and e["entity_id"] != "smartfit":
                continue
            for i in e.get("identifiers") or []:
                if i["type"] == "cnpj":
                    out[i["value"]] = e["entity_id"]
    return out


def latest_fre_versions(zp: Path, year: int, cnpjs: dict[str, str]) -> dict[str, dict]:
    """entity_id -> {versao, id_doc, dt_receb, linha}: última versão do ano-ref (maior VERSAO;
    empate -> DT_RECEB e ID_DOC mais recentes)."""
    best: dict[str, tuple] = {}
    for n, r in enumerate(_read_csv(zp, f"fre_cia_aberta_{year}.csv"), start=2):
        ent = cnpjs.get(r["CNPJ_CIA"])
        if ent is None:
            continue
        key = (int(r["VERSAO"]), r["DT_RECEB"], int(r["ID_DOC"]))
        if ent not in best or key > best[ent][0]:
            best[ent] = (key, n)
    return {e: {"versao": k[0], "dt_receb": k[1], "id_doc": str(k[2]), "linha": n} for e, (k, n) in best.items()}


def _obs(
    entity,
    indicator,
    perimeter,
    ptype,
    pstart,
    pend,
    value_type,
    value_raw,
    value_num,
    unit,
    currency,
    doc: RawDoc,
    section,
    table_ref,
    excerpt,
    published,
    flags,
    notes,
    value_text=None,
) -> dict:
    return {
        "entity_id": entity,
        "perimeter": perimeter,
        "indicator_id": indicator,
        "period_type": ptype,
        "period_start": pstart,
        "period_end": pend,
        "basis": "na",
        "nature": "reported",
        "value_type": value_type,
        "value_raw": value_raw,
        "value_num": value_num,
        "value_text": value_text,
        "unit_reported": unit,
        "scale_reported": "units" if value_type == "numeric" else None,
        "currency_reported": currency,
        "source_id": doc.source_id,
        "document_id": doc.document_id,
        "page": None,
        "section": section,
        "table_ref": table_ref,
        "text_excerpt": excerpt,
        "published_at": published,
        "collected_at": COLLECTED_AT,
        "extraction_method": "structured_import",
        "extractor": EXTRACTOR,
        "comparability_flags": flags,
        "notes": notes,
    }


def board_tenure_rows(zp: Path, year: int, doc: RawDoc, latest: dict[str, dict], s: Summary) -> list[dict]:
    """G06: contagem de conselheiros efetivos por data de início do primeiro mandato."""
    by_doc = {v["id_doc"]: e for e, v in latest.items()}
    groups: dict[tuple[str, str], list[int]] = defaultdict(list)
    fname = f"fre_cia_aberta_administrador_membro_conselho_fiscal_{year}.csv"
    for n, r in enumerate(_read_csv(zp, fname), start=2):
        ent = by_doc.get(r["ID_Documento"])
        if ent is None or BOARD_ORG not in r["Orgao_Administracao"]:
            continue
        if any(x in r["Cargo_Eletivo_Ocupado"] for x in BOARD_EXCLUDE):
            continue
        d = r["Data_Inicio_Primeiro_Mandato"].strip() or "não informado"
        groups[(ent, d)].append(n)
    out = []
    for (ent, d), lines in sorted(groups.items()):
        v = latest[ent]
        rec = v["dt_receb"]
        flags = [
            f"FRE ano-ref {year} versão {v['versao']} recebida em {rec}",
            "contagem de linhas por data de início do primeiro mandato (agregação determinística, sem "
            "identificação de pessoas)",
            "conselheiros efetivos: suplentes e códigos genéricos 29/39 fora (como em G01)",
            "campo Data_Inicio_Primeiro_Mandato sem descrição no dicionário de dados da CVM",
        ]
        out.append(
            _obs(
                ent,
                "G06",
                f"partial:Conselho de Administração - Efetivos|inicio_primeiro_mandato={d}",
                "instant",
                rec,
                rec,
                "numeric",
                str(len(lines)),
                float(len(lines)),
                "membros (contagem de linhas)",
                None,
                doc,
                "administrador_membro_conselho_fiscal",
                f"{fname}; ID_Documento={v['id_doc']}; linhas {','.join(map(str, lines))}; campo Data_Inicio_Primeiro_Mandato",
                f"Data_Inicio_Primeiro_Mandato={d}; contagem de linhas={len(lines)}",
                rec,
                flags,
                "Insumo de G06 (mandato médio): número de conselheiros efetivos com essa data de início do primeiro "
                "mandato. Média NÃO calculada aqui.",
            )
        )
        s.observations["G06"] += 1
        s.entities_by_kind[f"G06 ano-ref {year}"].add(ent)
    return out


def remuneration_rows(zp: Path, year: int, doc: RawDoc, latest: dict[str, dict], s: Summary) -> list[dict]:
    """Item 8 (Diretoria Estatutária): exercício ano-ref − 1, última versão do ano-ref."""
    by_doc = {v["id_doc"]: e for e, v in latest.items()}
    fy = year - 1
    out = []
    for table, fields_, tag in (
        ("remuneracao_total_orgao", REM_TOTAL_FIELDS, "total_orgao"),
        ("remuneracao_maxima_minima_media", REM_MAX_FIELDS, "max_min_media"),
    ):
        fname = f"fre_cia_aberta_{table}_{year}.csv"
        cand: dict[str, list[tuple[int, dict]]] = defaultdict(list)
        for n, r in enumerate(_read_csv(zp, fname), start=2):
            ent = by_doc.get(r["ID_Documento"])
            if ent is None or r["Orgao_Administracao"] != REM_ORGAN:
                continue
            if not r["Data_Fim_Exercicio_Social"].startswith(f"{fy}-"):
                continue  # previsão do exercício corrente e exercícios anteriores ficam fora
            cand[ent].append((n, r))
        for ent, lst in sorted(cand.items()):
            if len(lst) != 1:
                s.skipped[f"{tag}: {len(lst)} linhas do órgão no exercício (ambíguo)"] += 1
                continue
            n, r = lst[0]
            v = latest[ent]
            pstart, pend = r["Data_Inicio_Exercicio_Social"], r["Data_Fim_Exercicio_Social"]
            flags = [
                f"FRE ano-ref {year} versão {v['versao']} recebida em {v['dt_receb']}",
                f"item 8: valor reconhecido no exercício {fy} (coluna do exercício ano-ref − 1)",
                "valor nominal em R$, como publicado; sem correção monetária",
            ]
            members = [
                ("Numero_Membros", r.get("Numero_Membros")),
                ("Numero_Membros_Remunerados", r.get("Numero_Membros_Remunerados")),
            ]
            for f_ in fields_:
                x = _num(r.get(f_))
                if x is None:
                    s.skipped[f"{tag}.{f_}: campo vazio"] += 1
                    continue
                out.append(
                    _obs(
                        ent,
                        "CTX-REM-FRE-ITEM",
                        f"partial:{REM_ORGAN}|campo={tag}.{f_}",
                        "fiscal_year",
                        pstart,
                        pend,
                        "numeric",
                        r[f_].strip(),
                        x,
                        "BRL",
                        "BRL",
                        doc,
                        table,
                        f"{fname}; ID_Documento={v['id_doc']}; linha {n}; campo {f_}",
                        f"Orgao_Administracao={REM_ORGAN}; {f_}={r[f_].strip()}",
                        v["dt_receb"],
                        flags,
                        f"Campo {f_} do item 8 do FRE ({table}), órgão {REM_ORGAN}, exercício {fy}.",
                    )
                )
                s.observations["CTX-REM-FRE-ITEM"] += 1
            for f_, raw in members:
                x = _num(raw)
                if x is None:
                    continue
                out.append(
                    _obs(
                        ent,
                        "CTX-REM-FRE-MEMBERS",
                        f"partial:{REM_ORGAN}|campo={tag}.{f_}",
                        "fiscal_year",
                        pstart,
                        pend,
                        "numeric",
                        raw.strip(),
                        x,
                        "membros (média anual, como publicada)",
                        None,
                        doc,
                        table,
                        f"{fname}; ID_Documento={v['id_doc']}; linha {n}; campo {f_}",
                        f"Orgao_Administracao={REM_ORGAN}; {f_}={raw.strip()}",
                        v["dt_receb"],
                        flags,
                        f"Campo {f_} do item 8 do FRE ({table}), órgão {REM_ORGAN}, exercício {fy}.",
                    )
                )
                s.observations["CTX-REM-FRE-MEMBERS"] += 1
            s.entities_by_kind[f"{tag} exercício {fy}"].add(ent)
    return out


def cgvn_rows(zp: Path, year: int, doc: RawDoc, cnpjs: dict[str, str], s: Summary) -> list[dict]:
    """Informe do Código de Governança: última versão por companhia; uma observação por prática."""
    best: dict[str, tuple] = {}
    for r in _read_csv(zp, f"cgvn_cia_aberta_{year}.csv"):
        ent = cnpjs.get(r["CNPJ_Companhia"])
        if ent is None:
            continue
        key = (int(r["Versao"]), r["Data_Entrega"], int(r["ID_Documento"]))
        if ent not in best or key > best[ent][0]:
            best[ent] = (key, r)
    by_doc = {k[2]: (e, r) for e, (k, r) in best.items()}
    fname = f"cgvn_cia_aberta_praticas_{year}.csv"
    out = []
    seen: set[tuple[str, str]] = set()
    for n, p in enumerate(_read_csv(zp, fname), start=2):
        hit = by_doc.get(int(p["ID_Documento"])) if p["ID_Documento"].strip().isdigit() else None
        if hit is None:
            continue
        ent, idx = hit
        item, ans = p["ID_Item"].strip(), p["Pratica_Adotada"].strip()
        if not ans:
            s.skipped["cgvn: resposta vazia"] += 1
            continue
        if (ent, item) in seen:
            s.skipped["cgvn: item repetido no documento"] += 1
            continue
        seen.add((ent, item))
        flags = [
            f"Informe do Código de Governança: exercício encerrado em {idx['Data_Fim_Exercicio_Social']}, versão "
            f"{idx['Versao']} entregue em {idx['Data_Entrega']}",
            "resposta autodeclarada ('pratique ou explique'); 'Não' com explicação não é descumprimento",
        ]
        out.append(
            _obs(
                ent,
                "CTX-CGVN-PRACTICE",
                f"{CGVN_STEM}|item={item}",
                "fiscal_year",
                idx["Data_Inicio_Exercicio_Social"],
                idx["Data_Fim_Exercicio_Social"],
                "categorical",
                ans,
                None,
                None,
                None,
                doc,
                "cgvn_cia_aberta_praticas",
                f"{fname}; ID_Documento={p['ID_Documento']}; linha {n}; campo Pratica_Adotada",
                f"ID_Item={item}; Pratica_Adotada={ans}",
                idx["Data_Entrega"],
                flags,
                f"Resposta ao item {item} do Informe do Código de Governança (texto da explicação não copiado).",
                value_text=ans,
            )
        )
        s.observations["CTX-CGVN-PRACTICE"] += 1
        s.entities_by_kind[f"CGVN exercício {idx['Data_Fim_Exercicio_Social'][:4]}"].add(ent)
    return out


def raw_file(paths: Paths, doc: RawDoc) -> Path:
    """Arquivo bruto na raiz de dados em uso; na falta, no `data/` do projeto (cópia de teste
    sem `raw/`). O SHA-256 é conferido: arquivo divergente não é lido."""
    from seib.registry.catalog import sha256_file

    rel = Path(doc.local_path()).relative_to("data")
    for p in (paths.data_root / rel, paths.project_root / "data" / rel):
        if p.is_file():
            if sha256_file(p) != doc.document_id:
                raise ValueError(f"hash divergente: {p}")
            return p
    raise FileNotFoundError(doc.local_path())


def build(paths: Paths, registry_root: Path) -> tuple[dict[str, list[dict]], list[dict], Summary]:
    cnpjs = load_cnpj_map(registry_root)
    s = Summary()
    by_entity: dict[str, list[dict]] = defaultdict(list)
    for year, doc in sorted(FRE_DOCS.items()):
        zp = raw_file(paths, doc)
        latest = latest_fre_versions(zp, year, cnpjs)
        for row in board_tenure_rows(zp, year, doc, latest, s) + remuneration_rows(zp, year, doc, latest, s):
            by_entity[row["entity_id"]].append(row)
    for year, doc in sorted(CGVN_DOCS.items()):
        zp = raw_file(paths, doc)
        for row in cgvn_rows(zp, year, doc, cnpjs, s):
            by_entity[row["entity_id"]].append(row)
    docs = [d.staging_row() for d in [*CGVN_DOCS.values(), *REFERENCE_DOCS]]
    return dict(by_entity), docs, s


def write(paths: Paths, by_entity: dict[str, list[dict]], docs: list[dict], entities: list[str]) -> list[Path]:
    written = []
    for ent in sorted(entities):
        d = paths.staging / ent
        d.mkdir(parents=True, exist_ok=True)
        for name, rows in (
            (f"documents.{SUFFIX}.jsonl", docs),
            (f"observations.{SUFFIX}.jsonl", by_entity.get(ent, [])),
        ):
            p = d / name
            tmp = p.with_name(f".{p.name}.tmp")
            tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
            tmp.replace(p)
            written.append(p)
    return written


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data-dir", type=Path, default=None, help="raiz de dados (padrão: data/ ou SEIB_DATA_DIR)")
    ap.add_argument("--registry-dir", type=Path, default=None)
    ap.add_argument("--dry-run", action="store_true", help="só conta; não grava staging")
    a = ap.parse_args(argv)
    paths = Paths.default() if a.data_dir is None else Paths(Paths.default().project_root, a.data_dir)
    reg = a.registry_dir or paths.project_root / "registry"
    by_entity, docs, s = build(paths, reg)
    ents = sorted(set(load_cnpj_map(reg).values()))
    print(f"entidades do grupo (por CNPJ): {len(ents)}")
    for k, v in sorted(s.observations.items()):
        print(f"  {k:<22} {v} observações")
    for k, v in sorted(s.entities_by_kind.items()):
        print(f"  cobertura {k:<34} {len(v)} entidades")
    for k, v in sorted(s.skipped.items()):
        print(f"  ignorado: {k} ({v})")
    if a.dry_run:
        return 0
    out = write(paths, by_entity, docs, ents)
    print(f"gravados {len(out)} arquivos .{SUFFIX}.jsonl em {paths.staging}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
