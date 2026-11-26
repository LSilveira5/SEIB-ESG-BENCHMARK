# Resposta à reauditoria de 2026-11-17

Relatório: [`../audits/2026-11-17-reauditoria-ciclo-1.md`](../audits/2026-11-17-reauditoria-ciclo-1.md).
Decisões do `architect`. As regras de publicação do Ciclo 2 são do usuário.

## Retificações

- O que [`06_AUDIT_RESPONSE.md`](06_AUDIT_RESPONSE.md) declarou como "corrigido" para o
  achado B-1 **não estava corrigido** (R-1): na B3 a composição continuou sendo a posterior
  à AGO do ano seguinte.
- Em [`08_CYCLE1_REPORT.md`](08_CYCLE1_REPORT.md) §4 ficam **retirados**: "1ª de 4 em
  energia renovável (2024)" (R-5), as posições em energia por academia (R-6), "3ª de 6 em
  mulheres na liderança" (R-7), o ranking de DDQ entre empresas (R-8) e as posições da
  Smart Fit na B3 apresentadas como exercícios 2024 e 2025 (R-1). Permanecem: independência
  do conselho (4ª de 4 em 2025) e mulheres no conselho (última nos dois anos; o valor de
  2025 passa a usar a composição anterior à troca de conselho — R-4).

## Decisões

| Achado | Decisão |
|---|---|
| R-1 (crítico) | Opção (a): a composição de conselho da B3 é rotulada como "última versão do FRE do ano-ref (em geral maio do ano seguinte, após a AGO)", identificada pelo ano-ref, nunca como exercício; a comparação fica restrita à B3 e não é cruzada com as academias. A opção (b), reconstruir 31/12 pelas datas de posse, foi rejeitada: perde quem saiu entre janeiro e a entrega e produziria conselhos incompletos sem aviso. Nova versão `b3_fre_rules_v0.2.yaml` |
| R-2 | Só exercícios encerrados em resumos e rankings (`publication.closed_fiscal_years_only`) |
| R-3 | Composição completa e nenhuma pessoa na categoria = 0%, não ausente |
| R-4 | Tabela harmonizada v0.3: conselho da Smart Fit em 2025 pela fotografia anterior à troca (FRE de 12/01/2026: 8 membros, 3 independentes, 1 mulher), a mais próxima de 31/12 que existe |
| R-5 | E05 só compara percentual sobre a energia TOTAL. Percentual só da eletricidade vira proxy (`PX-E05-ELEC`), exibido à parte. Smart Fit e The Gym Group ficam "não comparáveis" em E05 enquanto não publicarem energia total com a parte renovável |
| R-6 | E02 com denominador MÉDIO (média das contagens de início e fim do exercício, do mesmo perímetro); sem as duas contagens, não comparável. Smart Fit fica "não comparável" em E02 enquanto o dado for só eletricidade em perímetro parcial. Planet Fitness usa a linha "Corporate clubs" |
| R-7 | S08 compara um único nível: alta gestão (diretoria executiva e nível imediatamente abaixo, como cada empresa o define e publica). Gerentes de clube e recortes amplos viram contexto ou proxy. SATS 2024 e 2025 (linha idêntica ao total) ficam fora |
| R-8 | DDQ só com componentes disponíveis para todas as entidades do grupo; rastreabilidade sem o fator de verificação do SEIB; sem ranking de DDQ quando os componentes diferirem |
| R-9 | Reclassificação por novas observações; as rejeitadas ficam em Silver com o evento |
| R-10 | Taxonomia de ausência com sete categorias em `pilot_v0.3.yaml`; estimativa da própria empresa passa a ser marcada |
| R-11, R-13, R-14, R-15 | Aceitos; correção pelo `data-engineer` |
| R-12 | Regra: nenhum arquivo de `config/scoring/` é editado no lugar. Os arquivos v0.3 criados durante a auditoria eram novos e não alteravam o objeto auditado, mas a criação em `config/` durante o congelamento foi um erro de coordenação do `architect` |

## Regras do Ciclo 2 incorporadas (`pilot_v0.3.yaml`)

- 4 ou mais pares comparáveis: ranking e nota. Exatamente 3: comparação descritiva, sem
  posição nem nota. Menos de 3: dados e limitações. Pilar com cobertura ponderada abaixo de
  50%: sem nota.
- Universo principal: Smart Fit, Basic-Fit, Planet Fitness, The Gym Group, SATS, Viva
  Leisure. Life Time: referência complementar. Demais: análises complementares. B3 separado.
- A matriz `indicator_matrix_v0.3.yaml` substitui `indicator_roles_v0.1.yaml`. A troca do
  preferido de segurança (S16 → S17, TRIR) é proposta do `esg-specialist` pendente de
  aprovação do usuário; não altera nenhum resultado, porque nenhum dos dois tem pares.
- Proxies (`proxy_metrics_v0.3.yaml`) são exibidos à parte e não contam como cobertura.

## Pendente de nova auditoria

As correções do motor, a tabela harmonizada v0.3 e a matriz v0.3. Nenhuma nota consolidada
é apresentada como definitiva antes disso.
