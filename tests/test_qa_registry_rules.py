"""Testes de QA: regras do registry/README.md e do CLAUDE.md sem cobertura anterior.

Autor: testing-qa. Os testes sobre o registry REAL verificam consistencia estrutural e
regras de preenchimento; NAO verificam a veracidade do conteudo catalogado. Os testes
`xfail(strict=True)` documentam defeitos reais encontrados (ver `reason`); quando o
defeito for corrigido o XPASS estrito falha e a marca deve ser removida.
"""

from __future__ import annotations

import re
from datetime import date
from urllib.parse import urlparse

import pytest
from pydantic import ValidationError

from seib.registry.loader import load_registry
from seib.registry.models import RegistryEntry
from tests.test_registry_content import REQUESTED_REPOSITORIES

ISO_DATE = re.compile(r"\b(20\d\d-\d\d-\d\d)\b")
FAILURE_NOTE = re.compile(r"\b(403|404)\b|not found|não foram? lid|não foi possível|não resolveu|bloqueou", re.I)


@pytest.fixture(scope="module")
def reg():
    return load_registry()


def _norm_url(url: str) -> str:
    parsed = urlparse(url.strip().lower())
    host = parsed.netloc.removeprefix("www.")
    path = parsed.path.rstrip("/").removesuffix(".git")
    return f"{host}{path}"


def _host(url: str) -> str:
    return urlparse(url).netloc.lower().removeprefix("www.")


def _same_site(a: str, b: str) -> bool:
    return a == b or a.endswith("." + b) or b.endswith("." + a)


# --- Regra 7 (README): repo_activity_note com datas verificadas -------------------------


def test_repo_activity_note_has_dates_and_label_matches_them(reg):
    """Nota sem data, data futura, ou rotulo 'active/maintained' incompativel com as datas."""
    problems = []
    for e in reg.repositories:
        dates = [date.fromisoformat(d) for d in ISO_DATE.findall(e.repo_activity_note or "")]
        if not dates:
            problems.append(f"{e.id}: repo_activity_note sem data ISO")
            continue
        if max(dates) > e.last_verified:
            problems.append(f"{e.id}: data da nota posterior a last_verified")
        # Exclui a propria data da verificacao (data de acesso, nao de atividade).
        events = [d for d in dates if d != e.last_verified]
        if not events:
            continue
        age = (e.last_verified - max(events)).days
        limit = {"active": 183, "maintained": 548}.get(e.repo_activity.value)
        if limit is not None and age > limit:
            problems.append(f"{e.id}: '{e.repo_activity.value}' mas atividade mais recente ha {age} dias")
    assert problems == []


def test_schema_rejects_repo_activity_note_without_a_date(repo):
    repo["repo_activity_note"] = "Repositorio parece bastante ativo."  # SINTETICO
    with pytest.raises(ValidationError):
        RegistryEntry.model_validate(repo)


# --- Regra 2 (README): unknown => partially_verified ------------------------------------


def test_schema_rejects_verified_with_unknown_free_text_fields(source):
    source["historical_coverage"] = "unknown"  # SINTETICO
    with pytest.raises(ValidationError):
        RegistryEntry.model_validate(source)


def test_entries_with_unknown_fields_are_not_marked_verified(reg):
    """Decisao do architect (2026-11-16): com campo unknown a entrada e
    'partially_verified' ou, se nenhuma evidencia comprova nada, 'unverified'."""
    wrong = []
    for e in reg.entries:
        has_unknown = any(
            getattr(e, f).value == "unknown"
            for f in (
                "access_type",
                "authentication",
                "cost",
                "data_openness",
                "storage_permission",
                "redistribution_permission",
                "repo_activity",
            )
        )
        if has_unknown and e.verification_status.value == "verified":
            wrong.append(e.id)
    assert wrong == []


# --- Regra 1 (README): evidencia que comprova, nao que documenta falha de acesso --------


def test_verified_entries_have_evidence_of_a_successful_read(reg):
    bad = [
        e.id
        for e in reg.entries
        if e.verification_status.value == "verified" and all(FAILURE_NOTE.search(ev.note) for ev in e.evidence)
    ]
    assert bad == []


def test_partially_verified_entries_have_at_least_one_evidence_that_proves_something(reg):
    bad = [
        e.id
        for e in reg.entries
        if e.verification_status.value == "partially_verified"
        and all(FAILURE_NOTE.search(ev.note) for ev in e.evidence)
    ]
    assert bad == []


# --- Regra 5 (README): coerencia custo x acesso x autenticacao --------------------------


def test_cost_access_authentication_are_coherent(reg):
    bad = []
    for e in reg.entries:
        cost, access, auth = e.cost.value, e.access_type.value, e.authentication.value
        if cost in ("paid", "restricted") and auth == "none":
            bad.append(f"{e.id}: custo {cost} sem autenticacao")
        if access in ("commercial_api", "licensed_terminal") and cost == "free":
            bad.append(f"{e.id}: {access} com custo free")
        if access == "public_download" and auth not in ("none", "unknown"):
            bad.append(f"{e.id}: public_download com autenticacao {auth}")
        if auth == "license_entitlement" and cost == "free":
            bad.append(f"{e.id}: license_entitlement com custo free")
        if e.entry_type.value == "commercial_provider" and cost == "free":
            bad.append(f"{e.id}: commercial_provider com custo free")
    assert bad == []


# --- Mesma fonte catalogada duas vezes --------------------------------------------------


def test_no_entry_is_cataloged_twice_under_different_ids(reg):
    seen: dict[str, str] = {}
    dups = []
    for e in reg.entries:
        for kind, value in (("url", e.url), ("repository", e.repository)):
            if not value:
                continue
            key = _norm_url(value)
            if key in seen and seen[key] != e.id:
                dups.append(f"{e.id} e {seen[key]} compartilham {kind} {key}")
            seen.setdefault(key, e.id)
    names: dict[str, str] = {}
    for e in reg.entries:
        key = re.sub(r"[^a-z0-9]", "", e.name.lower())
        if key in names:
            dups.append(f"{e.id} e {names[key]} tem o mesmo nome")
        names[key] = e.id
    assert dups == []


# --- Coverage Matrix: evidencia de 'confirmed' pertence a fonte do vinculo --------------


def test_confirmed_coverage_evidence_comes_from_the_linked_source(reg):
    """Ao menos uma evidencia do vinculo deve estar no dominio da fonte (url/evidencias)."""
    bad = []
    for link in reg.coverage:
        if link.coverage.value != "confirmed":
            continue
        source = reg.get(link.source_id)
        hosts = {_host(source.url)} | {_host(ev.url) for ev in source.evidence}
        if not any(_same_site(_host(ev.url), h) for ev in link.evidence for h in hosts):
            bad.append(f"{link.indicator_ref} x {link.source_id}")
        if any(ev.accessed > link.last_verified for ev in link.evidence):
            bad.append(f"{link.indicator_ref} x {link.source_id}: evidencia mais nova que last_verified")
    assert bad == []


# --- Cobertura do pedido original: casamento exato, nao por substring -------------------


def test_requested_repositories_match_exactly_not_by_substring(reg):
    """O teste existente casa por substring ('wilsonfreitas/brasa' casa em '-templates')."""
    texts = [
        " ".join(
            [e.repository or "", e.notes or "", e.repo_activity_note or ""]
            + [ev.url + " " + ev.note for ev in e.evidence]
        ).lower()
        for e in reg.repositories
    ]
    missing = [
        slug
        for slug in REQUESTED_REPOSITORIES
        if not any(re.search(rf"(?<![\w.\-]){re.escape(slug.lower())}(?![\w.\-])", t) for t in texts)
    ]
    assert missing == []


# --- related_indicators x Coverage Matrix (reciproco do teste existente) ----------------


@pytest.mark.xfail(
    strict=True,
    reason="COMPLETUDE (research, registry/coverage/*.yaml; decisao de regra com architect): "
    "~140 pares (fonte, tema) declarados em related_indicators nao tem vinculo na Coverage "
    "Matrix (p. ex. todos os fw-* e fw-gri-standards). O README nao exige o reciproco "
    "explicitamente. Decisao do architect (2026-11-16): manter como pendencia aberta ate a "
    "Fase 2, quando a matriz sera refeita no nivel de indicador.",
)
def test_every_declared_related_indicator_has_a_coverage_link(reg):
    linked = {(link.indicator_ref, link.source_id) for link in reg.coverage}
    missing = [f"{e.id}:{ref}" for e in reg.sources for ref in e.related_indicators if (ref, e.id) not in linked]
    assert missing == []
