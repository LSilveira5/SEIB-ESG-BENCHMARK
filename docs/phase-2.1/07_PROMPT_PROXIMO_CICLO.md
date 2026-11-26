# Rascunho de prompt — SEIB | Ciclo 3: nota ESG, ranking e médias

Rascunho preparado pelo `architect` em 2026-11-17, a pedido do usuário. Os itens marcados
**[ESCOLHER]** são decisões de método que só o usuário pode tomar; cada um traz a opção
recomendada e a alternativa. Apague o que não quiser e envie.

---

SEIB | CICLO 3: NOTA ESG CONSOLIDADA, RANKING E MÉDIAS

1. Objetivo

Produzir, para as seis redes de academias (Smart Fit, Basic-Fit, Planet Fitness, The Gym
Group, SATS, Viva Leisure), a nota de cada pilar (E, S, G), a nota ESG consolidada, o ranking
ESG e as médias do grupo, para 2025 e, onde houver dado, 2024. O resultado precisa existir
para as seis empresas. Onde o dado direto não existir, usar a melhor evidência disponível,
com o grau de confiança declarado ao lado de cada nota.

Ponto de partida: Ciclo 2.1 (`docs/phase-2.1/06_RELATORIO_CICLO_2_1.md`), motor 0.7.0. Hoje há
nota de Governança para as seis, nota Ambiental para quatro (cobertura de exatamente 50%) e
nenhuma nota Social. Ler o `CLAUDE.md`, o relatório do Ciclo 2.1 e a auditoria
`docs/audits/2026-11-17-auditoria-v0.7-ciclo-2.1.md` antes de começar.

2. Decisões de método (mudam regras dos ciclos anteriores)

2.1 Estrutura do pilar Social **[ESCOLHER]**
O pilar não fecha porque acidentes, dias perdidos e satisfação de clientes pesam dois terços
e ninguém os publica de forma comparável.
- (a) Recomendado: redistribuir o peso dos temas sem nenhum indicador comparável entre os
  temas que têm, registrando o tema como "não avaliado" e mostrando a nota com a cobertura
  ao lado.
- (b) Manter os pesos e baixar o limiar de cobertura do pilar Social.
- (c) Trocar os indicadores pontuáveis do Social pelos que têm dado (turnover, diferença
  salarial, mulheres na liderança, mulheres no quadro, canal de denúncias).

2.2 Limiar de cobertura do pilar (hoje 50%) **[ESCOLHER]**
- (a) Recomendado: manter 50% como limiar da nota "plena" e criar a nota "indicativa" entre
  25% e 50%, exibida com rótulo e cor próprios e sempre com a cobertura.
- (b) Baixar o limiar para 25% ou 33% para todos.

2.3 Mínimo de pares para ranking (hoje 4; 3 = descritivo) **[ESCOLHER]**
- (a) Recomendado: aceitar 3 pares com nota marcada como "indicativa".
- (b) Manter 4.

2.4 Proxies e estimativas dentro da nota **[ESCOLHER]**
Hoje o proxy tem identificador próprio e fica fora da nota do indicador original.
- (a) Recomendado: permitir que um proxy substitua o indicador original só para a empresa que
  não tem o dado direto, com desconto de confiança declarado (por exemplo, peso menor ou
  nota marcada), e nunca quando o dado direto existir.
- (b) Manter os proxies fora da nota.

2.5 Empresa sem dado num indicador **[ESCOLHER]**
Ausência não vira zero (regra mantida). Para a nota existir para as seis:
- (a) Recomendado: a nota do pilar é a média dos indicadores que a empresa tem, com a
  cobertura individual exibida; abaixo de um piso mínimo (por exemplo 2 indicadores), "sem
  nota".
- (b) Penalização explícita de divulgação: indicador não divulgado recebe a nota do pior par
  com dado. Isso muda a regra "ausência de divulgação não é desempenho ruim" e precisa ser
  uma decisão declarada.
- (c) Imputar pela mediana do grupo, marcado como imputado.

2.6 Rubricas para indicadores de política e gestão **[ESCOLHER]**
Aprovar o lote A de `docs/methodology/RUBRICS_PROPOSAL_V0.1.md` (G27 e G39) e autorizar
rubricas para os indicadores sociais e ambientais de gestão em que as seis têm evidência
(canal de denúncias, metas climáticas, política de diversidade, supervisão ESG), com regra
única e piso legal por país.

2.7 Pesos entre pilares **[ESCOLHER]**
Hoje 30/35/35 (E/S/G) como hipótese. Confirmar, ou definir por materialidade para academias.

2.8 Independência do conselho da SATS **[ESCOLHER]**
7 de 7 (declaração da empresa, hoje provisório) ou 5 de 7 (definição estrita para todas).

2.9 Pares exploratórios
Life Time, Xponential, Leejam e Fast Fitness Japan continuam fora do ranking. Podem entrar
só como referência nas médias de governança. **[CONFIRMAR]**

3. Entregas

1. Nota por pilar, nota ESG, ranking ESG e médias do grupo (média, mediana, melhor e pior)
   para as seis, 2025 e 2024.
2. Para cada nota: cobertura, número de indicadores, parcela apoiada em dado direto,
   calculado, proxy e estimativa, e um grau de confiança (alto, médio, baixo) com critério
   declarado.
3. Análise de sensibilidade obrigatória: o ranking ESG sob as alternativas de 2.1 a 2.5 e de
   2.7 e 2.8, mostrando quais posições são estáveis e quais mudam.
4. Posição da Smart Fit: nota, posição, distância à média e à mediana, pontos fortes e
   fracos por tema, e a comparação nacional com a B3.
5. Dashboard e painel por tema atualizados, com a aba de ranking ESG e a de sensibilidade.
6. Relatório de limitações: o que é dado, o que é método, o que é suposição.
7. Auditoria independente antes de publicar qualquer nota consolidada.

4. Coleta que ainda vale a pena

- Demais relatórios de transparência salarial da Smart Fit (por estabelecimento).
- Clientes das academias próprias Bio Ritmo/Nation no Brasil; método do Escopo 2 da Smart
  Fit; refrigerantes da Basic-Fit e da The Gym Group.
- Evidência para as rubricas nas seis empresas (uma passada igual para todas).
- Segundo passe em Planet Fitness e Viva Leisure.

5. Restrições mantidas

- Preservar os commits; nenhum commit sem autorização; nenhum reset, rebase ou operação
  destrutiva.
- Backup verificado antes de ingestões; observações históricas não são alteradas.
- Nada inventado: toda nota precisa ser reconstituível até documento, página e trecho, ou até
  a fórmula e os insumos.
- Toda nota apoiada em proxy, estimativa, limite ou decisão provisória aparece marcada.
- Escopo exclusivamente ESG; a planilha de valuation é só contexto.
- FactSet: só arquivos exportados pelo usuário; a conta não tem o módulo ESG.
- Resultado rotulado como preliminar até a auditoria independente.

6. Critério de sucesso

- Seis empresas com nota E, S, G e ESG e com posição no ranking.
- Cada nota acompanhada de cobertura e grau de confiança.
- Sensibilidade publicada junto: o leitor vê o que é robusto e o que depende de método.
- Auditoria independente sem achado crítico em aberto.
