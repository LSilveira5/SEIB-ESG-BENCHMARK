# Revisão independente das correções pós-auditoria

- **Data:** 2026-11-16 · **Agente:** `independent-auditor` (modelo `opus`), somente leitura
- **Objeto:** as correções que o Architect aplicou depois da auditoria das Fases 0 e 1
  ([`../audits/2026-11-16-fases-0-1.md`](../audits/2026-11-16-fases-0-1.md)) e das
  revisões de engenharia e de QA. Estado congelado no commit `bfd1f39`.
- **Resultado:** nenhum achado crítico; **4 importantes** e 7 menores.
- **Nenhum achado foi corrigido.** A coluna "Proposta" é um lote de correções que
  aguarda aprovação — ver o fim deste documento para o motivo.

## Limitação de método declarada pelo auditor

As correções não estão isoladas no histórico: o estado anterior a elas nunca foi
commitado, e os arquivos de catálogo e de teste só aparecem no git já corrigidos. O
auditor avaliou o **estado final**; a comparação "antes e depois" depende do relato do
próprio Architect, exceto em `src/` e em `registry/README.md`, onde há diferença real
entre os dois commits.

## Achados

| # | Sev. | Achado | Local | Proposta | Responsável |
|---|---|---|---|---|---|
| 1 | Importante | `G-BOARD` e `G-OWNERSHIP` × `smartfit-ri` continuam confirmadas com a mesma base que fez `G-ETHICS` ser rebaixada: um rótulo de menu, com "conteúdo não inspecionado". Critério aplicado de forma desigual. O auditor reabriu a página: há só os links, sem nomes nem percentuais | `registry/coverage/corporate_financial.yaml` | Rebaixar as duas para `potential`, **ou** abrir as subpáginas de governança e registrá-las como evidência | `research` |
| 2 | Importante | A entrada nova do relatório de sustentabilidade deixou textos antigos contraditórios: outras entradas e relações ainda dizem "relatório não localizado" e "inventário de GEE não verificado"; as lacunas `E-WASTE` e `S-TRAINING` apontam para a fonte errada | `corporate_financial.yaml` (fonte e cobertura), `consolidation_gaps.yaml` | Atualizar os textos; avaliar migrar as lacunas para a fonte nova | `research` |
| 3 | Importante | Fator de emissão do SIN: só a redistribuição virou `unknown`; o armazenamento continua permitido com base no **mesmo** rodapé julgado insuficiente. A fonte é de prioridade máxima e o valor atual passa no portão de coleta | `registry/sources/geospatial_climate.yaml` | `storage_permission: unknown` até localizar termos do arquivo | `geospatial-climate` |
| 4 | Importante | O autor das correções **mudou regras de contrato e acrescentou conteúdo substantivo em domínio alheio, sem revisão**: o parágrafo de "escopo de contexto" que sustenta 2 das 5 relações confirmadas; a alternativa `unverified` na regra 2, alterada junto com a asserção do teste; e uma entrada nova de prioridade máxima, que não é "correção mecânica" | `registry/README.md`, `tests/test_qa_registry_rules.py`, `corporate_financial.yaml` | Submeter as mudanças de regra ao usuário (D-13); fazer o `research` revisar a entrada nova | `architect` |
| 5 | Menor | A entrada nova afirma "primeiro relatório" em 2023; a página não diz isso (o "primeiro" refere-se à asseguração de 2024). `S-WORKFORCE` como `potential` apoia-se em "costumam trazer", o que é hipótese | `smartfit-relatorio-sustentabilidade`; `consolidation_gaps.yaml` | "Relatórios ao menos desde 2023"; `S-WORKFORCE` → `under_investigation` | `research` |
| 6 | Menor | GHG Protocol (norma corporativa): o campo de notas ainda fala em armazenamento proibido, mas o campo passou a `unknown` | `registry/sources/esg_frameworks.yaml` | Reescrever a nota | `esg-specialist` |
| 7 | Menor | WRI Aqueduct: as permissões viraram `unknown`, mas a abertura e a licença dos dados ainda afirmam "sem restrição" a partir de um redistribuidor | `geospatial_climate.yaml` | `data_openness: unknown` ou explicitar que é hipótese de fonte secundária | `geospatial-climate` |
| 8 | Menor | A checagem "verificado × desconhecido em texto livre" só reconhece três palavras exatas; duas entradas verificadas dizem "histórico não verificado" | `src/seib/registry/models.py`; `sec-edgar-apis`, `osmnx` | Decidir se rebaixa as entradas; ampliar a detecção ou corrigi-las | `testing-qa`, `research` |
| 9 | Menor | Lacunas nas validações novas: a regra de data aceita datas impossíveis e exige só uma; evidência posterior à verificação não é validada nas relações de cobertura; o teste de `--gaps` cobre um filtro de três | `models.py`, `loader.py`, testes | Validar a data de fato; estender a regra às relações; parametrizar o teste | `data-engineer`, `testing-qa` |
| 10 | Menor | A asserção alterada só proíbe "verificado com campo desconhecido"; não verifica quando `unverified` é legítimo. O auditor considera o teste coerente com a regra nova e **não** enfraquecido indevidamente, mas a regra nova ficou sem cobertura | `tests/test_qa_registry_rules.py` | Acrescentar o teste "não verificado ⇒ toda evidência registra falha" | `testing-qa` |
| 11 | Menor | Três relações rebaixadas não dizem o motivo (universo de comparação indefinido); o texto da D-13 diz que 13 relações foram rebaixadas "por isso", quando só 8 o foram por falta de dado da companhia | `coverage/corporate_financial.yaml`; `LIMITATIONS_AND_PENDING_DECISIONS.md` | Acrescentar "aguarda D-04"; corrigir a frase | `research`, `architect` |

## Verificado sem problema

- Os números dos documentos conferem com a execução (testes, contagens do catálogo,
  5 de 133 relações confirmadas, 85 de 105 entradas não plenamente verificadas).
- O estado dos oito ADRs bate com o índice.
- As regras de congelamento antes de auditoria e de "somente leitura é literal" estão
  no protocolo.
- `reclame-aqui` como não verificada está coerente.
- As entradas de Escopo 2 e Escopo 3 do GHG Protocol estão coerentes.
- As quatro marcas de falha esperada removidas viraram testes que passam; a que resta
  está bem justificada (140 pares sem relação, de 270 declarados).

## Não auditado

Política de escalonamento, registro de desempenho, documentos de arquitetura e de
metodologia, e as subpáginas de governança da Smart Fit.

## Observações do auditor sobre o próprio processo

- Nesta execução ele dispunha de todas as ferramentas de escrita (edição de arquivos e
  shell), porque rodou como agente genérico instruído a ler o papel; a restrição do
  arquivo do agente **não foi aplicada**. Não as usou.
- Leitura de páginas passa por um modelo auxiliar de resumo.
- Auditor e autores são da mesma família de modelos.

## Por que nada foi corrigido agora

O achado 4 é sobre o próprio padrão de trabalho: correções feitas pelo coordenador, em
arquivos de outros responsáveis, sem revisão. Corrigir os achados desta revisão da
mesma forma repetiria o problema. Além disso, a instrução desta fase proíbe alterar
relações de cobertura de modo que possa parecer ajuste de resultado, e reserva ao
usuário as mudanças de regra.

### Lote de correções proposto, para aprovação

| Lote | Conteúdo | Quem executa | Depende de |
|---|---|---|---|
| A — Catálogo | Achados 1, 2, 3, 5, 6, 7, 11 (parte de cobertura). Todas as alterações são neutras ou reduzem o que está afirmado; nenhuma aumenta o número de relações confirmadas | Especialistas donos de cada arquivo, por delegação nativa | Sua aprovação; sessão reiniciada |
| B — Código e testes | Achados 8, 9, 10 | `data-engineer` e `testing-qa` | Sua aprovação |
| C — Regras | Achado 4: cláusula de "escopo de contexto", regra de `unverified`, definição de confirmada | Usuário decide (D-13); Architect redige | Decisão sua |
| D — Documentos | Frase da D-13 (achado 11); atualizações do leia-me, da arquitetura e do roteiro listadas em [`01_STATE_AUDIT.md`](01_STATE_AUDIT.md) §6 | `architect` | Sua aprovação |

Efeito esperado do lote A na matriz: as relações confirmadas passariam de 5 para 3 (ou
permaneceriam 5, se as subpáginas de governança forem lidas e comprovarem o dado).
