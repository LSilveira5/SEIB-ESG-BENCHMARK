"""Painel por tema em Markdown, a partir do `dashboard_data.json` do motor.

Decisão do usuário (2026-11-17): a entrega principal do Ciclo 2 é a comparação por tema, sem
nota única nos pilares que não fecham. Este módulo só reorganiza o que o motor já publicou:
não calcula nota, não preenche ausência e não escolhe entre valores não harmonizados.
"""

from __future__ import annotations

PILLAR_NAME = {"E": "Ambiental (E)", "S": "Social (S)", "G": "Governança (G)"}
ABSENCE = {
    "not_disclosed": "não divulga",
    "not_collected": "não coletado",
    "not_comparable": "não comparável",
    "not_applicable": "não aplicável",
    "not_verifiable": "não verificável",
    "estimated": "estimado",
    "in_conflict": "em conflito",
}
STATE = {"ranked": "ranking", "descriptive": "comparação descritiva", "data_only": "só dados"}
CATEGORY = {"separated": "cargos separados", "combined": "cargos acumulados"}
MAIN_ROLE = "universo principal"


def _fmt(v: float) -> str:
    s = f"{v:,.2f}".rstrip("0").rstrip(".") if abs(v) < 1000 else f"{v:,.0f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def _has_value(c: dict) -> bool:
    return c.get("value_normalized") is not None or bool(c.get("value_category"))


def cell_view(rows: list[dict]) -> tuple[str, str | None]:
    """(tipo, texto) da célula indicador × empresa × exercício: `value`, `absence` ou `nodata`.
    Mesma regra da interface: só a linha harmonizada com `use` conta como valor comparável."""
    if not rows:
        return "nodata", None
    harm = next((r for r in rows if r.get("is_harmonized")), None)
    if harm is not None:
        if harm.get("harmonized_status") == "use" and _has_value(harm) and not harm.get("absence_category"):
            if harm.get("value_normalized") is not None:
                unit = harm.get("unit_normalized") or ""
                unit = "" if unit in ("categoria", "categorical", "booleano") else unit
                return "value", f"{_fmt(float(harm['value_normalized']))} {unit}".strip()
            cat = harm.get("value_category")
            return "value", CATEGORY.get(cat, str(cat))
        if harm.get("absence_category"):
            return "absence", harm["absence_category"]
        return "nodata", None
    if any(_has_value(r) and not r.get("absence_category") for r in rows):
        return "absence", "not_comparable"  # publicado, mas fora da tabela harmonizada
    absent = next((r for r in rows if r.get("absence_category")), None)
    return ("absence", absent["absence_category"]) if absent else ("nodata", None)


def render_theme_panel(data: dict, years: list[int] | None = None) -> str:
    rules = data.get("rules") or {}
    prov = data.get("provenance") or {}
    ents = [e for e in data.get("entities") or [] if e.get("universe_role") == MAIN_ROLE]
    inds = [i for i in data.get("indicators") or [] if i.get("scoring_eligibility") == "pillar_score"]
    last = rules.get("last_closed_fiscal_year")
    years = years or ([last, last - 1] if last else [])
    cells: dict[tuple, list[dict]] = {}
    for c in data.get("cells") or []:
        cells.setdefault((c["indicator_id"], c["entity_id"], c["fiscal_year"]), []).append(c)
    scores = {(s["indicator_id"], s["entity_id"], s["fiscal_year"]): s for s in data.get("indicator_scores") or []}
    pillars = {(p["entity_id"], p["fiscal_year"], p["pillar"]): p for p in data.get("pillars") or []}
    min_cov = float(rules.get("pillar_min_weighted_coverage") or 0.5)
    n = len(ents)

    out = [
        f"# Painel ESG por tema — {data.get('label', 'SEIB')}",
        "",
        "> **PRELIMINAR — não validado.** Comparação entre seis redes de academias, tema a tema, sem resumir "
        "tudo em uma nota. Ausência de divulgação não é desempenho ruim: aparece como lacuna, nunca como zero. "
        "Posição relativa entre poucas empresas não é nível absoluto de sustentabilidade.",
        "",
        f"Motor `seib.scoring@{prov.get('engine_version', '?')}`, configuração {prov.get('config_version', '?')}. "
        f"Regra: {rules.get('ranking_min_peers', 4)} ou mais empresas comparáveis = ranking; "
        f"{rules.get('descriptive_peers', 3)} = comparação descritiva, sem posição; menos = só dados. "
        "Documento, página e trecho de cada valor estão no dashboard (clique na célula) e em "
        "`evidence_index.csv`.",
        "",
    ]
    for y in years:
        out += [f"## Exercício {y}", ""]
        for pl in ("E", "S", "G"):
            pi = [i for i in inds if i["pillar"] == pl]
            themes = list(dict.fromkeys(i["theme"] for i in pi))
            out += [f"### {PILLAR_NAME[pl]}", ""]
            scored = [
                e
                for e in ents
                if (p := pillars.get((e["entity_id"], y, pl)))
                and p.get("state") == "scored"
                and p.get("score") is not None
                and float(p.get("weighted_coverage") or 0) >= min_cov
            ]
            if scored:
                rank = sorted(scored, key=lambda e: -float(pillars[(e["entity_id"], y, pl)]["score"]))
                out.append(
                    f"Nota de pilar para {len(scored)} de {n} empresas (com ressalvas, ver abaixo): "
                    + "; ".join(
                        f"{e['display_name']} {_fmt(float(pillars[(e['entity_id'], y, pl)]['score']))}" for e in rank
                    )
                    + "."
                )
                p0 = pillars[(scored[0]["entity_id"], y, pl)]
                if p0.get("pivotal_units"):
                    out.append(
                        f"**Ressalva:** nota no limite de cobertura; sem qualquer um de "
                        f"{p0['pivotal_units'].replace(',', ', ')} o pilar ficaria sem nota."
                    )
                if p0.get("low_discrimination_units"):
                    out.append(
                        f"**Ressalva:** {p0['low_discrimination_units'].replace(',', ', ')} quase não "
                        "diferencia as empresas (nota com até dois valores)."
                    )
            else:
                out.append(f"**Sem nota de pilar:** a cobertura fica abaixo de {min_cov:.0%} para todas as empresas.")
            out.append("")
            for th in themes:
                out += [
                    f"#### {th}",
                    "",
                    "| Indicador | Leitura | " + " | ".join(e["display_name"] for e in ents) + " |",
                    "|---|---|" + "---|" * n,
                ]
                for i in (x for x in pi if x["theme"] == th):
                    iid = i["indicator_id"]
                    st = next(
                        (scores[(iid, e["entity_id"], y)] for e in ents if (iid, e["entity_id"], y) in scores), {}
                    )
                    state = st.get("publication_state") or "data_only"
                    row, tally, absent = [], 0, {}
                    for e in ents:
                        kind, txt = cell_view(cells.get((iid, e["entity_id"], y), []))
                        if kind == "value":
                            tally += 1
                            s = scores.get((iid, e["entity_id"], y)) or {}
                            pos = f" ({s['position']}º)" if state == "ranked" and s.get("position") is not None else ""
                            est = " — estimativa" if "ESTIMATIVA" in str(s.get("flags") or "") else ""
                            row.append(f"{txt}{pos}{est}")
                        else:
                            key = txt or "not_collected"
                            absent[key] = absent.get(key, 0) + 1
                            row.append(f"*{ABSENCE.get(key, key)}*")
                    leitura = f"{STATE.get(state, state)}; {tally} de {n} com valor comparável"
                    if absent:
                        leitura += "; " + ", ".join(
                            f"{v} {ABSENCE.get(k, k)}" for k, v in sorted(absent.items(), key=lambda kv: -kv[1])
                        )
                    if st.get("indicator_status") == "dropped_all_tied":
                        leitura += ". Todas as que têm valor empatam: não diferencia"
                    if iid in (rules.get("force_descriptive") or []):
                        leitura += ". Definições não homogêneas entre empresas"
                    out.append(f"| **{iid}** {i['name']} | {leitura} | " + " | ".join(row) + " |")
                out.append("")
            rest = list(
                dict.fromkeys(
                    i["theme"] for i in data.get("indicators") or [] if i["pillar"] == pl and i["theme"] not in themes
                )
            )
            if rest:
                out += ["Temas sem indicador de desempenho comparável: " + "; ".join(rest) + ".", ""]
    return "\n".join(out) + "\n"
