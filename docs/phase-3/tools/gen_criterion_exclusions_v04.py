"""Gera o bloco `criterion_exclusions` da rubrics_v0.4.yaml (esg-specialist, 2026-11-18).

Uso (somente leitura de Silver; nao escreve em nenhum diretorio do projeto):
    uv run python docs/phase-3/tools/gen_criterion_exclusions_v04.py --from-silver [--data-dir data] > saida.yaml
    uv run python docs/phase-3/tools/gen_criterion_exclusions_v04.py <dump.csv> > saida.yaml
O texto impresso e colado entre os marcadores "INICIO/FIM DO BLOCO GERADO" de config/scoring/rubrics_v0.4.yaml.
Entrada CSV: observacoes de criterio com colunas
indicator_id, entity_id, fiscal_year, basis, value_bool, value_num, verification_status, in_conflict, is_current.
Regra PISO-GLOBAL (P1): para cada slug-base listado em GLOBAL_FLOOR_BASES, TODA observacao vigente,
nao rejeitada, sem conflito e com criterio presente (value_bool true ou value_num), de QUALQUER das seis
empresas e exercicios 2024/2025, recebe uma entrada (casamento exato de indicador, entidade, exercicio e slug
completo, que e o que o motor 0.8.0 le). Depois acrescenta as exclusoes de decisao (MANUAL), nao geradas.
Saida: YAML no stdout. Reexecutar sempre que entrar novo lote de coleta.
"""

import csv
import sys
from collections import defaultdict

PREFIX = "rubric_criterion:"
ENTITIES = ["smartfit", "basic-fit", "planet-fitness", "the-gym-group", "sats", "viva-leisure"]
GLOBAL_FLOOR_BASES = {
    ("S23", "whistleblowing_open_external"): (
        "PISO-GLOBAL P1: S23 BR (corrected)",
        "abertura do canal a publicos externos (clientes, fornecedores, terceiros) e obrigacao de listagem no BR "
        "(Regulamento do Novo Mercado art. 31: canal para denuncias internas e externas); piso em uma das seis = "
        "nao e criterio para nenhuma",
    ),
    ("G13", "ethics_training_described"): (
        "PISO-GLOBAL P1: G13 BR (corrected)",
        "treinamento descrito, obrigatorio ou previsto repete a obrigacao de listagem do BR (Novo Mercado art. 31: "
        "o codigo deve prever treinamentos periodicos); nivel 1 exige execucao quantificada no exercicio",
    ),
    ("G13", "ethics_training_periodicity_declared"): (
        "PISO-GLOBAL P1: G13 BR (corrected)",
        "periodicidade declarada do treinamento = 'treinamentos periodicos' que o codigo deve prever (Novo Mercado "
        "art. 31); nao e criterio para nenhuma",
    ),
}

# Exclusoes de decisao (nao geradas pela regra global). Chave: (indicador, entidade, slug) -> anos e campos.
MANUAL = [
    dict(
        indicator_id="S23",
        entity_id="planet-fitness",
        fiscal_years=[2024, 2025],
        slug="whistleblowing_open_external#customers",
        kind="legal_floor",
        decision="PISO-GLOBAL P1: S23 BR (corrected) + AD-3",
        reason="Listen360 e plataforma de feedback de clientes, nao canal de denuncia (AD-3); mesmo que fosse, a abertura a externos e piso global (P1)",
        effect="PF S23 nivel 2 -> 1 (2024 e 2025), igual a v0.3",
    ),
    dict(
        indicator_id="G13",
        entity_id="basic-fit",
        fiscal_years=[2024, 2025],
        slug="declares_no_ethics_training#insider_instruments",
        kind="partial_declaration",
        decision="leitura 4 corrigida",
        reason="declaracao restrita a 'these instruments' (politica de insiders); o mesmo trecho diz que os principios de conduta estao no onboarding e em outros treinamentos",
        effect="sem conflito e sem nivel 0 por declaracao parcial",
    ),
    dict(
        indicator_id="G27",
        entity_id="basic-fit",
        fiscal_years=[2025],
        slug="declares_no_esg_in_variable_pay#climate",
        kind="partial_declaration",
        decision="leitura 4 corrigida",
        reason="declaracao restrita a clima/GEE; o mesmo texto cita a meta de relato de sustentabilidade do CFO",
        effect="BF G27 2025 em conflito -> nivel 1",
    ),
    dict(
        indicator_id="G27",
        entity_id="the-gym-group",
        fiscal_years=[2025],
        slug="esg_metric_lti_weight_target#customers_social_impact",
        kind="context",
        decision="AD-5",
        reason="Social Value medido sobre um unico exercicio (FY2025) no PSP 2023; nao e metrica plurianual (a AD-11 nao o alcanca: Social Value nao e satisfacao nem frequencia de clientes)",
        effect="TGG G27 2025 nivel 3 -> 2",
    ),
    dict(
        indicator_id="G27",
        entity_id="the-gym-group",
        fiscal_years=[2024, 2025],
        slug="esg_metric_sti_weight_target#customers_social_impact",
        kind="context",
        decision="AD-11 (Y-4)",
        reason="'% de membros com 4+ visitas por mes' e metrica de clientes (frequencia de visitas); metrica de clientes nao conta como metrica ESG de remuneracao para nenhuma empresa",
        effect="nenhum no nivel (o engajamento de empregados #workforce sustenta o nivel 2); sai do suporte do nivel",
    ),
    dict(
        indicator_id="G27",
        entity_id="viva-leisure",
        fiscal_years=[2025],
        slug="esg_element_unmeasurable",
        kind="context",
        decision="AD-1",
        reason="unica fonte e a Diversity Policy; o Remuneration Report FY2025 nao confirma conteudo nem peso",
        effect="Viva G27 2025 nivel 1 -> sem nivel (not_verifiable)",
    ),
    dict(
        indicator_id="G39",
        entity_id="smartfit",
        fiscal_years=[2024, 2025],
        slug="board_esg_oversight_assigned#audit_committee",
        kind="context",
        decision="AD-2 (mantida para este trecho)",
        reason="FRE: 'riscos que possam afetar a sua sustentabilidade' = continuidade do negocio; ESG nao nomeado. O nivel 1 da Smart Fit vem do RS (observacao #board, lote .c12), nao deste trecho",
        effect="nenhum no nivel desde o lote .c12 (SF G39 = 1 pelo #board)",
    ),
    dict(
        indicator_id="G39",
        entity_id="planet-fitness",
        fiscal_years=[2025],
        slug="esg_reporting_frequency_defined#climate",
        kind="context",
        decision="AD-9",
        reason="Climate Resilience Summary 2025 declara dados do FY2024",
        effect="nenhum",
    ),
    dict(
        indicator_id="E19",
        entity_id="sats",
        fiscal_years=[2024],
        slug="ghg_target_base_year",
        kind="context",
        decision="AD-1 e AD-8 (decisao de fronteira, Y-13)",
        reason="ano-base 2022 e o das contas de GEE (p.51); a frase da meta (p.36) nao declara ano-base; no AR2025 a meta passa a citar 2022. Cenario com a celula aceita no motor",
        effect="SATS E19 2024 nivel 1 -> sem nivel (not_verifiable)",
    ),
    dict(
        indicator_id="S38",
        entity_id="the-gym-group",
        fiscal_years=[2024, 2025],
        slug="supplier_social_findings_remediation_disclosed#findings",
        kind="context",
        decision="AD-6",
        reason="zero declarado sem base avaliada",
        effect="nenhum (sem cobertura quantificada)",
    ),
    dict(
        indicator_id="S38",
        entity_id="sats",
        fiscal_years=[2025],
        slug="supplier_social_findings_remediation_disclosed#findings",
        kind="context",
        decision="AD-6 (reclassificada: na v0.3 era legal_floor)",
        reason="'nao identificamos impactos adversos' sem base avaliada nao e achado medido (AD-6); o relato da Apenhetsloven e obrigacao de DIVULGACAO (P2), que nao retira fato",
        effect="nenhum (celula sem passada registrada)",
    ),
]


def present(r):
    vb = (r.get("value_bool") or "").strip().lower()
    vn = (r.get("value_num") or "").strip()
    return vb == "true" or (vn not in ("", "None") and float(vn) != 0.0)


def rows_from_silver(data_dir):
    """Le as observacoes de criterio vigentes direto de Silver (mesma leitura do motor), sem escrever nada."""
    from pathlib import Path

    import polars as pl

    from seib.pipeline.storage import SilverStore
    from seib.pipeline.values import all_versions
    from seib.registry.loader import load_registry

    root = Path(__file__).resolve().parents[3]
    allv = all_versions(SilverStore(Path(data_dir) / "silver"), load_registry(root / "registry"))
    cur = allv.filter(pl.col("basis").str.starts_with(PREFIX) & pl.col("fiscal_year").is_not_null())
    out = []
    for r in cur.iter_rows(named=True):
        out.append(
            {
                k: ("" if r.get(k) is None else str(r.get(k)))
                for k in (
                    "indicator_id",
                    "entity_id",
                    "fiscal_year",
                    "basis",
                    "value_bool",
                    "value_num",
                    "verification_status",
                    "in_conflict",
                    "is_current",
                )
            }
        )
    return out


def main(path):
    if path == "--from-silver":
        dd = sys.argv[sys.argv.index("--data-dir") + 1] if "--data-dir" in sys.argv else "data"
        rows = rows_from_silver(dd)
    else:
        rows = list(csv.DictReader(open(path, encoding="utf-8")))
    manual_keys = {(m["indicator_id"], m["entity_id"], m["slug"]) for m in MANUAL}
    gen = defaultdict(set)
    for r in rows:
        if (
            r["is_current"].lower() != "true"
            or r["verification_status"] == "rejected"
            or r["in_conflict"].lower() == "true"
        ):
            continue
        if r["entity_id"] not in ENTITIES or r["fiscal_year"] not in ("2024", "2025"):
            continue
        s = r["basis"][len(PREFIX) :]
        base = s.split("#", 1)[0]
        if (r["indicator_id"], base) in GLOBAL_FLOOR_BASES and present(r):
            if (r["indicator_id"], r["entity_id"], s) in manual_keys:
                continue
            gen[(r["indicator_id"], r["entity_id"], s)].add(int(r["fiscal_year"]))
    out = []
    order = {e: i for i, e in enumerate(ENTITIES)}
    for (ind, ent, s), ys in sorted(
        gen.items(), key=lambda kv: (kv[0][0], kv[0][2].split("#")[0], order[kv[0][1]], kv[0][2])
    ):
        dec, why = GLOBAL_FLOOR_BASES[(ind, s.split("#", 1)[0])]
        out.append(
            dict(
                indicator_id=ind,
                entity_id=ent,
                fiscal_years=sorted(ys),
                slug=s,
                kind="legal_floor",
                decision=dec,
                reason=why,
                effect="ver tabela de niveis (docs/phase-3/04_RESPOSTA_AUDITORIA_V08.md)",
                generated=True,
            )
        )
    for m in MANUAL:
        out.append(dict(m, generated=False))
    print(
        f"  # {sum(1 for o in out if o['generated'])} entradas geradas pela regra PISO-GLOBAL (P1) + {len(MANUAL)} de decisao = {len(out)}"
    )
    for o in out:
        tag = "# gerada (P1)" if o["generated"] else "# decisao"
        ys = ", ".join(map(str, o["fiscal_years"]))
        print(
            f"  - {{indicator_id: {o['indicator_id']}, entity_id: {o['entity_id']}, fiscal_years: [{ys}], slug: \"{o['slug']}\", "
            f"kind: {o['kind']}, decision: \"{o['decision']}\",   {tag}"
        )
        print(f"     reason: \"{o['reason']}\", effect: \"{o['effect']}\"}}")


if __name__ == "__main__":
    main(sys.argv[1])
