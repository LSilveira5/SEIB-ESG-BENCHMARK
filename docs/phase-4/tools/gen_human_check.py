"""Gera docs/phase-4/09_CONFERENCIA_HUMANA.md: lista das células que entram na nota de 2025, para segunda leitura humana.

Lê as saídas publicadas em exports/ciclo2/ (indicator_scores.csv, evidence_index.csv, derivation_inputs.csv) e,
para os valores derivados no pipeline de dados, a linhagem em Silver (auditoria V14-06), só para leitura.
Não altera dado algum. Uso: uv run python docs/phase-4/tools/gen_human_check.py
Sem a base local o gerador para; `--sem-silver` gera a lista sem a linhagem (os valores derivados ficam sem trecho).
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = ROOT / "exports" / "ciclo2"
OUT = ROOT / "docs" / "phase-4" / "09_CONFERENCIA_HUMANA.md"
SIX = ["smartfit", "basic-fit", "planet-fitness", "the-gym-group", "sats", "viva-leisure"]
NAME = {
    "smartfit": "Smart Fit",
    "basic-fit": "Basic-Fit",
    "planet-fitness": "Planet Fitness",
    "the-gym-group": "The Gym Group",
    "sats": "SATS",
    "viva-leisure": "Viva Leisure",
}
PILLAR = {"E": "Ambiental", "S": "Social", "G": "Governança"}
NATURE = {
    "ai_extracted": "extraído por IA",
    "reported": "reportado",
    "calculated": "calculado",
    "estimated": "estimado",
}
STATUS = {"unverified": "não conferido", "confirmed": "conferido", "rejected": "rejeitado"}


def rd(name):
    return list(csv.DictReader(open(EXP / name, encoding="utf-8")))


class SilverLineage:
    """Insumos de um valor derivado no pipeline de dados: observation_version.transformation_id ->
    transformation_input -> evidência e documento de cada insumo. Somente leitura; sem Silver local, fica vazio."""

    def __init__(self, required: bool = True):
        self.ok = False
        try:
            import polars as pl

            from seib.pipeline.paths import Paths

            d = Paths.default().silver

            def tb(name):
                return pl.read_parquet(sorted((d / name).rglob("*.parquet")))

            ov, ob = tb("observation_version"), tb("observation")
            self.ver = {
                r["version_id"]: r
                for r in ov.select("version_id", "observation_id", "transformation_id", "value_num").iter_rows(
                    named=True
                )
            }
            self.nature = dict(ob.select("observation_id", "nature").iter_rows())
            self.inputs: dict[str, list[tuple[str, str]]] = {}
            for r in tb("transformation_input").iter_rows(named=True):
                self.inputs.setdefault(r["transformation_id"], []).append((r["input_version_id"], r["role"] or ""))
            self.evid: dict[str, dict] = {}
            self.n_evid: dict[str, int] = {}
            for r in tb("evidence").sort("recorded_at").iter_rows(named=True):
                self.n_evid[r["version_id"]] = self.n_evid.get(r["version_id"], 0) + 1
                if r["version_id"] not in self.evid or (
                    r["text_excerpt"] and not self.evid[r["version_id"]]["text_excerpt"]
                ):
                    self.evid[r["version_id"]] = r
            self.doc = dict(tb("document").select("document_id", "title").iter_rows())
            # estado = resultado do ÚLTIMO evento de verificação da versão (V16-05)
            last = {
                r["version_id"]: r["outcome"]
                for r in tb("verification_event").sort("verified_at").iter_rows(named=True)
            }
            self.confirmed = {v for v, o in last.items() if o == "confirmed"}
            self.ok = True
        except Exception as exc:
            if required:  # V16-05: não regenerar a lista sem a linhagem, calado
                raise SystemExit(f"Silver indisponível ({exc}); para gerar sem a linhagem use --sem-silver")
            print("AVISO: Silver indisponível; valores derivados no pipeline ficam sem trecho:", exc)

    def leaves(self, vid, depth=0, seen=None):
        seen = seen if seen is not None else set()
        if not self.ok or vid in seen or depth > 4 or vid not in self.ver:
            return []
        seen.add(vid)
        v = self.ver[vid]
        kids = self.inputs.get(v["transformation_id"] or "", [])
        if kids:
            out = []
            for k, role in kids:
                sub = self.leaves(k, depth + 1, seen)
                out += [{**x, "role": x["role"] or role} for x in sub]
            return out
        e = self.evid.get(vid)
        if e is None:
            return []
        return [
            {
                "version_id": vid,
                "document_title": self.doc.get(e["document_id"]) or "",
                "page": e["page"],
                "text_excerpt": e["text_excerpt"] or "",
                "nature": self.nature.get(v["observation_id"], ""),
                "verification_status": "confirmed" if vid in self.confirmed else "unverified",
                "role": "",
                "more": self.n_evid.get(vid, 1) - 1,
            }
        ]


def clean(s, n):
    s = " ".join((s or "").replace("|", "/").split())
    return s if len(s) <= n else s[: n - 1] + "…"


def main():
    man = json.loads((EXP / "manifest.json").read_text(encoding="utf-8"))
    ev = {r["version_id"]: r for r in rd("evidence_index.csv")}
    parents: dict[str, list[str]] = {}
    for r in rd("derivation_inputs.csv"):
        parents.setdefault(r["derivation_id"], []).append(r["input_version_id"])
    drv = {
        (r["indicator_id"], r["entity_id"]): r.get("input_values", "")
        for r in rd("derivations.csv")
        if r["fiscal_year"] == "2025"
    }
    cells = [
        r
        for r in rd("indicator_scores.csv")
        if r["group_id"] == "fitness_core"
        and r["fiscal_year"] == "2025"
        and r["entity_id"] in SIX
        and r["effective_weight"]
        and float(r["effective_weight"]) > 0
    ]
    cells.sort(key=lambda r: ("ESG".index(r["pillar"]), r["indicator_id"], SIX.index(r["entity_id"])))

    silver = SilverLineage(required="--sem-silver" not in sys.argv)

    def leaves(vid, depth=0, seen=None):
        """Observações de documento por trás de um valor: desce pelas derivações até 4 níveis."""
        seen = seen if seen is not None else set()
        if vid in seen or depth > 4:
            return []
        seen.add(vid)
        e = ev.get(vid)
        kids = parents.get(vid, [])
        if kids and (e is None or e["nature"] in ("calculated", "estimated") or not e["document_title"]):
            out = []
            for k in kids:
                out += leaves(k, depth + 1, seen)
            return out or ([e] if e else [])
        return [e] if e else []

    lines = []
    A = lines.append
    A("# Conferência humana das células que entram na nota de 2025")
    A("")
    A(
        f"Gerado por `docs/phase-4/tools/gen_human_check.py` a partir de `exports/ciclo2/` (motor {man['engine_version']}, "
        f"configuração {man.get('config_version')}, execução de {man['generated_at'][:10]}). Não edite à mão: rode o "
        "gerador de novo."
    )
    A("")
    A(
        "Para que serve: boa parte dos valores foi extraída de documentos por IA e só parte teve segunda leitura. "
        "Esta lista traz cada célula que conta para a nota das seis empresas em 2025. Para a maior parte, traz o "
        "documento, a página e o trecho de onde o valor saiu; quem confere abre o documento na página indicada e marca "
        "o resultado. Valores derivados no pipeline de dados (entre eles energia por academia, energia renovável e "
        "emissões por aluno da Smart Fit) não têm insumos nas saídas publicadas; os trechos deles são lidos da "
        'linhagem em Silver e aparecem marcados como "insumo lido em Silver". Se algum insumo não tiver evidência '
        "registrada, a célula diz isso e a conferência parte das ressalvas. Quando um trecho cita uma página, pode "
        "haver outras páginas de apoio registradas na base."
    )
    A("")
    A(
        "Como registrar: marque `[x]` quando o valor confere. Se não conferir, **não altere a base**: anote aqui o "
        "valor lido e a página, e o erro entra como evento de verificação (`uv run seib-data verify`), que preserva "
        "a observação original."
    )
    A("")
    n_cells = n_leaves = n_ai_open = n_nodoc = n_silver = n_listed = 0
    cur = None
    for r in cells:
        if r["indicator_id"] != cur:
            cur = r["indicator_id"]
            A(f"## {cur} · {PILLAR[r['pillar']]} · {clean(r['unit'], 90) or 'rubrica de 0 a 3'}")
            A("")
        ids = [x for x in (r["input_version_ids"] or "").split(",") if x]
        if r["derived_version_id"]:
            ids = [r["derived_version_id"]] + ids
        seen: set[str] = set()
        ls = []
        for i in ids:
            for e in leaves(i, 0, seen):
                if e and e["version_id"] not in {x["version_id"] for x in ls}:
                    ls.append(e)
        value = r["raw_value"]
        if not value and r.get("proxy_value"):  # célula que pontua por proxy (auditoria V14-06)
            value = f"proxy {r.get('proxy_id', '')}: {r['proxy_value']} {r.get('proxy_unit', '')}".strip()
        try:
            value = f"{float(value):.2f}".replace(".", ",")
        except ValueError:
            pass
        n_cells += 1
        A(f"### {NAME[r['entity_id']]}: {value}")
        A("")
        A(
            f"- [ ] Valor confere · natureza da célula: {NATURE.get(r['nature'], r['nature'] or 'n.d.')}"
            + (
                f" · insumos: {r['input_natures'].replace('ai_extracted', 'extraído por IA')}"
                if r["input_natures"]
                else ""
            )
        )
        if not ls:
            A(
                "- Sem observação de documento ligada a esta célula nas saídas publicadas; conferir em "
                "`exports/ciclo2/indicator_scores.csv` (colunas `flags` e `detail`)."
            )
        shown: set[str] = {x["version_id"] for x in ls if x["document_title"]}
        for e in ls:
            if not e["document_title"]:
                found = silver.leaves(e["version_id"])
                sl = [x for x in found if x["version_id"] not in shown]
                if found and not sl:
                    # V16-04: o insumo registrado já está listado nesta célula; o que falta é o trecho da própria derivação
                    n_listed += 1
                    A(
                        f"- Valor {NATURE.get(e['nature'], e['nature'])} (versão `{e['version_id'][:8]}`), derivado no "
                        "pipeline de dados: o insumo registrado na linhagem já está listado nesta célula. A leitura que "
                        "transforma esse insumo no valor (ver ressalvas abaixo) **não tem trecho de evidência registrado "
                        "na base**; conferir no documento do insumo."
                    )
                    continue
                if sl:
                    A(
                        f"- Valor {NATURE.get(e['nature'], e['nature'])} (versão `{e['version_id'][:8]}`), derivado no "
                        "pipeline de dados; insumos lidos em Silver:"
                    )
                    for x in sl:
                        shown.add(x["version_id"])
                        n_leaves += 1
                        n_silver += 1
                        open_ai = x["nature"] == "ai_extracted" and x["verification_status"] != "confirmed"
                        n_ai_open += open_ai
                        A(
                            f"  - insumo lido em Silver{' (' + x['role'] + ')' if x['role'] else ''}: "
                            f"{clean(x['document_title'], 80) or 'documento sem título'}, p. {x['page'] or 'n.d.'} · "
                            f"{NATURE.get(x['nature'], x['nature'] or 'n.d.')}, "
                            f"{STATUS.get(x['verification_status'], x['verification_status'])}"
                            f"{' **(prioridade)**' if open_ai else ''} · trecho: \"{clean(x['text_excerpt'], 150)}\""
                            + (f" (mais {x['more']} evidência(s) desta versão na base)" if x.get("more") else "")
                        )
                    continue
                n_nodoc += 1
                A(
                    f"- Valor {NATURE.get(e['nature'], e['nature'])} (versão `{e['version_id'][:8]}`) sem insumos de "
                    "documento listados nas saídas publicadas: conferir a conta pelas ressalvas abaixo e por "
                    "`exports/ciclo2/derivations.csv`."
                    + (
                        f" Insumos da derivação: {clean(drv[(r['indicator_id'], r['entity_id'])], 320)}"
                        if drv.get((r["indicator_id"], r["entity_id"]))
                        else ""
                    )
                )
                continue
            n_leaves += 1
            open_ai = e["nature"] == "ai_extracted" and e["verification_status"] != "confirmed"
            n_ai_open += open_ai
            A(
                f"- {clean(e['document_title'], 80) or 'documento sem título'}, p. {e['page'] or 'n.d.'} · "
                f"{NATURE.get(e['nature'], e['nature'])}, {STATUS.get(e['verification_status'], e['verification_status'])}"
                f"{' **(prioridade)**' if open_ai else ''} · trecho: \"{clean(e['text_excerpt'], 150)}\""
            )
        flags = clean(r["flags"], 260)
        if flags:
            A(f"- Ressalvas registradas: {flags}")
        A("")
    head = [
        f"Total: {n_cells} células, {n_leaves} trechos de documento. Trechos extraídos por IA ainda sem conferência "
        f"(marcados como prioridade): {n_ai_open}. Trechos lidos da linhagem em Silver: {n_silver}. Valores "
        f"derivados cuja leitura não tem trecho próprio na base: {n_listed}. Valores calculados sem insumo de "
        f"documento encontrado: {n_nodoc}.",
        "",
    ]
    i = lines.index(
        "Como registrar: marque `[x]` quando o valor confere. Se não conferir, **não altere a base**: anote aqui o "
        "valor lido e a página, e o erro entra como evento de verificação (`uv run seib-data verify`), que preserva "
        "a observação original."
    )
    lines[i + 2 : i + 2] = head
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("ok", OUT, n_cells, "células", n_leaves, "trechos", n_ai_open, "prioridade")


if __name__ == "__main__":
    main()
