# Resposta à reauditoria da v0.4 e versão v0.5 (2026-11-17)

Auditoria: `docs/audits/2026-11-17-reauditoria-v0.4-ciclo-2.md`. Resultado **preliminar, não
reauditado**: a v0.5 ainda não passou por validação independente.

## Decisão do usuário (2026-11-17)

Diante do achado W-1, o usuário escolheu **incluir a Basic-Fit no G09** (em vez de deixar o
indicador só descritivo).

## Regra única de G09 (v0.5)

Independentes = membros do comitê cobertos por rótulo ou declaração de independência
publicada. Membro nomeado como não independente não conta. Membro sem rótulo não conta, e a
linha leva a marca **LIMITE INFERIOR**.

- **Basic-Fit 2024 e 2025: 2 de 3.** O relatório anual lista os três membros do Audit & Risk
  Committee (Carin Gorter, Hans Willemse, Rob van der Heijden; AR2024 p.130, AR2025 p.128) e
  nomeia Hans Willemse como único conselheiro não independente (83,3% = 5 de 6; AR2024 p.128,
  AR2025 p.126). Conferido pelo `architect` no texto extraído dos dois PDFs. O valor 2 não é
  impresso como tal: é rótulo coletivo, como o já usado para a SATS.
- **Smart Fit 2024 e 2025: 2 de 3, marcado como limite inferior.** O coordenador do comitê
  não tem rótulo no Formulário de Referência. Se for independente, o valor é 100%.

## O que mudou

| Item | Mudança |
|---|---|
| Dados | Lote `.c5`: 2 observações novas (`data/staging/basic-fit/observations.c5.jsonl`), ingeridas no commit Silver `20261117T152254900608Z-ingest-5fc5d2`. Nenhuma observação anterior foi alterada. Backup verificado por hash antes: `C:\dev\ESG_CFA_backups\2026-11-17_pre-v0.5\` (423 arquivos) |
| Configuração | `config/scoring/pilot_v0.5.yaml` e `harmonized_inputs_v0.5.yaml` (arquivos novos; v0.4 intacta). Diferença de conteúdo: Basic-Fit G09 2024/2025 de `exclude` para `use`; marca de limite inferior na Smart Fit |
| Motor | `ENGINE_VERSION` 0.5.0 (cobre as colunas `pivotal_units` e `low_discrimination_units`, parte de W-4); configuração padrão da CLI = v0.5 |
| Saídas | `exports/ciclo2/` regerado; v0.4 arquivada em `exports/ciclo2/_v0.4/` com aviso |

## Resultado (pilar de Governança, academias)

Confere com o cenário B recalculado pelo auditor.

| Empresa | 2024 | 2025 |
|---|---|---|
| Planet Fitness | 80,0 | 76,7 |
| SATS | 63,3 | 70,0 |
| Viva Leisure | 60,0 | 53,3 |
| Basic-Fit | 56,7 | 56,7 |
| The Gym Group | 36,7 | 40,0 |
| Smart Fit | 3,3 | 3,3 |

G09: Planet Fitness, SATS, The Gym Group e Viva em 100% (nota 70); Basic-Fit e Smart Fit em
66,7% (nota 10). Cobertura do pilar 60% para as seis.

## Ressalvas que permanecem

- O pilar continua no limite: sem qualquer um de G01, G03 ou G09 fica insuficiente.
- G09 continua pouco discriminante (dois valores) e dominado pelo regime de listagem (W-3).
- Se o coordenador do comitê da Smart Fit for independente, ela sobe a 100% em G09 e a
  Basic-Fit passa a ser a única abaixo.
- **W-2 em aberto:** G01 da SATS (5 de 7 por inferência de cargo; a empresa declara 7 de 7).
  Com 7 de 7 a SATS passaria a primeira do pilar. Aguarda decisão do usuário.

## Achados não tratados nesta versão

W-3 (critério explícito de `force_descriptive`), W-4 (commit/tag e hash de código no
manifesto; depende de autorização de commit), W-5 (fotografia de 2024 da Smart Fit fora da
janela de 6 meses), W-6 (páginas de evidência), W-9 (Clever Fit no denominador de 2025),
W-10 (teste de `low_discrimination_units`), V-9, V-11, V-13. Tratados: W-1 (regra única), W-7
(aviso em `_v0.3/`), W-8 (números corrigidos em `16_CYCLE2_REPORT.md` §11).
