# Auditoria independente da v0.12 — segunda rodada de pisos legais

Data: 2026-11-18. Auditor: `independent-auditor` (somente leitura; sem participação no trabalho).
Transcrição condensada; vereditos e achados são do auditor. Objeto: `legal_floors_v0.2.yaml`,
`docs/phase-4/07_PISOS_LEGAIS_V02.md`, `rubrics_v0.6.yaml`, `pilot_v0.12.yaml`,
`registry/sources/cycle4_sources.yaml` e `exports/ciclo4_v012/` contra a v0.11 publicada.

## 1. Vereditos

| # | Item | Veredito |
|---|---|---|
| 1 | rubrics_v0.6 × v0.5 | **Confere.** Só mudam versão, arquivo de pisos, contagem e 7 linhas de `legal_floor_status`; 42 células batem com legal_floors_v0.2; contagem 27/9/6 |
| 2 | pilot_v0.12 × v0.11 e saídas | **Confere.** Notas, níveis, posições, empates e rankings idênticos nos 37 CSVs; reexecução reproduz a candidata |
| 3 | 16 citações | **Existem** no arquivo e na página indicados. Nenhuma das 16 células é obrigação de ter ou fazer, inclusive nos casos de fronteira. Ressalvas: V12-02 e V12-03 |
| 4 | 6 células sem verificação | **Correto manter** com os arquivos da rodada; o Corporations Act permite promover o G27 da Austrália |
| 5 | Marcas e cenários C21/C21b | **Coerente** |
| 6 | Vigência | **Declarada só em parte** (V12-05, V12-02) |
| 7 | validate e pytest | validate OK; pytest com **1 falha** introduzida pelas entradas novas do registry (V12-01) |

## 2. Achados

| # | Severidade | Achado | Tratamento |
|---|---|---|---|
| V12-01 | Importante | Seis pares de entradas do registry com a mesma URL; um teste falha | Entradas fundidas ou unificadas por órgão emissor; teste passa (525 passed, 1 xfailed) |
| V12-02 | Importante | O piso de remuneração do Reino Unido citava o Schedule 8 na redação original de 2008, substituída depois | Rebaixado a não verificado no legal_floors_v0.3; confirmado no v0.4 com a redação revista entregue pelo usuário (leitura do architect, sem segunda leitura) |
| V12-03 | Importante | "Confirmado" aplicado onde só a classe do piso foi conferida (meta climática EUA e Reino Unido; remuneração Reino Unido) | Semântica mantida (afirmação inteira). EUA: confirmado com a proposta de revogação da SEC (33-11421: "the Final Rules have never gone into effect"). Reino Unido: confirmado com a orientação UKLR 6.6 sobre planos de transição |
| V12-04 | Menor | Textos narrativos das rubricas ainda dizem "não verificado" | Não reescritos; aviso no cabeçalho de rubrics_v0.7 |
| V12-05 | Menor | Vigência do UK Corporate Governance Code 2024 (só exercícios a partir de 2025) não declarada | Código de 2018 recebido e lido; vigência por exercício registrada |
| V12-06 | Menor | Citação da regra climática dos EUA tirada do preâmbulo | Recitada |
| V12-07 | Menor | Caso de fronteira G39 Brasil: não é obrigação legal, mas a justificativa precisava ficar registrada | Registrada no cabeçalho de rubrics_v0.7 |
| V12-08 | Menor | Proveniência das entradas do registry (data de acesso a site não acessado) | Corrigida: arquivo entregue pelo usuário, origem do download não registrada |

## 3. Corporations Act australiano (acréscimo)

O auditor conferiu a seção 300A (compilação nº 95, 1/7/2019, volume 2, p.88-89 do PDF) e
**concordou** com a leitura: obriga a divulgar a política de remuneração e, havendo condição de
desempenho, o resumo dela e a razão da escolha; não obriga a ter métrica ESG. A compilação não
traz o regime de relatório climático de 2024 nem resolve o treinamento em ética.

## 4. Veredito sobre a publicação

Quanto às notas, a v0.12 podia substituir a v0.11 (idênticas). Não foi publicada por causa da
falha de teste e das decisões pendentes sobre V12-02 e V12-03. As correções entraram na v0.13.

## 5. Não auditado

As páginas-imagem de `decreto.pdf`, `ser.pdf` e `transperency.pdf`; a autenticidade dos arquivos
contra as fontes oficiais; as 20 células não revistas; emendas à seção 300A posteriores a 2019;
os documentos das empresas (aplicabilidade por porte e segmento); **a v0.13 e o legal_floors_v0.4**
(em especial a leitura da redação revista do Schedule 8 e as recitações do agente de pesquisa).
