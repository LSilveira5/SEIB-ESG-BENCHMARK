"""Testes estruturais do sistema multiagente e da higiene do repositório.

Verificam que os arquivos existem, são coerentes entre si e seguem o roteamento.
NÃO provam que a delegação funciona — isso é verificado na prática e registrado em
docs/agents/ACCEPTANCE_TEST_REPORT.md.
"""

from __future__ import annotations

import re
import subprocess

import pytest

from seib import agents_config
from tests.conftest import ROOT

AGENTS = [
    "architect",
    "data-engineer",
    "research",
    "esg-specialist",
    "financial-analyst",
    "document-intelligence",
    "geospatial-climate",
    "testing-qa",
    "independent-auditor",
]
EXPECTED_DEFAULTS = {
    "architect": "opus",
    "data-engineer": "opus",
    "research": "sonnet",
    "esg-specialist": "opus",
    "financial-analyst": "opus",
    "document-intelligence": "sonnet",
    "geospatial-climate": "sonnet",
    "testing-qa": "sonnet",
    "independent-auditor": "opus",
}
# Aliases documentados em https://code.claude.com/docs/en/sub-agents (verificado 2026-11-16).
DOCUMENTED_ALIASES = {"haiku", "sonnet", "opus", "fable"}
HANDOFF_SECTIONS = [
    "## Task",
    "## Context",
    "## Findings",
    "## Changes",
    "## Files Modified",
    "## Tests",
    "## Risks",
    "## Open Questions",
    "## Recommended Next Agent",
]
AGENT_DOCS = [
    "AGENT_PROTOCOL.md",
    "MODEL_ROUTING.md",
    "DELEGATION_MATRIX.md",
    "ESCALATION_POLICY.md",
    "MODEL_PERFORMANCE_LOG.md",
    "HANDOFF_TEMPLATE.md",
]
AGENTS_DIR = ROOT / ".claude" / "agents"


def _body(name: str) -> str:
    return (AGENTS_DIR / f"{name}.md").read_text(encoding="utf-8")


def test_exactly_nine_agents_exist():
    assert sorted(p.stem for p in AGENTS_DIR.glob("*.md")) == sorted(AGENTS)


@pytest.mark.parametrize("name", AGENTS)
def test_agent_frontmatter(name):
    meta = agents_config.read_frontmatter(AGENTS_DIR / f"{name}.md")
    assert meta["name"] == name
    assert len(meta["description"]) > 60
    assert meta["model"] in DOCUMENTED_ALIASES
    assert meta["model"] == EXPECTED_DEFAULTS[name]


@pytest.mark.parametrize("name", AGENTS)
def test_agent_has_specific_instructions(name):
    body = _body(name)
    assert "## Responsabilidades" in body
    assert "## Regras especiais" in body
    assert "HANDOFF_TEMPLATE.md" in body
    assert "AGENT_PROTOCOL.md" in body
    assert len(body) > 1500


def test_agent_instructions_are_not_copies_of_each_other():
    sections = {name: _body(name).split("## Regras especiais")[1].split("##")[0].strip() for name in AGENTS}
    assert len(set(sections.values())) == len(AGENTS)


def test_routing_file_matches_frontmatter_and_spec():
    routing = agents_config.load_routing()
    assert agents_config.check(routing) == []
    assert set(routing["accepted_aliases"]) == DOCUMENTED_ALIASES
    assert {n: c["default"] for n, c in routing["agents"].items()} == EXPECTED_DEFAULTS
    assert routing["difficulty_classes"] == {"T1": "haiku", "T2": "sonnet", "T3": "opus", "T4": "fable"}
    assert routing["agents"]["document-intelligence"]["triage"] == "haiku"


def test_escalation_is_always_to_a_stronger_model():
    rank = {"haiku": 0, "sonnet": 1, "opus": 2, "fable": 3}
    for name, cfg in agents_config.load_routing()["agents"].items():
        assert rank[cfg["escalation"]] > rank[cfg["default"]], name


def test_sync_rewrites_only_the_model_line(tmp_path):
    agents_dir = tmp_path / "agents"
    agents_dir.mkdir()
    original = "---\nname: research\ndescription: d\nmodel: haiku\ncolor: green\n---\n\nmodel: corpo intacto\n"
    (agents_dir / "research.md").write_text(original, encoding="utf-8")
    routing = {
        "accepted_aliases": ["sonnet", "opus"],
        "agents": {"research": {"default": "sonnet", "escalation": "opus"}},
    }
    assert agents_config.check(routing, agents_dir) != []
    assert agents_config.sync(routing, agents_dir) == ["research"]
    assert (agents_dir / "research.md").read_text(encoding="utf-8") == original.replace("model: haiku", "model: sonnet")
    assert agents_config.check(routing, agents_dir) == []
    assert agents_config.sync(routing, agents_dir) == []


def test_check_rejects_unknown_alias(tmp_path):
    agents_dir = tmp_path / "agents"
    agents_dir.mkdir()
    (agents_dir / "x.md").write_text("---\nname: x\ndescription: d\nmodel: gpt\n---\n", encoding="utf-8")
    routing = {"accepted_aliases": ["sonnet"], "agents": {"x": {"default": "gpt", "escalation": "sonnet"}}}
    assert any("não é um alias aceito" in p for p in agents_config.check(routing, agents_dir))


def test_auditor_is_read_only_and_independent():
    meta = agents_config.read_frontmatter(AGENTS_DIR / "independent-auditor.md")
    denied = {t.strip() for t in meta["disallowedTools"].split(",")}
    assert {"Write", "Edit"} <= denied
    body = _body("independent-auditor")
    assert "não audita trabalho próprio" in body
    assert "Crítico" in body and "Importante" in body and "Menor" in body


def test_only_the_auditor_has_tool_restrictions():
    for name in set(AGENTS) - {"independent-auditor"}:
        meta = agents_config.read_frontmatter(AGENTS_DIR / f"{name}.md")
        assert "disallowedTools" not in meta and "tools" not in meta, name


def test_handoff_template_has_the_nine_sections_in_order():
    text = (ROOT / "docs" / "agents" / "HANDOFF_TEMPLATE.md").read_text(encoding="utf-8")
    positions = [text.index(section + "\n") for section in HANDOFF_SECTIONS]
    assert positions == sorted(positions)
    assert "Changes: (nenhuma)" in text and "Files Modified: (nenhuma)" in text


def test_protocol_defines_the_flow_and_conflict_rules():
    protocol = (ROOT / "docs" / "agents" / "AGENT_PROTOCOL.md").read_text(encoding="utf-8")
    assert "INSPECT → PLAN → IMPLEMENT → TEST → REVIEW → REPORT" in protocol
    for step in ("## INSPECT", "## PLAN", "## IMPLEMENT", "## TEST", "## REVIEW", "## REPORT"):
        assert step in protocol
    matrix = (ROOT / "docs" / "agents" / "DELEGATION_MATRIX.md").read_text(encoding="utf-8")
    assert "não modificam simultaneamente" in matrix
    escalation = (ROOT / "docs" / "agents" / "ESCALATION_POLICY.md").read_text(encoding="utf-8")
    for field in (
        "Agente original",
        "Modelo utilizado",
        "Motivo do escalonamento",
        "Modelo superior acionado",
        "Resultado final",
    ):
        assert field in escalation


@pytest.mark.parametrize("doc", AGENT_DOCS)
def test_claude_md_references_existing_agent_docs(doc):
    assert (ROOT / "docs" / "agents" / doc).is_file()
    assert f"docs/agents/{doc}" in (ROOT / "CLAUDE.md").read_text(encoding="utf-8")


def test_claude_md_does_not_duplicate_agent_instructions():
    claude_md = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    assert len(claude_md.splitlines()) < 120
    for name in AGENTS:
        rules = _body(name).split("## Regras especiais")[1].split("##")[0]
        long_lines = [ln.strip() for ln in rules.splitlines() if len(ln.strip()) > 70]
        assert not any(ln in claude_md for ln in long_lines), name


def test_markdown_links_in_core_docs_resolve():
    link = re.compile(r"\]\((?!https?://|#)([^)#]+)(?:#[^)]*)?\)")
    files = [ROOT / "CLAUDE.md", ROOT / "README.md", *(ROOT / "docs").rglob("*.md"), ROOT / "registry" / "README.md"]
    broken = [
        f"{path.relative_to(ROOT)} -> {target}"
        for path in files
        for target in link.findall(path.read_text(encoding="utf-8"))
        if not (path.parent / target).exists()
    ]
    assert broken == []


def test_scoring_code_is_confined_to_its_package():
    # Substitui `test_no_scoring_engine_exists` (escopo alterado pelo usuário em
    # 2026-11-16, ADR-0009): o motor de scoring preliminar passou a ser permitido, mas
    # só dentro de `src/seib/scoring/`, separado de ingestão, normalização e validação.
    offenders = [
        p.relative_to(ROOT).as_posix()
        for p in (ROOT / "src").rglob("*.py")
        if ("scor" in p.name.lower() or "rating_engine" in p.name.lower())
        and "scoring" not in p.relative_to(ROOT / "src").parts
    ]
    assert offenders == []


def test_no_data_or_secret_files_are_tracked():
    tracked = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.splitlines()
    assert tracked, "repositório git sem arquivos rastreados"
    forbidden_ext = (".parquet", ".duckdb", ".xlsx", ".xls", ".pdf", ".pem", ".key", ".db", ".sqlite")
    offenders = [
        f
        for f in tracked
        if (f.startswith("data/") and not f.endswith("README.md"))
        or f.lower().endswith(forbidden_ext)
        or (f.split("/")[-1].startswith(".env") and f.split("/")[-1] != ".env.example")
    ]
    assert offenders == []


@pytest.mark.parametrize(
    "path",
    ["data/raw/x.pdf", "data/restricted/factset/export.xlsx", ".env", "data/seib.duckdb", "exports/r.csv"],
)
def test_gitignore_covers_sensitive_paths(path):
    result = subprocess.run(["git", "check-ignore", "-q", path], cwd=ROOT)
    assert result.returncode == 0, f"{path} não está ignorado"
