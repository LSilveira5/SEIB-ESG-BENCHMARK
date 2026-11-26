# ADR-0011 — Estrutura acionária e direitos de voto na Governança

- **Estado:** Rejeitado (decisão do usuário em 2026-11-19: estrutura acionária fica só como contexto no
  texto; não entra na nota). Nada foi implementado. Ver "Desfecho" no fim.
- **Data:** 2026-11-19
- **Relaciona-se com:** ADR-0009 (scoring preliminar); `docs/methodology/SCORING_METHOD_V0.3.md`;
  `config/scoring/rubrics_v0.7.yaml` (regra de piso legal global); `docs/phase-4/03_DECISOES_CICLO_4.md` §11.
- **Altera, se aceito:** o conjunto de indicadores que pontuam em Governança (metodologia). Exige
  auditoria independente.

## Contexto

O grupo observou que a nota de Governança do SEIB mede conselho, comitê de auditoria, remuneração
e supervisão, e não mede estrutura acionária nem direitos dos minoritários. Na análise absoluta do
grupo, esse critério recebeu 7,1 de 10 para a Smart Fit, com base em: Novo Mercado, uma ação um
voto, ausência de controlador e investidores institucionais de longo prazo.

O que a conferência mostrou:

1. **A ausência de controlador é um fato de 2026.** O Formulário de Referência 2026 (versão 8,
   item 1.13) registra que o acordo entre os acionistas controladores terminou em 23/02/2026,
   quando os Fundos Pátria venderam 6,88% do capital. Em 31/12/2025, data da nota, a companhia
   tinha controladores vinculados por acordo. A nota oficial é de 2025.
2. **O catálogo trata concentração acionária como neutra.** O indicador G10 ("Concentração
   acionária") traz a instrução "não pontuar com direção universal": concentração pode alinhar
   interesses ou concentrar poder.
3. **Uma ação um voto é piso de listagem pela regra em vigor.** O Novo Mercado só admite ações
   ordinárias (afirmação sem citação no repositório: o artigo do regulamento tem de ser conferido
   na coleta). A regra P1 das rubricas (`config/scoring/rubrics_v0.7.yaml`, bloco
   `legal_floor_rule_v0_4`) já trata regra do Novo Mercado como piso e foi aplicada assim ao canal
   de denúncia e ao treinamento em ética; o caso do G39 foi analisado no mesmo quadro. Um critério
   que é obrigação de ter ou fazer em alguma das seis jurisdições sai para todas. Pela regra
   atual, portanto, "uma ação, um voto" **sairia** da rubrica. Contá-lo como mérito, porque a
   adesão ao segmento é voluntária, exige mudar a P1 e rever os casos em que ela já foi aplicada.
4. **Nenhum dado dos pares foi coletado.** Classes de ações, direitos de voto e mecanismos de
   defesa das cinco empresas não estão na base.

## Decisão proposta

Criar uma rubrica de 0 a 3 com identificador próprio (o G10 do catálogo é concentração acionária,
neutro, e não deve ser redefinido), restrita ao que tem direção aceita em códigos de governança
(igualdade de voto e ausência de mecanismos que separam voto de capital), e manter concentração e
presença de controlador como contexto, sem nota.

| Nível | Critério proposto |
|---|---|
| 0 | Estrutura com direitos de voto desiguais: ações sem voto, voto plural, ou ações com voto e sem direito econômico |
| 1 | Uma só classe com voto e um voto por ação, declarados em documento da empresa |
| 2 | Nível 1 e nenhum mecanismo de defesa declarado no estatuto ou no relatório (mandatos escalonados do conselho, cláusula de dispersão acionária, ações de proteção, teto de voto) |
| 3 | Nível 2 e eleição de todos os conselheiros por voto dos acionistas em mandato de até dois anos, sem assentos reservados a um acionista |

Regras que valem como nas demais rubricas: nível só com evidência documental e página; silêncio não
é nível 0; leitura na data do exercício (31/12/2025); piso legal conferido nas seis jurisdições
antes de publicar; teto de rubricas de 50% do pilar; cenário de sensibilidade sem a rubrica.

## Efeito esperado

Não calculado: depende da coleta. Dois pontos que o usuário deve conhecer antes de decidir:

- A rubrica mede direitos de voto, não ausência de controlador. O ponto forte que o grupo viu na
  Smart Fit (sem controlador) não entra na nota de 2025 em nenhum desenho defensável.
- A inclusão acontece depois de conhecido o resultado e tende a favorecer a empresa analisada. Isso
  tem de ser declarado no relatório, como foi feito com os pesos.

## Alternativas

1. **Não pontuar; só contexto (situação atual).** A seção do CFA já registra a mudança de controle
   de 2026. Sem risco metodológico; não responde ao pedido do grupo.
2. **Pontuar concentração ou presença de controlador.** Contraria a instrução do catálogo e a data
   da nota. Não recomendado.
3. **Rubrica de direitos de voto (esta proposta).** Defensável, mas exige coleta, pisos legais e
   auditoria, e pode discriminar pouco se cinco das seis ficarem no mesmo nível.

## Decisões pedidas ao usuário

1. Seguir com a rubrica de direitos de voto (alternativa 3) ou manter só o contexto (alternativa 1).
2. Se seguir: manter a regra P1 (o critério "uma ação, um voto" sai para as seis e a rubrica fica
   só com os níveis 2 e 3) ou mudar a P1 para tratar a adesão voluntária ao Novo Mercado como
   mérito, revendo o canal de denúncia e o treinamento em ética pelo mesmo critério.
3. Se seguir: aceitar que a leitura seja a de 31/12/2025, com controladores, e que a situação de
   2026 fique no texto.

## Trabalho, se aceito

Coleta nos relatórios anuais e estatutos das seis (lote novo em Silver, com backup antes);
conferência de piso legal por jurisdição; rubrica em arquivo novo (`rubrics_v0.8.yaml`); regra de
leitura em `src/seib/scoring/rubrics.py` com testes; configuração nova; cenário sem a rubrica;
auditoria independente; atualização dos relatórios.

## Riscos

- Baixa discriminação entre os pares.
- Leitura de "mecanismo de defesa ausente" depende de silêncio documental, que a regra não aceita
  como evidência; o nível 2 pode ficar inalcançável para quem não declara.
- Mudança de método depois do resultado.

## Desfecho (2026-11-19)

O usuário primeiro pediu a inclusão na nota. Antes de qualquer mudança de método, o architect delegou ao
`document-intelligence` a coleta dos fatos nas seis empresas
([11_COLETA_ESTRUTURA_ACIONARIA.md](../phase-4/11_COLETA_ESTRUTURA_ACIONARIA.md); valores extraídos por IA, sem
conferência humana, não ingeridos em Silver). O que a coleta mostrou:

| Empresa | Maior acionista ou bloco vinculado por acordo | Data-base |
|---|---|---|
| Smart Fit | 21,73% (família Corona 14,86% + Fundos Pátria 6,87%; acordo vigente, controle compartilhado) | 31/12/2025 |
| Viva Leisure | 18,96% | 16/10/2025 |
| Basic-Fit | 11,74% | 31/12/2025 |
| Planet Fitness | 11,63% (calculado) | 09/03/2026 |
| The Gym Group | 8,08% | 31/12/2025 |
| SATS | 7,0% | 31/12/2025 |

- As seis têm uma classe com voto e um voto por ação: direitos de voto não diferenciam ninguém, além de serem
  piso de listagem pela regra P1.
- A única medida comparável é a concentração. Com "menos concentração é melhor", a Smart Fit ficaria em último
  das seis em 31/12/2025; contando só o maior acionista individual (12,10%), em 5º de 6.
- A ausência de controlador é posterior à data da nota (acordo resilido em 23/02/2026).
- As bases não são homogêneas: registro de acionistas, notificações de participação relevante e contas de
  custódia, em datas diferentes.

Com esses fatos, o usuário decidiu manter a estrutura acionária só como contexto. O indicador G10 do catálogo
segue como está (contexto, sem direção). A seção do CFA registra a mudança de controle de 2026 em texto, sem
número e sem nota.
