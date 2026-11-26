"""Taxonomia de ausência (R-10; `pilot_v0.3.yaml`, `absence_categories`).

Toda célula indicador × entidade × exercício SEM valor utilizável recebe exatamente uma
categoria; nenhuma categoria gera nota e ausência nunca vira zero. Precedência:

1. categoria declarada na tabela harmonizada (`absence_category`), quando houver linha;
2. linha `exclude` sem categoria (tabela v0.2) ou exclusão do motor: derivada do motivo
   (natureza `estimated` -> estimated; conflito -> in_conflict; verificação rejeitada ou
   exigida -> not_verifiable; demais regras de comparabilidade -> not_comparable);
3. sem linha utilizável: valor vigente em conflito em Silver -> in_conflict; senão a nota
   de cobertura: `not_available` -> not_disclosed; `indirect`/`potential` ->
   not_collected; nada -> not_collected; `confirmed` sem linha harmonizada (valor em Silver
   cuja comparabilidade não foi estabelecida) -> not_comparable.

`not_applicable` só vem da tabela harmonizada (decisão metodológica, nunca da empresa).
"""

from __future__ import annotations

NOT_DISCLOSED = "not_disclosed"
NOT_APPLICABLE = "not_applicable"
NOT_COLLECTED = "not_collected"
NOT_COMPARABLE = "not_comparable"
NOT_VERIFIABLE = "not_verifiable"
ESTIMATED = "estimated"
IN_CONFLICT = "in_conflict"

# `confirmed` sem linha harmonizada utilizável: há valor em Silver, mas a comparabilidade não foi
# estabelecida pela tabela harmonizada -> not_comparable (com a marca "não harmonizado" na saída)
COVERAGE_TO_ABSENCE = {
    "not_available": NOT_DISCLOSED,
    "indirect": NOT_COLLECTED,
    "potential": NOT_COLLECTED,
    "under_investigation": NOT_COLLECTED,
    "confirmed": NOT_COMPARABLE,
}


def from_exclusion_reason(reason: str | None) -> str:
    """Categoria de uma exclusão sem categoria declarada (tabela v0.2 ou guarda do motor)."""
    r = (reason or "").lower()
    if "estimated" in r or "estimad" in r:
        return ESTIMATED
    if "conflito" in r or "conflict" in r:
        return IN_CONFLICT
    if "rejeitad" in r or "verificacao_exigida" in r or "rejected" in r or "nao_verific" in r:
        return NOT_VERIFIABLE
    return NOT_COMPARABLE


def categorize(
    *,
    harmonized_status: str | None,
    declared: str | None,
    exclusion_reason: str | None,
    coverage_status: str | None,
    silver_conflict: bool,
) -> str:
    """Categoria de uma célula sem valor utilizável (ver precedência no módulo)."""
    if declared:
        return declared
    if harmonized_status == "exclude":
        return from_exclusion_reason(exclusion_reason)
    if silver_conflict:
        return IN_CONFLICT
    if harmonized_status == "missing" and exclusion_reason and "conflito" in exclusion_reason.lower():
        return IN_CONFLICT
    return COVERAGE_TO_ABSENCE.get(coverage_status or "", NOT_COLLECTED)
