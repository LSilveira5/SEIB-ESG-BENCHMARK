# Auditoria independente — motor 0.13.0, fechamento das pendências menores

Data: 2026-11-19. Auditor: `independent-auditor` (somente leitura; sem participação no trabalho).
Transcrição condensada; vereditos, números e achados são do auditor; a coluna "Tratamento" é do architect.
Objeto: árvore de trabalho sobre o commit `eb7e6cd` (motor 0.13.0, `cfa_facts.yaml`, `gen_cfa_section.py`,
`gen_human_check.py`, saídas republicadas com `pilot_v0.14.yaml`, não editada).

## 1. Vereditos

| # | Item | Veredito |
|---|---|---|
| A | Notas e tabelas iguais às do motor 0.12.0 | **Confirmado.** Sete tabelas comparadas; uma única célula difere: `sensitivity_v03`, C33, Smart Fit, 2025, E, confiança de "alto" para "médio". Reproduzido com duas execuções em memória (regra antiga e nova). Tabelas oficiais idênticas às de `_v0.13` |
| B | Contrafactual igual; sem dependência do prefixo "CF" | **Confirmado** |
| C | Regra de manter a classe de ressalva no cenário | **Confirmado com ressalva** (V16-02). A classe de suporte só alimenta a confiança; nota, nível e posição não dependem dela |
| D | `override_report` | **Não confirmado** na primeira leitura (V16-01, V16-03); corrigido depois |
| E | `cfa_facts.yaml` e texto do CFA | **Confirmado com ressalva** (V16-06). Fatos conferem com o repositório; texto gerado igual ao anterior fora a linha de versão |
| F | Linhagem na lista de conferência | **Confirmado com ressalva** (V16-04, V16-05). Três células conferidas à mão contra o Parquet; 133 + 29 = 162 trechos; 80 + 20 = 100 prioritários |
| G | Regras do projeto | **Confirmado.** Nada de `data/` versionado; último commit de Silver 2026-11-18T18:43:34Z; configuração não editada; sem valuation |
| H | Suíte | **Confirmado.** 571 passed, 1 xfailed na data da auditoria; lacunas em V16-07 |
| I | `--dry-run --export-dir` não toca o Gold oficial | **Confirmado com ressalva** (V16-08). Executado: sha256 do Gold 0.14.0 igual antes e depois |

## 2. Achados e tratamento (nenhum crítico)

| # | Severidade | Achado | Tratamento |
|---|---|---|---|
| V16-01 | Importante | O aviso de valor alternativo sem célula ficava só no contexto do método e não chegava a `result.warnings` nem ao manifest; a asserção do teste passava sempre | Corrigido: o motor copia os avisos de cenário depois da sensibilidade. Teste novo com dois valores órfãos injetados confere `result.warnings` e o manifest gravado |
| V16-02 | Menor | A queda de confiança de C33 vem da regra, não do dado: a ressalva mantida perde a marca de posição robusta, embora o valor alternativo seja 4º de 4 nos dois extremos. A regra apagava a marca de extração por IA | Regra mantida, por ser conservadora; o efeito está declarado como efeito da regra no registro de decisões §13. A marca de extração por IA passou a ser mantida |
| V16-03 | Menor | "applied" significava só "existe célula utilizável"; cenário declarado e fora da lista era ignorado em silêncio | O registro passou a trazer `cell_found`, `in_scope` (entidade e exercício pontuados) e `applied` (os dois). Aviso para valor fora do escopo e para cenário declarado e não executado |
| V16-04 | Menor | A célula da SATS saía como "sem insumo", mas o insumo existe e já estava listado; o que falta é o trecho da declaração de independência | O gerador separa os dois casos e diz que a leitura não tem trecho de evidência na base. Registrar essa evidência fica **pendente** (exige coleta) |
| V16-05 | Menor | Leitura da linhagem: falha silenciosa sem Silver; uma evidência por versão; estado por qualquer evento "confirmed"; folha substituída sem marca | O gerador para sem Silver (ou `--sem-silver`); conta as demais evidências da versão; usa o último evento. Marca de folha substituída **pendente** |
| V16-06 | Menor | Sobram fatos fixos no gerador do CFA (posições ordinais e frases como "13 indicators"); `recorded_in` das emissões apontava para o lugar errado; contagens do conselho e sha da configuração não cruzados | `recorded_in` corrigido; o gerador confere 4 de 9 e 1 de 9 contra o cenário C34 e o sha256 da configuração contra o manifest. Posições ordinais fixas no texto: **pendente**; conferidas pelo auditor e corretas hoje |
| V16-07 | Menor | Lacunas nos testes novos | Testes novos: mecanismo da marca de posição robusta; confiança "médio" de C33; chave do manifest; entidade e exercício errados. Sem teste para os dois geradores: **pendente** |
| V16-08 | Menor | `--dry-run` grava em `data/gold/*/dry-run/<versão>`; com `--data-dir` grava no Gold daquela raiz; Gold 0.15.0 órfão em `data/gold` | Comportamento documentado no relatório final, seção 9. A pasta 0.15.0 não foi apagada (dados não se apagam sem backup e pedido); registrada como saída de teste não adotado |

Observações do auditor que não são achados: o Escopo 2 aparece como 5.634,25 no relatório e como 5.634,26 no
Registro Público (arredondamento, sem efeito); o Gold é indexado pela versão da configuração, então a
republicação sobrescreveu `data/gold/*/0.14.0`, que tinha a saída do motor 0.11.0; `cfa_facts.yaml` guardava
dado de provedor comercial de fonte secundária cujos termos não foram lidos (arquivo retirado da cópia pública).

## 3. Não auditado

Os documentos 03, 04 e 10 e as duas auditorias anteriores quanto a estas pendências; a regra B3 v0.4 (auditada
na v0.15); ADR-0011 e a coleta de estrutura acionária; os fatos nos documentos primários (conferidos contra o
registro do repositório, não contra a fonte); **as correções feitas depois desta auditoria**.
