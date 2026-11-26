"""Mantém o campo `model:` dos subagentes alinhado a config/model_routing.yaml.

Uso: `seib-agents check` (falha se houver divergência) | `seib-agents sync`.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
ROUTING_FILE = ROOT / "config" / "model_routing.yaml"
AGENTS_DIR = ROOT / ".claude" / "agents"
_FRONTMATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
_MODEL_LINE = re.compile(r"^model:.*$", re.MULTILINE)


def load_routing(path: Path = ROUTING_FILE) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def read_frontmatter(path: Path) -> dict:
    match = _FRONTMATTER.match(path.read_text(encoding="utf-8"))
    if not match:
        raise ValueError(f"{path.name}: frontmatter YAML ausente")
    return yaml.safe_load(match.group(1))


def check(routing: dict | None = None, agents_dir: Path = AGENTS_DIR) -> list[str]:
    """Retorna a lista de problemas (vazia se tudo estiver consistente)."""
    routing = routing or load_routing()
    accepted = set(routing["accepted_aliases"])
    problems: list[str] = []
    for name, cfg in routing["agents"].items():
        for role, model in cfg.items():
            if model not in accepted:
                problems.append(f"{name}: modelo '{model}' ({role}) não é um alias aceito")
        path = agents_dir / f"{name}.md"
        if not path.is_file():
            problems.append(f"{name}: arquivo {path.name} não existe")
            continue
        meta = read_frontmatter(path)
        if meta.get("name") != name:
            problems.append(f"{name}: frontmatter name='{meta.get('name')}'")
        if meta.get("model") != cfg["default"]:
            problems.append(f"{name}: frontmatter model='{meta.get('model')}' ≠ roteamento '{cfg['default']}'")
    extra = {p.stem for p in agents_dir.glob("*.md")} - set(routing["agents"])
    problems += [f"{name}: agente sem entrada em model_routing.yaml" for name in sorted(extra)]
    return problems


def sync(routing: dict | None = None, agents_dir: Path = AGENTS_DIR) -> list[str]:
    """Reescreve `model:` no frontmatter; retorna os agentes alterados."""
    routing = routing or load_routing()
    changed = []
    for name, cfg in routing["agents"].items():
        path = agents_dir / f"{name}.md"
        text = path.read_text(encoding="utf-8")
        match = _FRONTMATTER.match(text)
        if not match:
            raise ValueError(f"{path.name}: frontmatter YAML ausente")
        head = match.group(1)
        line = f"model: {cfg['default']}"
        new_head = _MODEL_LINE.sub(line, head) if _MODEL_LINE.search(head) else f"{head}\n{line}"
        if new_head != head:
            path.write_text(text.replace(head, new_head, 1), encoding="utf-8")
            changed.append(name)
    return changed


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="seib-agents", description=__doc__)
    parser.add_argument("command", choices=["check", "sync"])
    args = parser.parse_args(argv)
    if args.command == "sync":
        changed = sync()
        print(f"Atualizados: {', '.join(changed) if changed else '(nenhum)'}")
    problems = check()
    for p in problems:
        print(f"  - {p}", file=sys.stderr)
    print("Roteamento consistente." if not problems else f"{len(problems)} problema(s).")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
