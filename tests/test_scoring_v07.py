"""Correções da auditoria independente da v0.7 (docs/audits/2026-11-17-auditoria-v0.7-ciclo-2.1.md)."""

from __future__ import annotations

import inspect
import itertools


def test_caveat_marks_are_visible_in_the_ranking_text() -> None:
    """X-04: limite, estimativa e decisão provisória aparecem ao lado do valor no RANKING."""
    from seib.scoring.report import _marks

    assert _marks("regra | LIMITE INFERIOR: só eletricidade | outra") == " [LIMITE INFERIOR]"
    assert _marks(["PROVISÓRIO — decisão do usuário", "ESTIMATIVA — posição robusta"]) == " [ESTIMATIVA; PROVISÓRIO]"
    assert _marks("contagem de rótulos publicados") == ""
    assert _marks(None) == ""


def test_policy_rule_observation_does_not_confirm_an_outcome_indicator() -> None:
    """X-09: observação de regra de política (`policy_rule…`) conta como cobertura indireta, não confirmada."""
    from seib.pipeline import coverage

    src = inspect.getsource(coverage.build_matrix)
    assert 'startswith("policy_rule")' in src
    assert '"policy_rule"' in src
    confirmed_line = next(line for line in src.splitlines() if line.strip().startswith("confirmed = "))
    # a expressão pode ocupar várias linhas depois da formatação: olha até o fim da lista
    rest = src.split(confirmed_line, 1)[1]
    following = "\n".join(itertools.takewhile(lambda ln: ln.strip() != "]", rest.split("\n")[1:]))
    assert "policy_rule" in confirmed_line + following


def test_estimated_input_requires_the_estimate_mark() -> None:
    """X-05: estimativa da plataforma só entra com a marca; a da própria empresa (V-14) nunca entra."""
    from seib.scoring import inputs

    assert inputs.ESTIMATE_FLAG_PREFIX == "ESTIMATIVA"
    src = inspect.getsource(inputs)
    assert "estimativa_sem_marca" in src
    after_v14 = src.split("V-14 fica sempre fora", 1)[1][:200]
    assert "return res.exclude" in after_v14
