# Fontes de contexto: PwC e PRI

Pesquisa de 2026-11-16 (agente `research`). Registry: `registry/sources/context_benchmarks.yaml`.
Fatos: `data/staging/_context/context_facts.jsonl` (4 linhas, `restriction_level: internal`).
Nenhum PDF ou página foi armazenado.

**Resultado em uma linha:** as três fontes não alimentam a metodologia ainda. As duas da
PwC bloquearam toda leitura automatizada (HTTP 403, inclusive `robots.txt`); do PRI só se leu
o texto dos Princípios e os termos do site. O bloqueio não foi contornado (protocolo de coleta, §3).

## Contagem de fatos por tópico

| Tópico | Fatos |
|---|---|
| investor_commitments | 3 |
| investor_expectations | 1 |
| decarbonisation_rate | 0 |
| carbon_intensity_benchmark | 0 |

## 1. PwC Global Investor Survey (`pwc-global-investor-survey`)

- **Oferece (não verificado):** pesquisa de opinião de investidores; as edições recentes e
  os percentuais pedidos só apareceram em imprensa e buscas, que não valem como origem.
- **Termos:** não localizados. A PwC recusou o acesso à página, ao PDF da edição 2025 e a
  páginas de filiais. Armazenamento e redistribuição ficam `unknown`; status `unverified`.
- **Extraído:** 0 fatos. Nenhum número foi escrito sem leitura primária.
- **Para retomar:** o usuário lê manualmente o PDF no navegador e confere a nota de direitos
  antes de qualquer cópia (achado B-6: não armazenar com permissão desconhecida).

## 2. PwC Net Zero Economy Index (`pwc-net-zero-economy-index`)

- **Oferece (não verificado):** taxa de descarbonização da intensidade de carbono do PIB por
  país e taxa exigida para 1,5 °C. Medida agregada por país, nunca por empresa.
- **Termos:** não localizados (403 também nos press releases do Reino Unido e da Irlanda).
  Edições citadas em imprensa divergem; não se escolheu nenhuma.
- **Extraído:** 0 fatos; nenhum dos 20 países foi preenchido.
- **Uso previsto após leitura:** referência externa para E17, só para dizer que a variação de
  uma academia deve ser lida contra o ritmo do país; nunca como alvo da empresa.

## 3. PRI (três entradas)

| Entrada | Situação |
|---|---|
| `pri-principles-and-website` | Páginas lidas em navegador. Termos do site: direitos reservados, reprodução ou outro uso exige consentimento escrito. |
| `pri-signatory-directory` | Rota antiga respondeu 404; o site atual não mostra diretório público (talvez só em área de login). Consulta não feita. |
| `pri-reporting-and-assessment` | Página só carregou em parte; relatórios individuais não acessados nem seus termos. |

- **Extraído (4 fatos):** "mais de 5000 signatários" (piso, sem data nem AUM); texto dos
  Princípios 1 e 3; a premissa de que fatores de sustentabilidade financeiramente materiais
  podem afetar o desempenho de carteiras. Todos são declarações institucionais.
- **Não obtido:** AUM, contagem exata, e a situação de signatário de BlackRock, Vanguard,
  State Street, Amundi, Schroders, Robeco, CPPIB, SPX, Pátria e GIC (os quatro últimos
  aparecem em G10 de `smartfit`; Norges Bank não apareceu nas observações G10 vistas). Como a consulta não foi feita, **não se
  pode dizer que algum deles "não consta"**; a lacuna é de acesso.
- **Armazenamento:** `prohibited` (leitura literal do aviso) para o site; só citação curta com
  atribuição foi mantida. A ratificação do usuário segue pendente.

## Como entram na metodologia (quando houver dado)

- §4 e §12: os Princípios 1 e 3 e a premissa de materialidade dão respaldo conceitual
  (investidores institucionais declaram integrar ESG e pedir divulgação); não quantificam
  transmissão financeira de empresa alguma.
- §9.3-§9.4: a situação de signatário de uma gestora seria descritor de contexto do fundo,
  não observação da academia. Só depois de consulta efetiva ao diretório.
- §7.1: taxas por país (se a PwC for lida) servem de limite ou trajetória externa de
  referência para E17; tratar como `calculated/estimated` de terceiro, em tabela de contexto.

## O que NÃO fazer

- Usar percentuais de pesquisa de opinião como peso de pilar ou de indicador sem decisão
  do usuário; opinião de investidores não é desempenho nem materialidade comprovada.
- Escrever em observações de empresa (`observations*.jsonl`) qualquer valor deste arquivo.
- Tratar compromisso de signatário como desempenho ESG da gestora ou das investidas.
- Inferir "não é signatário" por ausência nesta pesquisa.
- Citar números da PwC vistos em imprensa ou buscas; só leitura primária conta.
- Armazenar ou redistribuir páginas do PRI além de citação curta; contornar o 403 da PwC.

## Pendências para o usuário

1. Ler manualmente o Investor Survey e o Net Zero Economy Index e ditar ou colar os valores
   com a página; só então o `research` os registra.
2. Informar se há acesso ao diretório de signatários (login) e se a consulta pode ser feita
   manualmente.
3. Ratificar a política de armazenamento (B-6) para estas fontes.
