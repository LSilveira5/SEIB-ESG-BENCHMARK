# Relatório do ciclo 1 — piloto de dados reais e ranking preliminar

- **Data:** 2026-11-17 · **Consolidação:** `architect`
- **Estado:** resultados **preliminares, não validados**. Nada foi commitado.
- **Auditoria independente:** [`../audits/2026-11-17-fase-2-piloto.md`](../audits/2026-11-17-fase-2-piloto.md);
  respostas em [`06_AUDIT_RESPONSE.md`](06_AUDIT_RESPONSE.md). As correções feitas depois
  da auditoria **não foram reauditadas**.

## 1. Respostas às perguntas do critério de sucesso

| Pergunta | Resposta com os dados do ciclo |
|---|---|
| Quais indicadores conseguimos medir? | Dos 18 indicadores pontuáveis, 5 atingem o mínimo de 4 pares comparáveis no grupo de academias: energia por academia (E02, 2024 e 2025), energia renovável (E05, 2024), mulheres na liderança (S08, 2024 e 2025), mulheres no conselho (G03, 2024 e 2025) e independência do conselho (G01, 2025). Separação CEO/chairman (G07) tem 4 pares, mas todos empatam e o indicador é retirado |
| Quais empresas apresentam melhor desempenho? | **Não há resposta por pilar.** Nenhum pilar atinge 50% de cobertura no grupo de academias em 2024 ou 2025; não há nota ESG consolidada nem ranking oficial |
| Em quais pilares a Smart Fit se destaca? | Só há leitura por indicador: 1ª de 4 em energia renovável (2024, 35,64%); 3ª de 6 em mulheres na liderança (2025, 43,5%) |
| Em quais fica para trás? | Composição do conselho: última em independência (4ª de 4 em 2025, 33,3%) e em mulheres no conselho (6ª de 6 em 2024 e 2025, 12,5%). Na B3: 29ª de 46 em "Governança (conselho) — parcial" em 2025 |
| Qual a cobertura e a confiabilidade? | Cobertura ponderada por pilar no grupo de academias em 2025: E até 12%, S 11%, G 20–40%. Dos insumos das notas de academias, 30 confirmados por segunda extração e 24 não verificados. Na B3, 5 confirmados e 419 não verificados |
| Quais lacunas impedem conclusões? | Ver §6 |

## 2. Dados efetivamente coletados

- **62 entidades:** 14 redes de academias (6 de referência, Life Time, 7 do universo
  estendido) e 48 companhias da B3 de varejo e setores correlatos.
- **Silver:** 15.941 observações, 16.034 versões, 155 documentos, 2.354 notas de
  cobertura, 19 conflitos, 257 eventos de verificação.
- **Coverage Matrix:** uma linha por indicador × entidade × exercício, com os cinco estados.
- **Base de controvérsias:** 40 eventos em 7 entidades (28 da Smart Fit), com status de
  evidência; não comparável entre empresas por viés de cobertura.
- **Base de contexto:** 10 fatos (PwC Global Investor Survey 2025 e PRI).
- **Rejeições de ingestão:** 59 linhas em quarentena, com motivo.

## 3. Fontes e evidências

- Documentos oficiais das companhias (relatórios anuais e de sustentabilidade, formulários
  regulatórios), dados abertos estruturados (CVM FRE e DFP, SEC XBRL, filings.xbrl.org,
  UK Gender Pay Gap Service, SBTi) e lotes entregues pelo usuário (exportações do FactSet
  e downloads manuais), estes sempre `restricted`.
- 128 fontes no Source Registry. Várias fontes novas têm permissão de armazenamento
  `unknown` (achado B-6 da auditoria, pendente do usuário).
- Toda observação não calculada tem documento, página ou tabela e trecho.

## 4. Resultados preliminares

**Grupo de academias (`fitness_core`), oficial — mínimo de 4 pares.** Nenhum pilar com
nota em 2024 ou 2025. Smart Fit por indicador:

| Ano | Indicador | Posição | Valor | Verificação |
|---|---|---|---|---|
| 2024 | E02 energia por academia | 3ª de 5 | 225,59 MWh | não verificado |
| 2024 | E05 energia renovável | 1ª de 4 | 35,64% | não verificado |
| 2024 | G03 mulheres no conselho | 6ª de 6 | 12,5% | confirmado |
| 2025 | E02 energia por academia | 3ª de 4 | 228,57 MWh | não verificado |
| 2025 | G01 independência do conselho | 4ª de 4 | 33,3% | confirmado |
| 2025 | G03 mulheres no conselho | 6ª de 6 | 12,5% | confirmado |
| 2025 | S08 mulheres na liderança | 3ª de 6 | 43,5% | confirmado |

Ressalvas: a energia da Smart Fit cobre só eletricidade e parte das unidades (viés a seu
favor em E02); Planet Fitness entra só com clubes próprios (cerca de 10% da rede);
"liderança" tem definições diferentes entre empresas; o G03 de 2025 da Smart Fit usa uma
composição posterior ao exercício (achado C-2, a rever).

**Cenário exploratório (mínimo de 3 pares), não oficial.** Único pilar com nota:
ambiental de 2024 para Basic-Fit (66,7) e SATS (64,6), com 50% de cobertura.

**Grupo B3 (`b3_adjusted`) — "Governança (conselho) — parcial"** (independência e mulheres
no conselho; sem ESG Performance):

| Ano | Entidades com nota | Smart Fit |
|---|---|---|
| 2023 | nenhuma (sem FRE na janela) | — |
| 2024 | 46 | 38ª (26,7) |
| 2025 | 46 | 29ª (42,6) |

**Disclosure & Data Quality, 2025** (não multiplica desempenho; consistência não
avaliada): SATS 68,5 · Basic-Fit 63,5 · Smart Fit 62,6 · The Gym Group 59,7 · Planet
Fitness 46,9 · Viva Leisure 43,5.

**Risk & Controversy:** não avaliado. **FMS e IMS:** não avaliados.

Arquivos: `exports/ciclo1/RANKING_PRELIMINAR.md` e CSVs (fora do git); versão anterior à
auditoria em `exports/ciclo1/_pre_audit/`.

## 5. Arquivos criados e testes

- Código: `src/seib/pipeline/` (ingestão, validação, armazenamento, normalização, cálculo,
  cobertura, verificação), `src/seib/scoring/` (motor), `src/seib/registry/catalog.py`.
- Catálogo: `registry/indicators/dictionary/` (120 indicadores, verbatim),
  `registry/indicators/metrics/` (38 métricas FIN/CTX), `registry/entities/` (62),
  arquivos novos em `registry/sources/`.
- Configuração: `config/scoring/` (`pilot_v0.2.yaml`, papéis dos indicadores, tabelas
  harmonizadas v0.1 e v0.2, regras da B3), `config/calculations.yaml`.
- Documentos: `docs/phase-2/01`–`08`, `docs/methodology/SCORING_PILOT_V0.1.md`, ADR-0009,
  relatório de auditoria.
- Testes: `uv run pytest` → 245 passed, 1 xfailed. `uv run seib-registry validate` → OK.

## 6. Limitações

1. **Sem nota de pilar.** O resultado central do ciclo é que os dados comparáveis não
   bastam para pontuar E, S ou G no grupo de academias.
2. **Ambiental:** só energia tem pares. Smart Fit não tem inventário de GEE antes de
   2025 (e o de 2025 cobre só o Brasil); Viva Leisure não publica nada; água e resíduos
   foram declarados não materiais por Basic-Fit e SATS.
3. **Social:** nenhuma rede publica LTIFR; turnover e taxas de acidente têm definições
   diferentes; NPS só da Smart Fit.
4. **Governança:** faltam presença em reuniões e independência do comitê de auditoria;
   Life Time e Xponential sem proxy; Planet Fitness sem proxy de 2023 e 2024.
5. **Verificação:** 257 valores conferidos por segunda extração (todos fiéis ao
   documento; 2 com indicador errado). A v0.2 da tabela harmonizada e os dados da B3 quase
   não foram conferidos. Auditor e coletores são da mesma família de modelos.
6. **Regras são hipóteses do piloto**, sem validação metodológica; posição relativa em
   grupo pequeno não é nível absoluto.
7. **Dados sem backup:** `data/staging/` e `data/silver/` não são versionados.
8. **Pendências da auditoria:** C-2, B-5, B-6, B-7 e a reauditoria das correções.

## 7. Plano de expansão (ciclo 2)

| Prioridade | Tarefa | Efeito esperado |
|---|---|---|
| 1 | Reauditar as correções e a tabela harmonizada v0.2; corrigir C-2 (v0.3) | Resultado confiável |
| 2 | Proxy statements de Life Time, Xponential e Planet Fitness (2023–2025); presença e comitê de auditoria das seis redes | Fechar o pilar G |
| 3 | Relatório ESG completo de 2025 da Planet Fitness; relatórios de sustentabilidade de 2023–2024 dos pares onde só há 2025 | Elevar pares em E05, E16, S02 |
| 4 | Decidir tratamento de indicadores que os pares não publicam (LTIFR, água): manter, substituir por indicador equivalente, ou rever o mínimo de pares | Fechar E e S ou assumir que não fecham |
| 5 | Ratings ESG de terceiros (exportação do FactSet) | Validação externa |
| 6 | Bases estruturadas de controvérsias (DataJud, Consumidor.gov.br) e contingências dos pares | Risk & Controversy comparável |
| 7 | Tabela harmonizada para a B3 com os relatórios de sustentabilidade das 10 companhias já coletadas | Ambiental e social na B3 |
| 8 | Análises de sensibilidade ESG→valuation (ver `docs/methodology/ESG_VALUATION_REFERENCES.md`, em elaboração) | Seção financeira do relatório |
| 9 | Manifesto do lote FactSet, atualização do contrato, backup de `data/` | Governança dos dados |
