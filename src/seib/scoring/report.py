"""Gravação das saídas: Parquet em `data/gold/scoring/<config_version>/`, CSV e
`RANKING_PRELIMINAR.md` no diretório de exportação (padrão `exports/ciclo2/`; o Ciclo 1 usou
`exports/ciclo1/`). Gold e exports são recriáveis.

As tabelas são determinísticas; só o `manifest.json` carrega carimbo de hora.
"""

from __future__ import annotations

import json
from pathlib import Path

import polars as pl

from seib.pipeline.ids import utcnow
from seib.pipeline.storage import write_atomic_csv, write_atomic_parquet
from seib.scoring import ENGINE_VERSION
from seib.scoring.engine import ScoringResult

CAVEAT = (
    "Posição relativa entre poucas academias **não é nível absoluto de sustentabilidade**: "
    "a melhor do grupo pode estar longe de um patamar adequado (SCORING_PILOT_V0.1 H1.6)."
)

LIMITATIONS = [
    "Todas as regras são hipóteses do piloto (H), sem aprovação metodológica formal; resultado não validado.",
    "Notas relativas por posto médio com grupo pequeno exageram diferenças pequenas: compare sempre o valor bruto "
    "e a distância ao melhor par.",
    "Dado ausente não vira zero e nada é imputado: empresa sem valor elegível fica sem nota no indicador; pilar "
    "abaixo do limiar fica 'insuficiente' sem número; sem consolidação com pilar insuficiente "
    "(política configurável).",
    "Valores `ai_extracted` não verificados entram no ranking preliminar (decisão do usuário, 2026-11-16), "
    "sempre marcados; valores em conflito não entram. A partir da v0.7, valores CALCULADOS pela plataforma e, "
    "por exceção declarada na tabela harmonizada, ESTIMATIVAS e LIMITES com posição testada nos extremos entram "
    "em nota, sempre com a marca entre colchetes ao lado do valor; estimativas da própria empresa não entram.",
    "Pesos por tema iguais não são julgamento de materialidade (matriz de materialidade ainda não construída).",
    "Disclosure & Data Quality é saída separada e nunca multiplica o desempenho.",
    "Risk & Controversy: estado geral 'não avaliado'; eventos autodeclarados têm viés (quem divulga mais parece "
    "pior); contagens de controvérsias não são comparáveis entre empresas.",
    "FMS e IMS: não avaliados.",
    "Sem ajuste de clima, formato, câmbio ou mercado de trabalho; comparabilidade definida pela tabela harmonizada "
    "e pelas guardas da configuração.",
]


def _md_table(df: pl.DataFrame, cols: list[str], max_rows: int = 200) -> str:
    if df.height == 0 or not set(cols) <= set(df.columns):
        return "_(nenhuma linha)_\n"
    df = df.select(cols).head(max_rows)
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for row in df.iter_rows():
        cells = []
        for v in row:
            if v is None:
                cells.append("—")
            elif isinstance(v, float):
                cells.append(f"{v:.1f}")
            else:
                cells.append(str(v).replace("|", "/"))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out) + "\n"


def _fmt(v, nd=1) -> str:
    return "—" if v is None else (f"{v:.{nd}f}" if isinstance(v, float) else str(v))


def _latest_year(gi: pl.DataFrame) -> int | None:
    """Exercício mais recente com indicador pontuado; sem nenhum, o mais recente com valor utilizável."""
    ref = gi.filter(pl.col("membership") == "reference")
    scored = ref.filter(pl.col("indicator_status") == "scored")
    if scored.height:
        return int(scored["fiscal_year"].max())
    ok = ref.filter(~pl.col("status").is_in(["missing", "not_in_table", "excluded"]))
    return None if ok.height == 0 else int(ok["fiscal_year"].max())


def summary(result: ScoringResult) -> list[str]:
    """Resumo de uma página: por grupo, no exercício mais recente com dados."""
    cfg = result.bundle.config
    t = result.tables
    ind, pil, esg = t["indicator_scores"], t["pillar_scores"], t["esg_performance"]
    out = [
        "## RESUMO",
        "",
        f"Regras: mínimo de {cfg.normalization.min_peers} pares por indicador; pilar exige cobertura ponderada "
        f">= {cfg.pillars.min_weighted_coverage:.0%} e >= {cfg.pillars.min_scored_units} unidades com nota; "
        f"consolidação: `{cfg.esg_performance.missing_pillar_policy}`.",
        "",
    ]
    for g in t["groups"].iter_rows(named=True):
        gid = g["group_id"]
        out.append(f"### `{gid}`")
        if g["state"] != "ok":
            out += [f"- Grupo sem entidades: {g['note']}", ""]
            continue
        gi = ind.filter(pl.col("group_id") == gid)
        y = _latest_year(gi) if gi.height else None
        if y is None:
            out += ["- Sem dados utilizáveis.", ""]
            continue
        gy = gi.filter(pl.col("fiscal_year") == y)
        ref = gy.filter(pl.col("membership") == "reference")
        out.append(
            f"- Exercício mais recente com dados: **{y}**. Insumos: {g.get('inputs_source')}; "
            f"saída: {g.get('output_mode')}."
        )
        sc = (
            ref.filter(pl.col("indicator_status") == "scored")
            .select("indicator_id", "n_peers")
            .unique()
            .sort("indicator_id")
        )
        out.append(
            "- Indicadores com nota: " + (", ".join(f"{r[0]} ({r[1]} pares)" for r in sc.iter_rows()) or "nenhum") + "."
        )
        tied = (
            ref.filter(pl.col("indicator_status").is_in(["withdrawn_all_tied", "dropped_all_tied"]))
            .select("indicator_id", "n_peers")
            .unique()
            .sort("indicator_id")
        )
        if tied.height:
            out.append(
                "- Retirados do exercício por empate (todos os pares com a mesma nota; não contam no pilar): "
                + ", ".join(f"{a} ({b} pares)" for a, b in tied.iter_rows())
                + "."
            )
        gp = pil.filter((pl.col("group_id") == gid) & (pl.col("fiscal_year") == y) & (pl.col("state") == "scored"))
        if gp.height > 8:
            for pname in sorted(set(gp["pillar"].to_list())):
                pp = gp.filter(pl.col("pillar") == pname)
                sfp = pp.filter(pl.col("entity_id") == "smartfit")
                rank = None
                if sfp.height:
                    rank = 1 + pp.filter(pl.col("score") > sfp["score"][0]).height
                out.append(
                    f"- Pilar {pname}: {pp.height} entidades com nota (cobertura ponderada "
                    f"{_fmt(100 * pp['weighted_coverage'].min(), 0)}–{_fmt(100 * pp['weighted_coverage'].max(), 0)}%; "
                    f"notas {_fmt(pp['score'].min())}–{_fmt(pp['score'].max())})"
                    + (f"; Smart Fit {_fmt(sfp['score'][0])}, posição {rank} de {pp.height}" if sfp.height else "")
                    + ". Lista completa: `pillar_scores.csv`."
                )
        elif gp.height:
            out.append(
                "- Pilares com nota: "
                + "; ".join(
                    f"{r['pillar']} — {r['entity_id']} {_fmt(r['score'])} (cobertura {_fmt(100 * r['weighted_coverage'], 0)}%)"
                    for r in gp.sort("pillar", "entity_id").iter_rows(named=True)
                )
                + "."
            )
        else:
            out.append("- Pilares com nota: nenhum.")
        ge = esg.filter((pl.col("group_id") == gid) & (pl.col("fiscal_year") == y))
        n_cons = ge.filter(pl.col("esg_state").str.starts_with("consolidated")).height if ge.height else 0
        out.append(f"- Consolidação ESG Performance: {'sim, ' + str(n_cons) + ' entidade(s)' if n_cons else 'não'}.")
        sf = gy.filter(pl.col("entity_id") == "smartfit")
        if sf.height:
            parts = []
            for r in (
                sf.filter(pl.col("indicator_id").is_in(sc["indicator_id"].to_list()))
                .sort("indicator_id")
                .iter_rows(named=True)
            ):
                if r["score"] is not None:
                    parts.append(
                        f"{r['indicator_id']}: posição {_fmt(r['position'])} de {r['n_peers']}, nota "
                        f"{_fmt(r['score'])}, valor {r['raw_value']} {r['unit'] or ''}".rstrip()
                    )
                else:
                    parts.append(f"{r['indicator_id']}: sem nota ({r['status']})")
            out.append("- Smart Fit nos indicadores com nota: " + ("; ".join(parts) or "—") + ".")
        out.append("- O que falta para cada pilar fechar:")
        for p in sorted(set(ref["pillar"].to_list())):
            rp = (
                ref.filter(pl.col("pillar") == p)
                .select("indicator_id", "indicator_status", "n_peers", "unit_weight")
                .unique()
            )
            if gid in result.groups_partial and p != result.groups_partial[gid]:
                out.append(f"  - {p}: não calculado neste grupo (insumos parciais; só notas por indicador).")
                continue
            if gid in result.groups_partial:
                out.append(
                    f"  - {p}: só a versão parcial (conselho) é calculada; o pilar completo exige os demais "
                    "indicadores de G sem tabela harmonizada para a B3."
                )
            active = rp  # retirados por empate continuam na base de pesos, sem nota (C-1)
            ok = active.filter(pl.col("indicator_status") == "scored")
            w_ok = sum(x or 0 for x in ok["unit_weight"].to_list())
            missing = [
                f"{r['indicator_id']} ({r['n_peers']}/{cfg.normalization.min_peers} pares"
                f"{'' if r['indicator_status'] == 'insufficient_peers' else '; ' + r['indicator_status']})"
                for r in active.filter(pl.col("indicator_status") != "scored")
                .sort("indicator_id")
                .iter_rows(named=True)
            ]
            out.append(
                f"  - {p}: {ok.height} de {active.height} unidades com nota no grupo (peso {w_ok:.0%}); "
                f"sem nota: {', '.join(missing) or 'nenhuma'}."
            )
        for sid, (slabel, st) in sorted(result.scenarios.items()):
            si = st["indicator_scores"].filter(
                (pl.col("group_id") == gid)
                & (pl.col("fiscal_year") == y)
                & (pl.col("membership") == "reference")
                & (pl.col("indicator_status") == "scored")
            )
            sp = (
                st["pillar_scores"].filter(
                    (pl.col("group_id") == gid) & (pl.col("fiscal_year") == y) & (pl.col("state") == "scored")
                )
                if "pillar_scores" in st and "state" in st["pillar_scores"].columns
                else pl.DataFrame()
            )
            inds = ", ".join(
                f"{a} ({b})" for a, b in si.select("indicator_id", "n_peers").unique().sort("indicator_id").iter_rows()
            )
            out.append(
                f"- Cenário não oficial `{sid}`: indicadores com nota: {inds or 'nenhum'}; "
                f"pilares com nota: {sp.height}."
            )
        out.append("")
    return out


def _v(x, unit=None) -> str:
    if x is None:
        return "—"
    s = f"{x:.4g}" if isinstance(x, float) else str(x)
    return f"{s} {unit}".strip() if unit else s


def _year_heading(gi: pl.DataFrame, y: int, partial: bool) -> str:
    """Título do bloco anual. No grupo B3 (regras v0.2) a composição do conselho é
    identificada pelo ano-ref do FRE, nunca como exercício (R-1)."""
    if (
        partial
        and "year_basis" in gi.columns
        and gi.filter((pl.col("fiscal_year") == y) & (pl.col("year_basis") == "fre_reference_year")).height
    ):
        return (
            f"Ano {y} — conselho (G01, G03, G07): FRE ano-ref {y}; demais indicadores (S08): ano {y} "
            "pelo ano-ref do FRE − 1"
        )
    return f"Exercício {y}"


def summary_v03(result: ScoringResult) -> list[str]:
    """Resumo do Ciclo 2: por pilar para o universo principal (ranking por indicador com >= 4
    pares; descritivo com 3), o que impede cada nota de pilar, e o bloco B3 com o rótulo do FRE.
    Só exercícios encerrados (R-2)."""
    b = result.bundle
    cfg = b.config
    pub = cfg.publication
    t = result.tables
    ind, pil = t["indicator_scores"], t["pillar_scores"]
    last = pub.last_closed_fiscal_year
    v4 = cfg.publication_v04
    force = set(cfg.force_descriptive_v07) if v4 else set()
    main = next((g for g, c in sorted(cfg.comparison_groups.items()) if c.reference_from == "universe"), None)
    tail = (
        f"Só exercícios encerrados (até {last}); anos posteriores ficam em `in_progress_indicator_values.csv`. "
        "Proxies e a matriz completa (com categoria de ausência por célula) estão em "
        "`indicator_matrix_long.csv` e no `.xlsx`."
    )
    m3 = cfg.method_v03 if cfg.v03_on else None
    if m3 is not None and main in m3.groups:
        # Y-11e (motor 0.8.1): com o método v0.3 ligado para as academias, as regras do Ciclo 2 (3 pares =
        # descritivo; pilar com 50%) NÃO valem para elas; o resumo é rotulado como detalhe por indicador
        ip, plv = m3.indicator_publication, m3.pillar_levels
        out = [
            "## RESUMO — detalhe por indicador e pilar (método v0.3 para as academias)",
            "",
            f"Regras de publicação em `{main}`: as do método v0.3 (bloco \"Nota ESG, ranking e médias\" acima): "
            f"**>= {ip.full_min_peers} pares** -> nota plena; **{ip.indicative_min_peers} pares** -> nota "
            f"INDICATIVA (só 0/50/100), que conta para o pilar como componente indicativo; **menos** -> só dados; "
            f"indicadores com definições não homogêneas ({', '.join(m3.force_indicative) or 'nenhum'}) têm nota "
            f"sempre indicativa. Pilar com nota com cobertura avaliada >= {plv.indicative_min_coverage:.0%} "
            f"(plena >= {plv.full_min_coverage:.0%} e demais condições). As regras do Ciclo 2 "
            f"(>= {pub.ranking_min_peers} pares -> nota; exatamente {pub.descriptive_peers} -> descritivo, sem nota; "
            f"pilar com cobertura >= {pub.pillar_min_weighted_coverage:.0%}) seguem valendo só para os grupos fora "
            f"do método v0.3 ({', '.join(g for g in sorted(cfg.comparison_groups) if g not in m3.groups) or 'nenhum'}). "
            + tail,
            "",
        ]
    else:
        out = [
            "## RESUMO — Ciclo 2",
            "",
            f"Regras de publicação (usuário): **>= {pub.ranking_min_peers} pares comparáveis** -> ranking e nota; "
            f"**exatamente {pub.descriptive_peers}** -> comparação descritiva (valores lado a lado e distância à "
            f"mediana, sem posição nem nota, não conta para o pilar); **menos de {pub.descriptive_peers}** -> só dados "
            f"e limitações. Pilar sem nota com cobertura ponderada < {pub.pillar_min_weighted_coverage:.0%}. " + tail,
            "",
        ]
    gi = ind.filter(pl.col("group_id") == main) if main else ind.head(0)
    six = list(pub.primary_universe)
    out.append(f"### Academias (`{main}`) — universo principal: {', '.join(six)}")
    out.append(
        "Referência complementar (posicionada, não define postos): " f"{', '.join(pub.complementary_reference) or '—'}."
    )
    out.append("")
    years = sorted({y for y in gi["fiscal_year"].to_list() if y <= last}, reverse=True) if gi.height else []
    shown = six + [e for e in pub.complementary_reference if e not in six]  # demais redes: só análise complementar
    for y in years:
        gy = gi.filter((pl.col("fiscal_year") == y) & pl.col("entity_id").is_in(shown))
        ref = gy.filter(pl.col("membership") == "reference")
        states = ref.select("indicator_id", "pillar", "publication_state", "n_peers", "indicator_status").unique()
        out.append(f"#### Exercício {y}")
        for p in ("E", "S", "G"):
            ps = states.filter(pl.col("pillar") == p).sort("indicator_id")
            # motor 0.8: com o método v0.3, `ranked_indicative` entra na lista de ranqueados (rótulo no texto)
            ranked = ps.filter(pl.col("publication_state").is_in(["ranked", "ranked_indicative"]))
            descr = ps.filter(pl.col("publication_state") == "descriptive")
            other = ps.filter(~pl.col("publication_state").is_in(["ranked", "ranked_indicative", "descriptive"]))
            ranked_txt = ", ".join(
                f"{a} ({n} pares{', INDICATIVO' if st == 'ranked_indicative' else ''})"
                for a, n, st in ranked.select("indicator_id", "n_peers", "publication_state").iter_rows()
            )
            descr_txt = ", ".join(f"{a} ({n} pares)" for a, n in descr.select("indicator_id", "n_peers").iter_rows())
            other_txt = ", ".join(
                f"{a} ({n}{'; ' + st if st not in ('insufficient_peers', None) else ''})"
                for a, n, st in other.select("indicator_id", "n_peers", "indicator_status").iter_rows()
            )
            out.append(
                f"- **Pilar {p}** — ranqueados: {ranked_txt or 'nenhum'}; descritivos: {descr_txt or 'nenhum'}; "
                f"só dados: {other_txt or 'nenhum'}."
            )
            for (a,) in ranked.select("indicator_id").iter_rows():
                rows = gy.filter((pl.col("indicator_id") == a) & pl.col("score").is_not_null())
                ref_rows = rows.filter(pl.col("membership") == "reference").sort("position", "entity_id")
                pos_rows = rows.filter(pl.col("membership") != "reference").sort("entity_id")
                out.append(
                    f"  - {a} (ranking): "
                    + "; ".join(
                        f"{r['position']}º {r['entity_id']} {_v(r['value_num'], r['unit'])}{_marks(r.get('flags'))} "
                        f"(nota {_v(r['score'])})"
                        for r in ref_rows.iter_rows(named=True)
                    )
                    + "."
                    + (
                        "".join(
                            f" Referência complementar (posicionada; não ocupa posição): {r['entity_id']} "
                            f"{_v(r['value_num'], r['unit'])}, equivalente à {r.get('positioned_rank_equivalent')}ª "
                            f"posição (nota interpolada {_v(r['score'])})."
                            for r in pos_rows.iter_rows(named=True)
                        )
                    )
                )
            for (a,) in descr.select("indicator_id").iter_rows():
                rows = gy.filter(
                    (pl.col("indicator_id") == a)
                    & (pl.col("value_num").is_not_null() | pl.col("category").is_not_null())
                    & ~pl.col("status").is_in(["excluded", "missing", "not_in_table"])
                ).sort("entity_id")
                med = rows["peer_median"].drop_nulls()
                med_txt = f"; mediana {_v(med[0])}" if med.len() else ""
                forced = a in force
                kind = (
                    "comparação descritiva — definições não homogêneas (V-2), sem posição nem nota, fora da "
                    "cobertura do pilar"
                    if forced
                    else "descritivo, sem posição nem nota"
                )
                out.append(
                    f"  - {a} ({kind}{med_txt}): "
                    + "; ".join(
                        f"{r['entity_id']}{' [referência complementar]' if r['membership'] != 'reference' else ''} "
                        f"{_v(r['value_num'], r['unit']) if r['value_num'] is not None else r['category']}"
                        f"{_marks(r.get('flags'))}"
                        + (
                            f" (dif. à mediana {_v(r['distance_to_median'])})"
                            if r["distance_to_median"] is not None
                            else ""
                        )
                        for r in rows.iter_rows(named=True)
                    )
                    + "."
                )
                if forced and "descriptive_note" in rows.columns:
                    for r in rows.iter_rows(named=True):
                        if r["descriptive_note"]:
                            out.append(f"    - {r['entity_id']}: {r['descriptive_note']}")
        gp = (
            pil.filter((pl.col("group_id") == main) & (pl.col("fiscal_year") == y) & pl.col("entity_id").is_in(six))
            if "group_id" in pil.columns
            else pil.head(0)
        )
        if gp.height:
            out.append("- Pilares (cobertura ponderada; o que impede a nota):")
            for p in ("E", "S", "G"):
                pp = gp.filter(pl.col("pillar") == p).sort("entity_id")
                scored = pp.filter(pl.col("state") == "scored")
                cov = ", ".join(
                    f"{r['entity_id']} {100 * (r['weighted_coverage'] or 0):.0f}%" for r in pp.iter_rows(named=True)
                )
                ps = states.filter(pl.col("pillar") == p)
                block = [
                    f"{a} ({st}{', ' + str(n) + ' pares' if n is not None else ''})"
                    for a, st, n in ps.filter(~pl.col("publication_state").is_in(["ranked", "ranked_indicative"]))
                    .select("indicator_id", "publication_state", "n_peers")
                    .sort("indicator_id")
                    .iter_rows()
                ]
                out.append(
                    f"  - {p}: {scored.height} de {pp.height} empresas com nota. Cobertura: {cov}. "
                    f"Unidades sem nota no grupo: {', '.join(block) or 'nenhuma'}."
                )
                out.extend(_sensitivity_lines(scored, cfg))
        out.append("")
    # ---- B3 ----
    prog = t["in_progress_indicator_values"]
    for gid, partial in sorted(result.groups_partial.items()):
        g3 = ind.filter((pl.col("group_id") == gid) & (pl.col("fiscal_year") <= last))
        out.append(f"### Grupo B3 (`{gid}`) — separado, nunca cruzado com as academias")
        if cfg.b3_board_label:
            out.append(
                f'- G01, G03 e G07: **{cfg.b3_board_label}**, identificados por "FRE ano-ref Y". '
                "S08: ano pelo ano-ref do FRE − 1."
            )
        sf = g3.filter((pl.col("entity_id") == "smartfit") & (pl.col("status") != "not_in_table")).sort(
            "indicator_id", "fiscal_year"
        )
        for r in sf.iter_rows(named=True):
            when = (
                f"FRE ano-ref {r['fiscal_year']}"
                if r.get("year_basis") == "fre_reference_year"
                else f"ano {r['fiscal_year']}"
            )
            res_txt = (
                f"posição {r['position']} de {r['n_peers']}, nota {_v(r['score'])}"
                if r["score"] is not None
                else f"sem nota ({r['publication_state'] or r['status']})"
            )
            out.append(f"  - Smart Fit {r['indicator_id']} ({when}): {_v(r['value_num'], r['unit'])}; {res_txt}.")
        gp3 = (
            pil.filter(
                (pl.col("group_id") == gid)
                & (pl.col("pillar") == f"{partial}_partial")
                & (pl.col("fiscal_year") <= last)
            )
            if "group_id" in pil.columns
            else pil.head(0)
        )
        for y in sorted(set(gp3["fiscal_year"].to_list())):
            py = gp3.filter((pl.col("fiscal_year") == y) & (pl.col("state") == "scored"))
            if py.height == 0:
                continue
            sfp = py.filter(pl.col("entity_id") == "smartfit")
            pos = 1 + py.filter(pl.col("score") > sfp["score"][0]).height if sfp.height else None
            sf_txt = f"; Smart Fit {_v(sfp['score'][0])}, posição {pos} de {py.height}" if sfp.height else ""
            out.append(
                f"  - Governança (conselho) — parcial, FRE ano-ref {y}: {py.height} entidades com nota{sf_txt}. "
                "Não é nota do pilar G nem ESG."
            )
        n_prog = prog.filter(pl.col("group_id") == gid).height if "group_id" in prog.columns else 0
        out.append(
            f"- Fotografias posteriores ao último exercício encerrado: {n_prog} linha(s), fora do ranking "
            "(`in_progress_indicator_values.csv`)."
        )
        bv = t.get("b3_indicator_values")
        if bv is not None and bv.height:
            bv = bv.filter(pl.col("group_id") == gid)
            out.append(
                "- Indicadores EXIBIDOS SEM NOTA (regras B3 v0.3, `b3_indicator_values.csv`): sem direção "
                "defensável na matriz, nenhum entra em nota, posição de desempenho ou agregado. "
                "A ordem é só descritiva (1 = maior valor)."
            )
            focal = list(cfg.comparison_groups[gid].include_focal) if gid in cfg.comparison_groups else ["smartfit"]
            for r in (
                bv.filter(
                    pl.col("entity_id").is_in(focal) & (pl.col("publication_state") != "in_progress_not_published")
                )
                .sort("entity_id", "indicator_id", "fiscal_year")
                .iter_rows(named=True)
            ):
                v = r["value_text"] if r["value_text"] is not None else _v(r["value_num"], r["unit"])
                extra = (
                    f"ordem descritiva {r['order_desc']} de {r['n_with_value']}, mediana {_v(r['group_median'])}"
                    if r["order_desc"] is not None
                    else (
                        f"distribuição: {r['group_distribution']}"
                        if r["group_distribution"]
                        else (r["exclusion_reason"] or "")
                    )
                )
                who = "Smart Fit" if r["entity_id"] == "smartfit" else r["entity_id"]
                out.append(f"  - {who} {r['indicator_id']} ({r['period_label'] or r['fiscal_year']}): {v}; {extra}.")
        out.append("")
    for sid, (slabel, st) in sorted(result.scenarios.items()):
        si = st["indicator_scores"]
        if "publication_state" not in si.columns:
            continue
        si = si.filter(
            (pl.col("fiscal_year") <= last)
            & (pl.col("membership") == "reference")
            & (pl.col("publication_state") == "exploratory_inconclusive")
            & (pl.col("group_id") == main)
        )
        inds = ", ".join(
            f"{y}/{a} ({n} pares)"
            for y, a, n in si.select("fiscal_year", "indicator_id", "n_peers")
            .unique()
            .sort("fiscal_year", "indicator_id")
            .iter_rows()
        )
        out.append(
            f"- Cenário `{sid}` — **INCONCLUSIVO** ({slabel}): indicadores das academias que só ganham nota "
            f"com o mínimo reduzido: {inds or 'nenhum'}. Nunca substitui o oficial."
        )
    out.append("")
    return out


def v04_section(result: ScoringResult) -> list[str]:
    """Bloco das correções da auditoria da v0.3 (V-1, V-7, V-9, V-14)."""
    t = result.tables
    out = ["## Controles da v0.4 (auditoria da v0.3)", ""]
    dr = t.get("dropped_rows")
    n_err = n_warn = 0
    if dr is not None and "severity" in dr.columns:
        n_err = dr.filter(pl.col("severity") == "error").height
        n_warn = dr.filter(pl.col("severity") != "error").height
    out.append(
        f"- V-1: linhas `use` da tabela harmonizada descartadas pelo motor: {n_err} fora do catálogo de risco "
        f"(qualquer uma faz a execução falhar) e {n_warn} do catálogo de risco (aviso; `dropped_rows.csv`). "
        "Perímetro `unstated` é aceito no catálogo de risco, com marca."
    )
    if n_warn:
        out.append(
            _md_table(
                dr.filter(pl.col("severity") != "error").sort("indicator_id", "entity_id", "fiscal_year"),
                ["indicator_id", "entity_id", "fiscal_year", "stage", "reason"],
            )
        )
    r = t["risk_panel"]
    if "legacy_alert_v03" in r.columns:
        gone = (
            r.filter(pl.col("legacy_alert_v03") & ~pl.col("critical_alert"))
            .unique(subset=["entity_id", "fiscal_year", "indicator_id", "value_display"])
            .sort("entity_id", "fiscal_year")
        )
        out.append(
            f"- V-7: G19 alerta só com opinião modificada; G20 só com republicação declarada material. Casos que "
            f"deixaram de alertar: {gone.height}."
        )
        if gone.height:
            out.append(_md_table(gone, ["fiscal_year", "entity_id", "indicator_id", "value_display"]))
    for gid, div in sorted(result.board_divergences.items()):
        years = sorted({y for _, y in div})
        last = result.bundle.config.publication.last_closed_fiscal_year if result.bundle.config.publication else 9999
        per_year = (
            ", ".join(
                f"ano-ref {y}{' (em curso, fora do ranking)' if y > last else ''}: "
                f"{sum(1 for _, yy in div if yy == y)}"
                for y in years
            )
            or "nenhum"
        )
        out.append(
            f"- V-9 (`{gid}`): entidades-ano com `tamanho_do_conselho_divergente_entre_secoes` (7.3 × 7.1D, "
            f"mesma versão do FRE; marcadas, não excluídas): {len(div)} ({per_year})."
        )
        sf = sorted((y, m) for (e, y), m in div.items() if e == "smartfit")
        for y, m in sf:
            out.append(f"  - Smart Fit, FRE ano-ref {y}: {m}")
    ce = result.company_estimates
    out.append(
        f"- V-14: observações vigentes marcadas como estimativa da própria empresa (critério explícito: "
        f"\"estimativa da (própria) empresa/companhia\", \"estimado pela (própria) empresa\", "
        f"\"estimated_by_company\" em flag ou base): {len(ce)} observação(ões) em "
        f"{len({(c['indicator_id'], c['entity_id'], c['fiscal_year']) for c in ce})} célula(s); "
        "exibidas com natureza `estimated`, nunca entram em nota."
    )
    out.append("")
    return out


_CONF_TXT = {"alto": "alto", "médio": "médio", "baixo": "baixo"}


def _lv(level, conf=None) -> str:
    if level in (None, "sem_nota"):
        return "sem nota"
    return f"{level}" + (f", confiança {conf}" if conf else "")


LOW_SCORE_NOTE_MAX = 15.0  # Y-11d/Y-15: nota de pilar <= este valor recebe a explicação de posição relativa
LOW_ZERO_TXT = "posição relativa: último entre os pares nos indicadores avaliados; não é nível absoluto"
LOW_SOME_TXT = "posição relativa: entre os últimos dos pares nos indicadores avaliados; não é nível absoluto"
LOW_RUBRIC_TXT = "nível 0 nas rubricas avaliadas (mapa fixo de nível de gestão); não é desempenho absoluto"


def _pct(x) -> str:
    return "—" if x is None else f"{100 * x:.0f}%"


def _note_cell(score, level, conf, ev, stc, nd=1) -> str:
    """Y-11a: nota com nível, confiança, cobertura dos temas avaliados e cobertura estrutural ao lado."""
    if level in (None, "sem_nota") or score is None:
        return "sem nota"
    return (
        f"{_fmt(score, nd)} ({level}, confiança {conf or '—'}; cob. temas avaliados {_pct(ev)}; "
        f"cob. estrutural {_pct(stc)})"
    )


def _esg_cov(x: dict, pmap: dict, weights: dict) -> tuple[float | None, float | None]:
    """Coberturas do ESG (descritivas; mesma regra do dashboard): avaliada = média das coberturas avaliadas dos
    pilares USADOS pelos pesos efetivos; estrutural = soma pelos pesos OFICIAIS (pilar sem nota conta 0)."""
    w = {k: float(v) for k, v in (z.split(":") for z in (x.get("weights_used") or "").split(";") if z)}
    if not w:
        return None, None
    key = (x["entity_id"], x["fiscal_year"])
    ev = sum(wt * (pmap.get((*key, k), {}).get("evaluated_coverage") or 0.0) for k, wt in w.items())
    stc = sum(weights[k] * (pmap.get((*key, k), {}).get("structural_coverage") or 0.0) for k in w)
    return ev, stc


def _proxy_perimeter(b, proxy_id: str) -> str | None:
    if b.proxies is None:
        return None
    m = b.proxies.by_id().get(proxy_id)
    return None if m is None else (m.model_extra or {}).get("perimeter")


def _low_notes(e: str, y: int, x: dict, pmap: dict, gi: pl.DataFrame, b) -> list[str]:
    """Y-11d / Y-15: nota 0 ou muito baixa obtida por posição não é nível absoluto (com o perímetro do proxy)."""
    out = []
    for pil in ("E", "S", "G"):
        sc, lv = x.get(f"{pil}_score"), x.get(f"{pil}_level")
        if lv in (None, "sem_nota") or sc is None or sc > LOW_SCORE_NOTE_MAX + 1e-9:
            continue
        pr = pmap.get((e, y, pil), {})
        if (pr.get("share_rubric") or 0.0) >= 1.0 - 1e-9:
            txt = LOW_RUBRIC_TXT if sc <= 1e-9 else LOW_SOME_TXT
        else:
            txt = LOW_ZERO_TXT if sc <= 1e-9 else LOW_SOME_TXT
        line = f"- {e}, pilar {pil} = {_fmt(sc)}: {txt}."
        if "score_source" in gi.columns:
            px = gi.filter((pl.col("entity_id") == e) & (pl.col("pillar") == pil) & (pl.col("score_source") == "proxy"))
            for z in px.iter_rows(named=True):
                per = _proxy_perimeter(b, z["proxy_id"])
                line += (
                    f" Inclui o proxy {z['proxy_id']} em {z['indicator_id']} (peso × {z['proxy_weight_factor']:g})"
                    + (f"; perímetro do proxy: {per}" if per else "")
                    + "."
                )
        out.append(line)
    return out


def _sbs_pos(z: dict, k: str) -> str:
    v = z[f"{k}_position"]
    if v is not None:
        return str(v)
    if z[f"{k}_score"] is None:
        return "—"
    pu = z.get(f"{k}_pillars_used")
    return "parcial" + (f" ({pu.replace(',', '+')})" if pu else "")


def v03_section(result: ScoringResult) -> list[str]:
    """Bloco do topo com o método v0.3: nota ESG, ranking principal, ESG parcial, médias (duas bases),
    oficial × C17 lado a lado e resumo da sensibilidade."""
    from seib.scoring.engine_v03 import scenario_label, side_by_side

    b = result.bundle
    p = b.config.method_v03
    t = result.tables
    esg, rk, gs = t["esg_performance"], t["rankings"], t.get("group_stats")
    sens, stab = t.get("sensitivity_v03"), t.get("ranking_stability")
    ind = t["indicator_scores"]
    pil_t = t["pillar_scores"]
    partial = t.get("esg_partial")
    scope = p.esg.ranking_scope
    plc = p.pillar_levels
    out = [
        "## Nota ESG, ranking e médias — PRELIMINAR (método v0.3)",
        "",
        "> **Notas indicativas dependem de regras de método, não só de dado:** indicador com 3 pares (nota só "
        "0/50/100), temas não avaliados com peso redistribuído, proxy com desconto ×"
        f"{p.proxies.weight_factor:g} só para quem não tem o dado direto, rubricas de gestão (teto "
        f"{p.weighting.rubric_weight_cap if p.weighting.rubric_weight_cap is not None else 'nenhum'}), "
        "indicador forçado a indicativo "
        f"({', '.join(p.force_indicative) or 'nenhum'}) e ESG renormalizado quando falta pilar. Leia sempre o "
        "nível (plena / indicativa), o grau de confiança e as duas coberturas ao lado da nota; ausência nunca "
        "vira zero. Nota de pilar é POSIÇÃO RELATIVA entre poucas academias, não nível absoluto.",
        "",
        f"Regras: indicador pleno com >= {p.indicator_publication.full_min_peers} pares, indicativo com "
        f"{p.indicator_publication.indicative_min_peers}; pilar com nota se >= {plc.min_scored_units} "
        f"unidades e cobertura avaliada >= {plc.indicative_min_coverage:.0%} (plena >= "
        f"{plc.full_min_coverage:.0%}"
        + (
            f", cobertura estrutural >= {plc.full_min_structural_coverage:.0%}"
            if plc.full_min_structural_coverage is not None
            else ""
        )
        + f" e demais condições); ESG com >= {p.esg.min_pillars} pilares "
        f"incluindo {', '.join(p.esg.required_pillars)}; pesos "
        + ", ".join(f"{k} {v:.2f}" for k, v in p.esg.weights.items())
        + "; ranking ESG principal: "
        + (
            "**só empresas com os três pilares** (`ranking_scope: all_pillars`); quem tem dois pilares fica na "
            "tabela de ESG parcial, sem posição comum."
            if scope == "all_pillars"
            else "todas as empresas com nota ESG, com dois ou três pilares (`ranking_scope: any`)."
        ),
        "",
        "Cobertura dos temas avaliados = parcela do peso dos temas avaliados no grupo que a empresa cobre; "
        "cobertura estrutural = parcela do peso de TODOS os temas da estrutura do pilar (inclusive os não "
        "avaliados). No ESG, as duas são médias das dos pilares (avaliada pelos pesos usados; estrutural pelos "
        "pesos oficiais, pilar sem nota conta 0).",
        "",
    ]
    last = b.config.publication.last_closed_fiscal_year if b.config.publication else 9999
    sbs = side_by_side(sens, p)
    for gid in p.groups:
        ge = esg.filter(pl.col("group_id") == gid) if "group_id" in esg.columns else esg.head(0)
        if ge.height == 0 or "esg_level" not in ge.columns:
            continue
        gp = pil_t.filter((pl.col("group_id") == gid) & (pl.col("membership") == "reference"))
        pmap = {(r["entity_id"], r["fiscal_year"], r["pillar"]): r for r in gp.iter_rows(named=True)}
        # os dois exercícios encerrados mais recentes (2021–2023 seguem calculados, sem garantia de cobertura:
        # tabelas completas em esg_performance.csv, pillar_scores.csv e group_stats.csv)
        years = sorted({y for y in ge["fiscal_year"].to_list() if y <= last}, reverse=True)[:2]
        for y in years:
            gy = ge.filter((pl.col("fiscal_year") == y) & (pl.col("membership") == "reference"))
            r = rk.filter(
                (pl.col("group_id") == gid) & (pl.col("fiscal_year") == y) & (pl.col("ranking") == "esg_performance")
            )
            pos = {x["entity_id"]: x for x in r.iter_rows(named=True)}
            gi = ind.filter(
                (pl.col("group_id") == gid) & (pl.col("fiscal_year") == y) & (pl.col("membership") == "reference")
            )
            out.append(f"### `{gid}` — exercício {y}")
            out.append("")
            out.append(
                "Ranking ESG principal"
                + (" (só empresas com E, S e G)" if scope == "all_pillars" else "")
                + ". Cada nota traz nível, confiança, cobertura dos temas avaliados e cobertura estrutural."
            )
            out.append("")
            out.append("| Posição | Empresa | ESG | Pilares usados | E | S | G | Empate técnico |")
            out.append("|---|---|---|---|---|---|---|---|")
            rows = sorted(
                gy.iter_rows(named=True),
                key=lambda x: ((pos.get(x["entity_id"]) or {}).get("position") or 99, x["entity_id"]),
            )
            low, ties = [], []
            for x in rows:
                e = x["entity_id"]
                pr = pos.get(e)
                ev, stc = _esg_cov(x, pmap, p.esg.weights)
                cells = []
                for pil in ("E", "S", "G"):
                    pz = pmap.get((e, y, pil), {})
                    cells.append(
                        _note_cell(
                            x.get(f"{pil}_score"),
                            x.get(f"{pil}_level"),
                            x.get(f"{pil}_confidence"),
                            pz.get("evaluated_coverage"),
                            pz.get("structural_coverage"),
                        )
                    )
                used = x.get("pillars_used") or "—"
                if x.get("renormalized"):
                    used += " (renormalizado)"
                in_main = pr is not None and pr.get("position") is not None
                if pr is not None and not in_main:
                    used += " — fora do ranking principal (ESG parcial)"
                p_txt = pr["position"] if in_main else "—"
                tie = (pr or {}).get("technical_tie_with")
                if tie and in_main:
                    ties.append(f"{e} ({p_txt}ª) com {tie.replace(',', ', ')}")
                out.append(
                    f"| {p_txt} | {e} | "
                    f"{_note_cell(x['esg_score'], x['esg_level'], x.get('esg_confidence'), ev, stc, 2)} | "
                    f"{used} | " + " | ".join(cells) + f" | {(tie or '—') if in_main else '—'} |"
                )
                low.extend(_low_notes(e, y, x, pmap, gi, b))
            out.append("")
            if ties:
                out.append(
                    "**Empate técnico** (diferença de nota menor que a faixa dos pesos alternativos C07–C09; "
                    "a ordem entre essas empresas não é sustentada): " + "; ".join(ties) + "."
                )
                out.append("")
            glob = [x["entity_id"] for x in rows if "piso global" in (x.get("esg_flags") or "")]
            cond = [x["entity_id"] for x in rows if "cenário C21b" in (x.get("esg_flags") or "")]
            if glob:
                out += [
                    "**Todas estas notas são condicionais aos pisos legais** (usam rubricas com piso legal não "
                    "verificado em alguma das jurisdições do conjunto; o cenário C21, sem essas rubricas, reordena "
                    "o ranking): " + ", ".join(glob) + ".",
                    "",
                ]
            if cond:
                out += [
                    "**Piso não verificado na jurisdição da própria empresa** (cenário C21b): " + ", ".join(cond) + ".",
                    "",
                ]
            est = [
                f"{x['entity_id']} ({f.split('(', 1)[1].rstrip(')')})"
                for x in rows
                for f in (x.get("esg_flags") or "").split(" | ")
                if f.startswith("USA ESTIMATIVA")
            ]
            if est:
                out += ["**Nota ESG que usa estimativa:** " + "; ".join(est) + ".", ""]
            high = [
                f"{x['entity_id']} {pil} {_fmt(x.get(f'{pil}_score'), 1)}"
                for x in rows
                for pil in ("E", "S", "G")
                if x.get(f"{pil}_score") is not None
                and x.get(f"{pil}_level") not in (None, "sem_nota")
                and x[f"{pil}_score"] >= 90
            ]
            if high:
                out += [
                    "Notas de pilar muito altas (>= 90) também são posição relativa entre poucos pares, não nível "
                    "absoluto: " + "; ".join(high) + ".",
                    "",
                ]
            if low:
                out += [
                    f"Notas de pilar zero ou muito baixas (<= {LOW_SCORE_NOTE_MAX:g}) são posição relativa entre "
                    "poucos pares, não nível absoluto:",
                    *low,
                    "",
                ]
            if partial is not None and "group_id" in partial.columns:
                pz = partial.filter((pl.col("group_id") == gid) & (pl.col("fiscal_year") == y)).sort("entity_id")
                out.append(
                    "**ESG parcial — fora do ranking principal, sem posição comum** (`esg_partial.csv`): "
                    + ("nenhuma empresa." if pz.height == 0 else "")
                )
                if pz.height:
                    out.append("")
                    out.append("| Empresa | Pilares usados | Sem | ESG | Motivo |")
                    out.append("|---|---|---|---|---|")
                    for z in pz.iter_rows(named=True):
                        ev, stc = _esg_cov({**z, "fiscal_year": y}, pmap, p.esg.weights)
                        out.append(
                            f"| {z['entity_id']} | {z['pillars_used']} | {z['missing_pillars']} | "
                            f"{_note_cell(z['score'], z['level'], z['confidence'], ev, stc, 2)} | "
                            f"{z['reason']} |"
                        )
                out.append("")
            if gs is not None and gs.height:
                g = gs.filter((pl.col("group_id") == gid) & (pl.col("fiscal_year") == y))
                bases = (
                    [
                        ("ESG", "all_pillars", "ESG — base principal (só três pilares = ranking principal)"),
                        ("ESG", "all", "ESG — todas as empresas com nota (dois ou três pilares)"),
                    ]
                    if scope == "all_pillars"
                    else [("ESG", "all", "ESG")]
                )
                bases += [(m, "all", m) for m in ("E", "S", "G")]
                parts = []
                for m, base, name in bases:
                    s = g.filter((pl.col("measure") == m) & (pl.col("base") == base))
                    if s.height == 0 or not s["n"][0]:
                        parts.append(f"- {name}: nenhuma empresa com nota.")
                        continue
                    s0 = s.row(0, named=True)
                    foc = ""
                    if s0["focal_score"] is not None:
                        foc = (
                            f" {s0['focal_entity']}: {_fmt(s0['focal_score'], 2)} ({s0['focal_level']}), posição "
                            f"{s0['focal_position']} de {s0['n']}, {_fmt(s0['focal_minus_mean'], 2)} da média e "
                            f"{_fmt(s0['focal_minus_median'], 2)} da mediana."
                        )
                    elif s0.get("focal_entity") and base == "all_pillars":
                        foc = f" {s0['focal_entity']}: fora desta base."
                    parts.append(
                        f"- {name}: n = {s0['n']} ({s0['n_full']} plenas, {s0['n_indicative']} indicativas); "
                        f"média {_fmt(s0['mean'], 2)}; mediana {_fmt(s0['median'], 2)}; melhor "
                        f"{s0['best_entity']} {_fmt(s0['best'], 2)}; pior {s0['worst_entity']} "
                        f"{_fmt(s0['worst'], 2)}.{foc}"
                    )
                out += [
                    "Médias do grupo (só o conjunto de referência com nota; versão só plenas em `group_stats.csv`):",
                    *parts,
                    "",
                ]
            sb = [z for z in sbs["rows"] if z["group_id"] == gid and z["fiscal_year"] == y]
            if sb:
                out.append(
                    f"**Oficial × {sbs['scenario_id']} lado a lado** — {sbs['label_official']} × "
                    f"\"{sbs['label_scenario']}\". {sbs['note']}"
                )
                out.append("")
                out.append(
                    f"| Empresa | Oficial: ESG | nível | posição | {sbs['scenario_id']}: ESG | nível | posição |"
                )
                out.append("|---|---|---|---|---|---|---|")
                for z in sorted(sb, key=lambda z: (z["official_position"] or 99, z["entity_id"])):
                    out.append(
                        f"| {z['entity_id']} | {_fmt(z['official_score'], 2)} | {_lv(z['official_level'])} | "
                        f"{_sbs_pos(z, 'official')} | {_fmt(z['scenario_score'], 2)} | "
                        f"{_lv(z['scenario_level'])} | {_sbs_pos(z, 'scenario')} |"
                    )
                out.append("")
                st_ = sorted(
                    {
                        " × ".join(sorted([z["entity_id"], *z["scenario_tie_with"].split(",")]))
                        for z in sb
                        if z.get("scenario_tie_with")
                    }
                )
                if st_:
                    out += [
                        f"**Empate técnico no {sbs['scenario_id']}** (mesma regra do oficial): "
                        + "; ".join(st_)
                        + ". A ordem entre essas empresas não é sustentada nessa versão.",
                        "",
                    ]
            elif sbs["label_scenario"] is None:
                out += [f"- Oficial × C17 lado a lado: {sbs['note']}.", ""]
            if "C29" in p.sensitivity.scenarios and sens is not None:
                # auditoria da v0.10 (V10-1): pesos oficiais × pesos anteriores, sempre lado a lado
                sw = side_by_side(sens, p, "C29")
                sbw = [z for z in sw["rows"] if z["group_id"] == gid and z["fiscal_year"] == y]
                if sbw:
                    w = p.esg.weights
                    out += [
                        f"**Oficial × pesos anteriores (C29) lado a lado.** Os pesos oficiais (E {w['E']:.0%}, S "
                        f"{w['S']:.0%}, G {w['G']:.0%}) foram definidos pelo usuário **depois** de conhecidos os "
                        "resultados com os pesos anteriores (30/35/35). A ordem dentro de um empate técnico "
                        "depende dessa escolha; nenhuma liderança isolada é sustentada.",
                        "",
                        "| Empresa | Oficial: ESG | posição | Pesos 30/35/35: ESG | posição |",
                        "|---|---|---|---|---|",
                    ]
                    for z in sorted(sbw, key=lambda z: (z["official_position"] or 99, z["entity_id"])):
                        out.append(
                            f"| {z['entity_id']} | {_fmt(z['official_score'], 2)} | {_sbs_pos(z, 'official')} | "
                            f"{_fmt(z['scenario_score'], 2)} | {_sbs_pos(z, 'scenario')} |"
                        )
                    out.append("")
            if "unit_kind" in gi.columns:
                rub_cells = gi.filter(pl.col("unit_kind") == "rubric_level")
                with_level = rub_cells.filter(pl.col("rubric_level").is_not_null()).height
                n_pass = rub_cells.filter(pl.col("detail") == "rubric_pass_incomplete").height
                out.append(
                    f"- Rubricas: {with_level} de {rub_cells.height} células com nível; {n_pass} sem passada "
                    "uniforme registrada (`rubric_passes`), portanto sem nível e sem nota. "
                    + ("**Esta nota não inclui rubricas.**" if with_level == 0 else "")
                )
                if "rubric_exclusions" in rub_cells.columns:
                    exc = rub_cells.filter(pl.col("rubric_exclusions").is_not_null())
                    if exc.height:
                        n_obs = sum(len(json.loads(v)) for v in exc["rubric_exclusions"])
                        out.append(
                            f"- Exclusões de critério (`criterion_exclusions` do arquivo de rubricas): {n_obs} "
                            f"observação(ões) retirada(s) em {exc.height} célula(s) (coluna `rubric_exclusions` "
                            "de `indicator_scores`, com kind, decisão e motivo)."
                        )
                px = gi.filter(pl.col("score_source") == "proxy") if "score_source" in gi.columns else gi.head(0)
                for z in px.iter_rows(named=True):
                    per = _proxy_perimeter(b, z["proxy_id"])
                    out.append(
                        f"- Proxy: {z['entity_id']} em {z['indicator_id']} por {z['proxy_id']} "
                        f"({z['proxy_mode']}; valor {_v(z['proxy_value'], z['proxy_unit'])}; nota "
                        f"{_v(z['proxy_score'])}; peso × {z['proxy_weight_factor']:g}"
                        + (f"; perímetro do proxy: {per}" if per else "")
                        + ")."
                    )
                ri = gi.filter(pl.col("publication_level") == "indicative").select("indicator_id", "n_peers").unique()
                if ri.height:
                    out.append(
                        "- Indicadores com nota INDICATIVA: "
                        + ", ".join(
                            f"{a} ({n} pares"
                            + (", indicativo forçado (definições não homogêneas)" if a in p.force_indicative else "")
                            + ")"
                            for a, n in ri.sort("indicator_id").iter_rows()
                        )
                        + "."
                    )
                out.append("")
            if sens is not None and sens.height and stab is not None and stab.height:
                st = stab.filter((pl.col("group_id") == gid) & (pl.col("fiscal_year") == y))
                ent = st.filter(pl.col("entity_id") != "__group__").sort("entity_id")
                grp = st.filter(pl.col("entity_id") == "__group__")
                out.append(
                    f"Sensibilidade ({len(p.sensitivity.scenarios)} cenários, `sensitivity_v03.csv`; nunca "
                    "substituem o oficial; posições no ranking ESG PRINCIPAL vigente em cada cenário):"
                )
                for z in ent.iter_rows(named=True):
                    rng = "—" if z["min_position"] is None else f"{z['min_position']}ª–{z['max_position']}ª"
                    out.append(
                        f"- {z['entity_id']}: oficial {z['official_position'] or 'sem posição'}; posições "
                        f"{rng} em {z['n_scenarios_ranked']} de {z['n_scenarios_total']} cenários; "
                        f"classe **{z['stability_class']}**."
                        + (
                            f" Só nos {z['n_scenarios_same_base']} cenários com as mesmas empresas do ranking "
                            f"principal oficial: {z['min_position_same_base']}ª–{z['max_position_same_base']}ª."
                            if z.get("min_position_same_base") is not None
                            else ""
                        )
                    )
                if grp.height:
                    g0 = grp.row(0, named=True)
                    out.append(
                        f"- Grupo: três primeiros na mesma ordem em {g0['top3_same_order']} e no mesmo conjunto "
                        f"em {g0['top3_same_set']} de {g0['n_scenarios_eligible']} cenários com >= 3 "
                        f"empresas ranqueadas; mediana do tau-b de Kendall {_fmt(g0['kendall_tau_median'], 2)}."
                    )
                sy = sens.filter(
                    (pl.col("group_id") == gid)
                    & (pl.col("fiscal_year") == y)
                    & (pl.col("measure") == "ESG")
                    & (pl.col("scenario_id") != "C00")
                )
                none = sorted(
                    {
                        s
                        for s in sy["scenario_id"].unique().to_list()
                        if sy.filter((pl.col("scenario_id") == s) & pl.col("score").is_not_null()).height == 0
                    }
                )
                if none:
                    out.append(
                        "- Cenários sem nenhuma nota ESG: "
                        + "; ".join(f"{s} ({scenario_label(p, s)})" for s in none)
                        + "."
                    )
                out.append("")
    return out


def markdown(result: ScoringResult) -> str:
    b = result.bundle
    prov = b.provenance()
    t = result.tables
    lines = [f"# {b.config.label}", "", f"> **PRELIMINAR — não validado.** {CAVEAT}", ""]
    if prov.get("pending_user_approval"):
        lines += [
            f"> **{prov['pending_user_approval']}**",
            "",
            "> As regras acima foram aplicadas por recomendação do architect e não têm aprovação explícita do "
            "usuário; a troca S16->S17 não tem efeito enquanto nenhum dos dois indicadores tiver pares.",
            "",
        ]
    if b.config.v03_on:
        lines += v03_section(result)
    lines += summary_v03(result) if b.config.publication is not None else summary(result)
    if b.config.publication_v04 is not None:
        lines += v04_section(result)
    lines += ["## Limitações", ""]
    lines += [f"- {x}" for x in LIMITATIONS]
    lines += [
        "",
        "## Proveniência",
        "",
        f"- Configuração: `{prov['config_version']}` (sha256 `{prov['config_sha256'][:12]}…`)",
        f"- Papéis dos indicadores: `{prov['roles_version']}` (sha256 `{prov['roles_sha256'][:12]}…`)",
        f"- Insumos harmonizados: `{prov['harmonized_version']}` "
        f"(sha256 `{(prov['harmonized_sha256'] or '')[:12]}…`)",
        f"- Motor: `seib.scoring@{ENGINE_VERSION}`; derivações em Gold: "
        f"{len(result.derivations_created)} derivação(ões) da tabela harmonizada "
        "(`derivations`, `derivation_inputs`); o motor não escreve em Silver",
        "",
        "## Grupos de comparação",
        "",
        _md_table(
            t["groups"], ["group_id", "state", "reference_set", "positioned_only", "pillars", "fiscal_years", "note"]
        ),
    ]
    ind = t["indicator_scores"]
    esg = t["esg_performance"]
    rank = t["rankings"]
    pil = t["pillar_scores"]
    for g in t["groups"].iter_rows(named=True):
        gid = g["group_id"]
        lines += [f"## Grupo `{gid}` — {g['description']}", ""]
        if g["state"] != "ok":
            lines += [f"**Grupo sem entidades.** {g['note'] or ''}", ""]
            continue
        gi = ind.filter(pl.col("group_id") == gid)
        years = sorted(set(gi["fiscal_year"].to_list())) if gi.height else []
        if not years:
            lines += ["_(sem exercícios com insumos harmonizados)_", ""]
        for y in years:
            lines += [
                f"### {_year_heading(gi, y, gid in result.groups_partial)}",
                "",
                "#### Indicadores: pares elegíveis e estado",
                "",
            ]
            st = (
                gi.filter((pl.col("fiscal_year") == y) & (pl.col("membership") == "reference"))
                .group_by("indicator_id", "pillar", "theme", "indicator_status", "n_peers")
                .agg(pl.col("status").filter(pl.col("status") == "scored").len().alias("n_scored"))
                .sort("pillar", "indicator_id")
            )
            lines.append(_md_table(st, ["pillar", "theme", "indicator_id", "n_peers", "indicator_status", "n_scored"]))
            ge = (
                esg.filter((pl.col("group_id") == gid) & (pl.col("fiscal_year") == y))
                if "group_id" in esg.columns
                else esg.head(0)
            )
            lines += ["#### Pilares por entidade", ""]
            lines.append(
                _md_table(
                    ge.sort("membership", "entity_id"),
                    [
                        "entity_id",
                        "membership",
                        "E_state",
                        "E_score",
                        "E_weighted_coverage",
                        "S_state",
                        "S_score",
                        "S_weighted_coverage",
                        "G_state",
                        "G_score",
                        "G_weighted_coverage",
                    ],
                )
            )
            has_rank = "group_id" in rank.columns
            gr = rank.filter((pl.col("group_id") == gid) & (pl.col("fiscal_year") == y)) if has_rank else rank.head(0)
            lines += ["#### Ranking ESG Performance (só entidades com consolidação)", ""]
            base = gr.filter(pl.col("ranking") == "esg_performance").sort("position", "entity_id") if has_rank else gr
            if base.height == 0 and (g.get("output_mode") or "full") != "full":
                lines += [f"**Sem ESG Performance para este grupo** ({g['output_mode']}).", ""]
            elif base.height == 0:
                lines += [
                    "**Não há consolidação neste exercício:** nenhuma entidade tem todos os pilares com nota "
                    "(política `" + b.config.esg_performance.missing_pillar_policy + "`).",
                    "",
                ]
                reasons = ge.select("entity_id", "esg_reason").sort("entity_id") if ge.height else ge
                lines.append(_md_table(reasons, ["entity_id", "esg_reason"]) if ge.height else "")
            else:
                sens_cols = [c for c in ge.columns if c.startswith("sens_")]
                tbl = base.join(ge.select("entity_id", *sens_cols, "sensitivity_range"), on="entity_id", how="left")
                lines.append(
                    _md_table(
                        tbl,
                        [
                            "position",
                            "entity_id",
                            "membership",
                            "score",
                            *sens_cols,
                            "sensitivity_range",
                            "technical_tie_with",
                            "critical_alerts",
                        ],
                    )
                )
                lines += [
                    "Diferenças menores que a faixa de sensibilidade aparecem como empate técnico. Alertas "
                    "críticos exigem revisão humana antes de qualquer divulgação.",
                    "",
                ]
            for p in ("E", "S", "G", "E_partial", "S_partial", "G_partial"):
                if not has_rank:
                    break
                pr = gr.filter(pl.col("ranking") == f"pillar_{p}").sort("position", "entity_id")
                if pr.height:
                    title = (
                        f"Ranking do pilar {p}"
                        if "_partial" not in p
                        else f"Ranking — {g['output_mode'].split(';')[0].replace('partial: ', '')} "
                        "(PARCIAL: só indicadores de conselho; não é nota do pilar nem ESG)"
                    )
                    lines += [f"#### {title}", ""]
                    lines.append(_md_table(pr, ["position", "entity_id", "membership", "score", "critical_alerts"]))
        # ranking por empresa
        gp = pil.filter(pl.col("group_id") == gid) if "group_id" in pil.columns else pil.head(0)
        if gp.height:
            lines += ["### Visão por empresa (todos os exercícios)", ""]
            lines.append(
                _md_table(
                    gp.sort("entity_id", "fiscal_year", "pillar"),
                    ["entity_id", "fiscal_year", "pillar", "state", "score", "weighted_coverage", "missing_units"],
                    max_rows=400,
                )
            )
    d = t["ddq"]
    v4 = b.config.publication_v04
    if "ddq_score" in d.columns and v4 is not None and not v4.ddq_aggregate_comparison:
        lines += [
            "## Disclosure & Data Quality — componentes por entidade (sem nota agregada e sem ranking)",
            "",
            "V-6: a profundidade de coleta do SEIB difere entre empresas; por isso o DDQ não é comparado entre "
            "entidades. " + ("Sem DDQ no grupo B3." if not v4.ddq_for_b3 else ""),
            "",
        ]
        lines.append(
            _md_table(
                d.sort("group_id", "fiscal_year", "entity_id"),
                [
                    "group_id",
                    "fiscal_year",
                    "entity_id",
                    "R_traceability",
                    "C_coverage",
                    "A_assurance",
                    "T_timeliness",
                    "timeliness_days",
                    "K_state",
                    "evidence_class_distribution",
                ],
                300,
            )
        )
    elif "ddq_score" in d.columns:
        lines += ["## Disclosure & Data Quality (separado; nunca multiplica o desempenho)", ""]
        lines.append(
            _md_table(
                d.sort("group_id", "fiscal_year", "entity_id"),
                [
                    "group_id",
                    "fiscal_year",
                    "entity_id",
                    "ddq_score",
                    "R_traceability",
                    "C_coverage",
                    "A_assurance",
                    "T_timeliness",
                    "K_state",
                    "evidence_class_distribution",
                ],
                300,
            )
        )
    r = t["risk_panel"]
    lines += [
        "## Risk & Controversy",
        "",
        "Estado geral: **não avaliado** — sem base externa de controvérsias "
        "validada para comparação. Painel de eventos autodeclarados abaixo (só alertas críticos).",
        "",
    ]
    if "critical_alert" in r.columns:
        lines.append(
            _md_table(
                r.filter(pl.col("critical_alert")).sort("group_id", "fiscal_year", "entity_id"),
                ["group_id", "fiscal_year", "entity_id", "indicator_id", "source", "value_display"],
            )
        )
    c = t["controversy_counts"]
    if "n_events" in c.columns and c.height:
        lines += [
            "### Eventos de controvérsia coletados — NÃO comparáveis entre empresas",
            "",
            "Contagens dependem da cobertura da busca (viés de cobertura); não são medida de risco.",
            "",
        ]
        agg = (
            c.filter(pl.col("group_id") == c["group_id"][0])
            .group_by("entity_id", "evidence_status")
            .agg(pl.col("n_events").sum())
            .sort("entity_id", "evidence_status")
        )
        lines.append(_md_table(agg, ["entity_id", "evidence_status", "n_events"]))
    for sid, (slabel, st) in sorted(result.scenarios.items()):
        lines += [
            f"## CENÁRIO NÃO OFICIAL `{sid}` — {slabel}",
            "",
            "> Exibido ao lado do resultado oficial, **nunca no lugar dele**. Saídas completas em "
            f"`scenarios/{sid}/`.",
            "",
        ]
        si = st["indicator_scores"]
        if "indicator_status" in si.columns and si.height:
            agg = (
                si.filter((pl.col("membership") == "reference") & (pl.col("indicator_status") == "scored"))
                .select("group_id", "fiscal_year", "indicator_id", "n_peers")
                .unique()
                .sort("group_id", "fiscal_year", "indicator_id")
            )
            lines += ["Indicadores que atingem o mínimo de pares no cenário:", ""]
            lines.append(_md_table(agg, ["group_id", "fiscal_year", "indicator_id", "n_peers"]))
        sp = st.get("pillar_scores")
        if sp is None:
            lines += [
                "**Sem pilares e sem rankings no cenário** (V-5): só notas por indicador, rotuladas "
                "`exploratory_inconclusive`.",
                "",
            ]
        elif "state" in sp.columns:
            lines += ["Pilares com nota no cenário:", ""]
            lines.append(
                _md_table(
                    sp.filter(pl.col("state") == "scored").sort("group_id", "fiscal_year", "entity_id"),
                    ["group_id", "fiscal_year", "entity_id", "pillar", "score", "weighted_coverage"],
                )
            )
        sr = st.get("rankings")
        if sr is not None and "ranking" in sr.columns:
            lines += ["Ranking ESG Performance no cenário:", ""]
            lines.append(
                _md_table(
                    sr.filter(pl.col("ranking") == "esg_performance").sort("group_id", "fiscal_year", "position"),
                    ["group_id", "fiscal_year", "position", "entity_id", "score"],
                )
            )
    lines += [
        "## FMS e IMS",
        "",
        "Não avaliados no piloto.",
        "",
        "## Exclusões e ausências",
        "",
        f"- Exclusões por comparabilidade/elegibilidade: {t['exclusions'].height} linha(s) " "(`exclusions.csv`).",
        f"- Dados ausentes do conjunto de referência: {t['reference_missing'].height} linha(s) "
        "(`reference_missing.csv`).",
        "",
    ]
    if result.warnings:
        lines += ["## Avisos da execução", ""] + [f"- {w}" for w in sorted(set(result.warnings))[:100]] + [""]
    return "\n".join(lines)


def write(
    result: ScoringResult, gold_root: Path, export_dir: Path, subdir: str | None = None, gold_subdir: str | None = None
) -> dict:
    """`gold_subdir` (padrão: `subdir`) separa o Gold de uma simulação do Gold oficial."""
    version = result.bundle.config_id.version
    gsub = gold_subdir if gold_subdir is not None else subdir
    gold_dir = Path(gold_root) / "scoring" / (Path(gsub) / version if gsub else version)
    export_dir = Path(export_dir) / subdir if subdir else Path(export_dir)
    written = {}
    for name, df in sorted(result.tables.items()):
        p = gold_dir / f"{name}.parquet"
        write_atomic_parquet(df, p)
        written[name] = p.as_posix()
        c = Path(export_dir) / f"{name}.csv"
        write_atomic_csv(df, c)
    for sid, (_, st) in sorted(result.scenarios.items()):
        for name, df in sorted(st.items()):
            write_atomic_parquet(df, gold_dir / "scenarios" / sid / f"{name}.parquet")
            write_atomic_csv(df, Path(export_dir) / "scenarios" / sid / f"{name}.csv")
    md = Path(export_dir) / "RANKING_PRELIMINAR.md"
    md.parent.mkdir(parents=True, exist_ok=True)
    tmp = md.with_name(f".{md.name}.tmp")
    tmp.write_text(markdown(result), encoding="utf-8")
    tmp.replace(md)
    manifest = {
        "generated_at": utcnow().isoformat(),
        "engine_version": ENGINE_VERSION,
        **result.bundle.provenance(),
        "derivations_in_gold": len(result.derivations_created),
        "silver_writes": 0,
        "tables": {k: v.height for k, v in result.tables.items()},
        "scenarios": {
            sid: {"label": lab, "tables": {k: v.height for k, v in st.items()}}
            for sid, (lab, st) in sorted(result.scenarios.items())
        },
        "warnings": sorted(set(result.warnings)),
    }
    if result.bundle.v03 is not None:
        # motor 0.8: arquivos do método v0.3 (versão e SHA-256) e rótulo
        manifest["method_v03"] = {
            "label": "PRELIMINAR — método v0.3",
            "files": {
                k: {"path": f.path, "version": f.version, "sha256": f.sha256}
                for k, f in result.bundle.v03.file_ids().items()
            },
            "rubric_passes_registered": len(result.bundle.v03.passes),
        }
        # C-1: exclusões de critério declaradas, aplicadas e órfãs (órfã = aviso, não erro)
        ex = getattr(result, "v03_exclusions", None)
        manifest["method_v03"]["criterion_exclusions"] = (
            {"declared_entries": 0, "note": "arquivo de rubricas sem o bloco criterion_exclusions"}
            if ex is None
            else {
                "declared_entries": ex["entries"],
                "cell_keys": ex["cell_keys"],
                "applied_keys": ex["applied_keys"],
                "applied_observations": ex["applied_observations"],
                "orphans": ex["orphans"],
                "matched_only_rejected_or_conflict": ex["matched_only_rejected_or_conflict"],
            }
        )
        # 0.13.0 (V14-08): valores alternativos de cenário, valor oficial e se a troca foi aplicada
        sink = getattr(result, "v03_sink", None) or {}
        if "ctx" in sink:
            manifest["method_v03"]["scenario_value_overrides"] = list(sink["ctx"].scenario_overrides)
    if result.bundle.config.publication_v04 is not None:
        manifest["v04"] = {
            "company_estimate_observations": len(result.company_estimates),
            "board_size_divergences": {g: len(d) for g, d in result.board_divergences.items()},
        }
    for target in (gold_dir / "manifest.json", Path(export_dir) / "manifest.json"):
        target.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    return {"gold_dir": gold_dir.as_posix(), "export_dir": Path(export_dir).as_posix(), "markdown": md.as_posix()}


def _sensitivity_lines(scored: pl.DataFrame, cfg) -> list[str]:
    """Ressalva de sensibilidade do pilar com nota (diagnóstico; não altera a nota)."""
    if not scored.height or "pivotal_units" not in scored.columns:
        return []
    piv = sorted({u for v in scored["pivotal_units"].drop_nulls() for u in v.split(",") if u})
    low = sorted({u for v in scored["low_discrimination_units"].drop_nulls() for u in v.split(",") if u})
    out = []
    # motor 0.8: com o método v0.3, "unidade-pivô" é a que, sozinha, deixaria o pilar SEM NOTA (mín. indicativo)
    thr = cfg.method_v03.pillar_levels.indicative_min_coverage if cfg.v03_on else cfg.pillars.min_weighted_coverage
    if piv:
        out.append(
            f"    - **RESSALVA — nota no limite de cobertura** (mín. {thr:.0%}): "
            f"sem qualquer uma das unidades {', '.join(piv)} o pilar ficaria insuficiente."
        )
    if low:
        both = [u for u in low if u in piv]
        out.append(
            f"    - **RESSALVA — baixa discriminação**: em {', '.join(low)} a nota só assume até 2 valores "
            "entre os pares (quase todos empatam)."
            + (f" O pilar só fecha com {', '.join(both)}, que quase não diferencia as empresas." if both else "")
        )
    return out


CAVEAT_PREFIXES = ("LIMITE INFERIOR", "LIMITE SUPERIOR", "ESTIMATIVA", "PROVISÓRIO", "PERÍMETRO APROXIMADO")


def _marks(flags) -> str:
    """X-04 (auditoria da v0.7): marca visível ao lado do valor apoiado em limite, estimativa ou decisão
    provisória. Lê os prefixos padronizados das flags da linha harmonizada."""
    if not flags:
        return ""
    parts = flags if isinstance(flags, (list, tuple)) else str(flags).split(" | ")
    found = [p for p in CAVEAT_PREFIXES if any(str(f).strip().startswith(p) for f in parts)]
    return f" [{'; '.join(found)}]" if found else ""
