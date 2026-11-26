# Inventário de permissões FactSet / LSEG

**Nenhum conector foi implementado e nada foi automatizado.** As entradas
`factset-workstation`, `factset-developer-portal-api` e `factset-enterprise-sdk`
permanecem `blocked` no registry, e assim ficam até haver confirmação **documental**
de cada permissão abaixo.

## O que se sabe hoje

| Fato | Fonte | Grau |
|---|---|---|
| O usuário tem acesso à FactSet Workstation pelo CFA Research Challenge | Declaração do usuário | Declarado, sem documento no projeto |
| Acesso ao Developer Portal e às APIs FactSet não está confirmado | Declaração do usuário | Declarado |
| A página oficial de preparação do CFA Research Challenge lista "Official Rules" e "Participation Agreement" e não cita FactSet nem LSEG | Pesquisa de 2026-11-16 | Verificado na página |
| Resultados de busca citam, para o programa, tanto FactSet quanto "LSEG Workspace for Students" | Pesquisa de 2026-11-16 | **Não verificado** — trechos de busca, conflitantes |
| Termos públicos do site da LSEG: uso informativo e não comercial; reprodução proibida sem consentimento escrito | Termos lidos em 2026-11-16 | Verificado para o **site público**, não para um contrato |
| Termos públicos da FactSet sobre armazenamento e redistribuição | — | **Não localizados** (páginas só retornaram o título) |
| Mecanismos de exportação da Workstation (suplemento de Office, download para Excel) | Fontes secundárias | **Não verificado** em documentação oficial |

O ponto de partida, portanto, é confirmar **qual plataforma** a sua temporada do
programa fornece. Todo o restante depende disso.

## Permissões a confirmar

Para cada item: o que precisa ser respondido, o documento que comprova, e o que fica
bloqueado enquanto não houver resposta.

| # | Permissão | Pergunta a responder | Documento que comprova | Estado | Bloqueia |
|---|---|---|---|---|---|
| 1 | Produtos disponíveis | Qual plataforma (FactSet Workstation, LSEG Workspace, ambas)? Quais módulos: fundamentos, estimativas, ESG (Truvalue, scores LSEG), dados da B3, pares internacionais? | Carta ou e-mail de concessão do acesso; tela de produtos habilitados | Não confirmado | Saber se a plataforma serve a algum indicador |
| 2 | APIs autorizadas | Há acesso a Developer Portal / APIs / SDK? Com que chave e limites? | Termos do portal de desenvolvedor aceitos pela conta; confirmação do administrador | Não confirmado (usuário declara não ter) | Qualquer conector |
| 3 | Exportação | Quais mecanismos são permitidos (suplemento do Excel, download de relatórios, cópia de telas)? Há limite de volume? | Termos do programa; documentação do suplemento habilitado | Não confirmado | Importador manual |
| 4 | Armazenamento local | Pode-se guardar dado exportado em disco fora da plataforma? Em que forma (arquivo original, base derivada)? | "Participation Agreement" e termos de uso da plataforma | Não confirmado | Zona `data/restricted/` |
| 5 | Retenção | Por quanto tempo? Há obrigação de apagar ao fim do programa ou do acesso? Vale para derivados? | Idem | Não confirmado | Modelo de expurgo (ADR-0011 proposto) |
| 6 | Uso em modelos | Os dados podem alimentar modelos próprios (valuation, scoring, estatística)? Podem ser fornecidos a ferramentas de IA? | Idem; cláusulas de "derived data" e de uso por IA | Não confirmado | Qualquer cálculo com dado restrito; envio de conteúdo a modelos de linguagem |
| 7 | Redistribuição | Pode-se compartilhar dado bruto, tabelas ou gráficos com a equipe, o orientador, terceiros? | Idem | Não confirmado; presumido proibido | Qualquer saída compartilhável |
| 8 | Apresentações do CFA | O que pode aparecer no relatório e na apresentação do Research Challenge (números, gráficos, citação da fonte)? Exige atribuição? | "Official Rules" do programa; orientação do coordenador local | Não confirmado | Uso do SEIB no próprio trabalho da competição |
| 9 | Uso fora da competição | O acesso do programa cobre um projeto como o SEIB, ou só o trabalho da competição? | "Participation Agreement" | Não confirmado | A própria legitimidade de usar a plataforma no SEIB |
| 10 | Titularidade do acesso | A licença é individual, da equipe ou da universidade? Quem é o administrador? | Concessão do acesso | Não confirmado | Quem pode operar a importação |

O item 9 é o mais importante e costuma ser esquecido: se o acesso é concedido apenas
para a competição, nenhum dado da plataforma pode entrar no SEIB, qualquer que seja a
resposta dos demais.

## Como confirmar

1. Localizar o "Participation Agreement" e as "Official Rules" da sua temporada.
2. Perguntar por escrito ao coordenador local do CFA Research Challenge e, se houver,
   ao administrador da plataforma na universidade, os itens 3 a 9.
3. Guardar as respostas em `data/restricted/_licenses/` (fora do git) e registrar no
   Source Registry apenas o **resumo** e a data, com a referência ao documento.

## Regras até a confirmação

- Nenhum dado de FactSet ou LSEG entra no repositório nem em `data/`.
- Nenhum conteúdo dessas plataformas é colado em conversas com agentes.
- As entradas permanecem `blocked`; o schema já impede `approved` com permissão
  `unknown` ou `prohibited`.
- A arquitetura continua preparada para um conector futuro, sem código que dependa de
  credencial inexistente.

## Efeito no planejamento

A Fase 2 **não depende** deste inventário: a matriz de cobertura pode registrar essas
plataformas como `under_investigation`. Depende dele o importador manual da Fase 3 e
qualquer benchmark que use ratings de provedores.
