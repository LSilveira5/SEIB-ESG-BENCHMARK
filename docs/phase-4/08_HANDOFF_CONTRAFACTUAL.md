# Handoff — análise contrafactual de alavancas de governança (ADR-0010)

Agente: architect. Data: 2026-11-18. Fluxo seguido: INSPECT → PLAN (ADR) → aprovação do usuário →
IMPLEMENT → TEST → REVIEW (auditoria independente) → REPORT.

## Task

Acrescentar à engine SEIB uma análise contrafactual de "alavancas de governança": quanto a nota
ESG da Smart Fit mudaria se ela adotasse, isoladamente ou em conjunto, práticas de governança no
nível da mediana dos pares. ESG tratado como risco monitorável, não como projeção de nota. O
resultado é hipotético, rotulado, e não pode alterar nenhuma saída oficial.

## Context

- Versão publicada da nota: v0.13 (motor `seib.scoring@0.10.0`, `config/scoring/pilot_v0.13.yaml`),
  commit `e3178c0`. Smart Fit em 2025: ESG 23,72, 4ª de 4; Governança 10,94, a menor das seis.
- ADR-0010 escrito antes de qualquer código e aprovado pelo usuário em 2026-11-18, com duas
  decisões: saída em subpasta `contrafactual/` e autorização para citar o resultado na seção do
  CFA.
- Delegação: a implementação é de um só domínio (scoring) e foi feita diretamente pelo architect;
  a revisão foi delegada ao `independent-auditor`, que recebeu arquivos e não resumos.

## Findings

- O motor já tinha o mecanismo de variantes (troca de nível de rubrica, retirada de célula). Faltava
  só permitir a troca do valor de uma célula quantitativa.
- Todos os valores de aceitação do usuário batem dentro de ±0,1 (tabela na auditoria). A base dá
  10,94 e não 10,95 porque o mapa fixo das rubricas usa 33,3 e 66,7.
- Com todas as alavancas de governança, a Smart Fit iria a 37,89 e passaria a Basic-Fit (3ª). Cada
  alavanca de conselho ou comitê vale 2,5 pontos; as duas de rubrica, 3,3.
- O ganho conjunto é igual à soma dos isolados neste caso (14,17).
- A alavanca do comitê de auditoria parte de um valor que é limite inferior: o ganho real fica
  entre 0 e cerca de +3,0.
- O nível 2 da meta climática exige compromisso na SBTi; com a meta só quantificada (nível 1) o ESG
  seria 39,97, não 42,06.
- `docs/methodology/FINANCIAL_TRANSMISSION.md` não contém a regra "sensibilidade de Ke fora da
  engine"; ela ficou registrada no ADR.

## Changes

- Módulo novo, sem lógica de nota: resolve alvos, monta variantes e chama
  `engine_v03.evaluate_year`.
- Extensão aditiva do motor: `Variant.value_overrides` e seu tratamento em `variant_res`; auxiliar
  `technical_ties` (regra única de empate técnico, agora usada pela nota oficial, pela sensibilidade
  e pelo módulo); `ScoringResult.v03_sink`; despacho do subcomando no CLI.
- Arquivo de alavancas com 7 alavancas e 8 cenários; a mediana dos pares é regra, não número.
- Saída em `exports/ciclo2/contrafactual/`: CSV (54 linhas: 9 cenários × 6 empresas) e manifesto.
- Documento de método; parágrafo e Exhibit [C] na seção do CFA; adendo ao ADR; registro da
  auditoria; registro no log de desempenho.
- A versão do motor **não** subiu (o ADR propunha 0.11.0): um teste existente fixa a versão e o
  pedido proíbe alterar testes existentes.

## Files Modified

- `docs/decisions/ADR-0010-analise-contrafactual-de-alavancas.md` (novo) e `docs/decisions/README.md`
- `src/seib/scoring/counterfactual.py` (novo)
- `src/seib/scoring/engine_v03.py`, `src/seib/scoring/engine.py`, `src/seib/scoring/cli.py`
- `config/scoring/counterfactual_levers_v0.1.yaml` (novo)
- `tests/test_counterfactual.py` (novo; nenhum teste existente alterado)
- `docs/methodology/COUNTERFACTUAL_LEVERS.md` (novo)
- `gen_cfa_section.py` e `05_SECAO_ESG_CFA.md` (retirado da cópia pública)
- `docs/audits/2026-11-18-auditoria-modulo-contrafactual.md` (novo)
- `docs/agents/MODEL_PERFORMANCE_LOG.md`
- Não versionado: `exports/ciclo2/contrafactual/counterfactual_levers.csv` e
  `counterfactual_manifest.json`

## Tests

- `uv run pytest -p no:cacheprovider -o addopts="" -q` → 553 passed, 1 xfailed (28 testes novos).
- `uv run seib-score counterfactual` → 9 cenários; valores de aceitação dentro de ±0,1.
- Hashes dos 39 arquivos do nível superior de `exports/ciclo2/` iguais antes e depois de todas as
  execuções do módulo.
- `uv run seib-score --config config/scoring/pilot_v0.13.yaml --export-dir <scratchpad>` depois do
  auxiliar de empate técnico → os 34 CSV idênticos aos publicados; `RANKING_PRELIMINAR.md` difere
  só na ordem de duas linhas, instabilidade já registrada na auditoria final da v0.13.
- Os testes de aceitação e o de ponta a ponta dependem de `data/silver` e são pulados onde ele não
  existe.

## Risks

- As correções feitas depois da auditoria não foram reauditadas, inclusive o auxiliar de empate
  técnico, que entrou no caminho da nota oficial (conferido por reexecução).
- `exports/ciclo2/manifest.json` traz hashes de código do commit `e3178c0`, que não coincidem mais
  com três arquivos do motor. As notas são idênticas.
- O resultado pode ser lido como previsão. Os textos levam o rótulo e as ressalvas, mas o risco
  aumenta quando o número circula fora do documento.
- A seção do CFA depende de um arquivo não versionado: sem rodar o módulo, o gerador omite o
  parágrafo e o Exhibit [C] (agora com aviso).
- Os alvos por mediana valem para a fotografia de 2025.

## Open Questions

1. Usuário: regerar o `manifest.json` oficial para atualizar os hashes de código (muda só data de
   geração e hashes), ou manter como está, com o registro no adendo do ADR?
2. Usuário: commit desta entrega.
3. Usuário: manter no CFA os dois cenários de meta climática (nível 1 e nível 2) ou só um.
