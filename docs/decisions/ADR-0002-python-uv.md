# ADR-0002 — Python 3.12 e uv

- **Estado:** Aceito provisoriamente (aguarda ratificação do usuário, D-09) · **Data:** 2026-11-16

## Contexto

A máquina tem Python 3.12, 3.14 e 3.15 e o `uv`. A pilha prevista para as fases
seguintes (DuckDB, Polars, bibliotecas geoespaciais com dependências nativas) depende
de wheels binários, que chegam com atraso às versões mais novas do Python.

## Decisão

- Python **3.12** fixado em `.python-version`; `requires-python = ">=3.12"`.
- `uv` para ambiente e travamento (`uv.lock` versionado).
- Layout `src/`, empacotado com hatchling; testes com pytest.
- Dependências entram uma a uma, com justificativa no `pyproject.toml` ou em ADR.
  Fase 1: apenas `pydantic` e `pyyaml`.

## Alternativas consideradas

- Python 3.15 (padrão do sistema) — rejeitada: risco de ausência de wheels para a
  pilha das fases 3 e 4. **Não verificado** pacote a pacote; a escolha é conservadora.
- pip + venv / Poetry — rejeitadas: `uv` já está instalado e trava o ambiente.

## Consequências

- Subir a versão do Python é barato (um arquivo) quando a pilha permitir.
- Nenhuma ferramenta da lista de investigação foi instalada "para testar".
