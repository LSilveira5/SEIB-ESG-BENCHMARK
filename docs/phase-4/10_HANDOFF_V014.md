# Handoff — v0.14, retorno do grupo e fechamento

Agente: architect. Data: 2026-11-19. Fluxo: INSPECT → PLAN → IMPLEMENT → TEST → REVIEW (auditoria
independente) → REPORT. Este handoff cobre a v0.14 (commit `eb7e6cd`) e o que veio depois dela.

## Task

1. Conferir o retorno escrito do grupo sobre a nota ESG da Smart Fit, corrigir o que procede e dizer
   o que fazer com o resto (v0.14).
2. Cumprir três decisões do usuário: estrutura acionária, citação da XP e da MSCI, comparação com a
   B3 numa data só.
3. Fechar as pendências menores das auditorias e entregar com commit.

## Context

- Versão anterior: v0.13 (motor 0.10.0), commit `bf8c017`. Smart Fit em 2025: ESG 23,72, 4ª de 4.
- Arquivos entregues pelo usuário: relatório de corretora de 2023 (restrito) e Formulário de Referência
  2026 da Smart Fit, versão 8.
- Registro completo: [03_DECISOES_CICLO_4.md](03_DECISOES_CICLO_4.md) §11 a §13. Auditorias em
  `docs/audits/2026-11-19-*`.

## Findings

- Os pesos 25/40/35 não são da MSCI; são julgamento da equipe.
- O conselho de 9 membros com 4 independentes é o eleito em 24/04/2026. A base usa o de 8 membros
  do formulário de 12/01/2026; o relatório de sustentabilidade de 2025 lista 9 nomes (conflito aberto).
- O vazamento de gás refrigerante (13.758 tCO₂e, 74% do Escopo 1) fica fora das emissões por aluno
  da Smart Fit, mas está dentro do número da Basic-Fit. A comparação oficial favorece a Smart Fit
  contra a Basic-Fit.
- A posição na B3 (30ª de 49) mistura duas datas de conselho. A regra testada para usar uma data só
  não garante isso e não foi adotada.
- Estrutura acionária: em 31/12/2025 a Smart Fit tinha o bloco vinculado por acordo mais concentrado
  das seis (21,73%); as seis têm uma ação, um voto. A ausência de controlador é fato de 2026.
- Em nenhuma leitura a Smart Fit sai do 4º lugar.

## Changes

- Motor 0.11.0 e `pilot_v0.14.yaml`: cenários podem trocar o valor de uma célula e os pesos ESG; três
  cenários novos (pesos de provedor externo (retirado da cópia pública: dado de provedor comercial), emissões com vazamento, conselho de 2026). Nenhuma nota muda.
- Motor 0.12.0: opção `single_board_date` nas regras da B3, desligada. `b3_fre_rules_v0.4.yaml` está
  marcado como experimental, não adotado.
- Motor 0.13.0: aviso e registro no manifest de cada valor alternativo de cenário; marca pelo campo
  `hypothetical`; classe de ressalva mantida no cenário; teste de regressão dos três cenários.
  Auditado em `docs/audits/2026-11-19-auditoria-motor-0.13-pendencias.md`: um achado importante,
  corrigido.
- Geradores: fatos do texto do CFA em `tools/cfa_facts.yaml`, com fonte; lista de conferência humana
  com a linhagem lida da base.
- ADR-0011 rejeitado por decisão do usuário: estrutura acionária fica como contexto, fora da nota.
  Coleta preservada em [11_COLETA_ESTRUTURA_ACIONARIA.md](11_COLETA_ESTRUTURA_ACIONARIA.md).
- Citação da XP e da MSCI liberada pelo usuário; a seção do CFA identifica a fonte secundária.
- Saídas republicadas em `exports/ciclo2/`; v0.13 arquivada em `exports/ciclo2/_v0.13`.
- Nenhuma observação de Silver criada ou alterada.

## Files Modified

Depois do commit `eb7e6cd`:

- `src/seib/scoring/__init__.py`, `engine_v03.py`, `counterfactual.py`, `report.py`, `b3_rules.py`
- `config/scoring/b3_fre_rules_v0.4.yaml` (novo, não adotado)
- `tests/test_scoring_v014.py`, `test_counterfactual.py`, `test_scoring_v08.py`,
  `test_b3_single_board_date.py` (novo)
- `docs/phase-4/tools/gen_cfa_section.py`, `gen_human_check.py`, `cfa_facts.yaml` (novo)
- `docs/phase-4/03_DECISOES_CICLO_4.md`, `04_RELATORIO_FINAL_SEIB.md`, `05_SECAO_ESG_CFA.md`,
  `09_CONFERENCIA_HUMANA.md`, `10_HANDOFF_V014.md`, `11_COLETA_ESTRUTURA_ACIONARIA.md` (novo)
- `docs/decisions/ADR-0011-estrutura-acionaria-na-governanca.md`, `docs/decisions/README.md`
- `docs/audits/2026-11-19-auditoria-v0.14-retorno-do-grupo.md`,
  `2026-11-19-auditoria-v0.15-b3-data-unica.md` (novo),
  `2026-11-19-auditoria-motor-0.13-pendencias.md` (novo)
- `docs/agents/MODEL_PERFORMANCE_LOG.md`, `registry/sources/cycle4_sources.yaml`
- Não versionado: `exports/ciclo2/`, `data/restricted/user-provided/` (relatório da corretora e formulário)

## Tests

- `uv run pytest -p no:cacheprovider -o addopts="" -q` → 574 passed, 1 xfailed.
- Tabelas de nota, pilar, ranking, estabilidade e contrafactual idênticas às do motor 0.12.0, fora
  colunas de versão. Única diferença nas saídas: confiança do pilar Ambiental da Smart Fit no cenário
  C33, de alta para média.
- Texto da seção do CFA idêntico ao anterior, fora a linha de versão.
- `uv run seib-registry validate` → OK.

## Risks

- A seção do CFA cita relatório de corretora com termos de uso não lidos; risco de licença assumido
  pelo usuário.
- A comparação com a B3 continua misturando duas datas de conselho; o texto traz a ressalva.
- A lista de conferência mostra 100 trechos extraídos por IA ainda sem segunda leitura.
- A coleta de estrutura acionária foi extraída por IA, sem conferência humana, e não está na base.
- A estimativa "35ª a 39ª" na B3 é do auditor da v0.14, não do motor.
- As correções feitas depois da última auditoria não foram reauditadas.
- A queda de confiança no cenário C33 é efeito da regra de manter a classe de ressalva, não de dado novo.

## Open Questions

1. Equipe: segunda leitura humana dos trechos marcados como prioridade em
   `09_CONFERENCIA_HUMANA.md` (retirado da cópia pública).
2. Equipe: conflito V-10 (8 membros no formulário de 12/01/2026, 9 nomes no relatório de
   sustentabilidade de 2025).
3. Pendências menores abertas: evidência da declaração de independência da SATS em Silver; marca de
   folha substituída na lista de conferência; posições ordinais fixas no gerador do CFA; testes para
   os dois geradores.
