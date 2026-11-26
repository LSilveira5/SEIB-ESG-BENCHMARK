# Revisão do contrato de dados v1 e decisões de implementação

- **Autor:** `data-engineer`, 2026-11-16. **Revisa:** [`01_DATA_CONTRACT_V1.md`](01_DATA_CONTRACT_V1.md).
- **Não altera** o formato de staging de [`02_COLLECTION_PROTOCOL.md`](02_COLLECTION_PROTOCOL.md):
  defeitos nele viram questões abertas e a ingestão é tolerante.
- **Código:** `src/seib/pipeline/` (CLI `seib-data`). Auditoria independente pendente.

## 1. Achados

Severidade: **alta** = risco de perda/corrupção ou de bloquear a ingestão; **média** =
ambiguidade que muda resultado; **baixa** = clareza.

| # | Sev. | Achado | Decisão na implementação |
|---|---|---|---|
| C-01 | alta | O protocolo manda registrar reapresentações "os dois valores", mas a ficha não tem `version_reason`; pelo contrato, valor divergente sem motivo falha. Toda reapresentação seria rejeitada. | Campo opcional `version_reason` aceito na ficha (fora do protocolo, não obrigatório). Sem ele, a linha vai para a quarentena com motivo `versao_divergente_sem_motivo`; nada daquela observação é gravado. |
| C-02 | alta | "Um arquivo por tabela + temporário e renomeação" não dá atomicidade entre tabelas (uma queda entre renomeações deixa Silver incoerente) e acrescentar exige reescrever o arquivo inteiro. | Silver em partes imutáveis `data/silver/<tabela>/part-<run_id>.parquet` (temporário + `os.replace`) e **log de commits** `_commits.jsonl` gravado por último (flush + fsync). Leitores só veem partes comprometidas; partes órfãs e linha de commit truncada são ignoradas. Trava de escritor único `_writer.lock` (O_EXCL). Chave primária repetida é recusada. |
| C-03 | média | "Mesma linha (mesmo conteúdo)" é ambíguo: o mesmo valor citado em outro documento é versão nova? | Não. `version_id`, `evidence_id` e `note_id` são UUID v5 determinísticos. Mesmo valor que a vigente, vindo de outro documento/local, só acrescenta evidência `corroborating`. Releitura idêntica não grava nada (nem commit). |
| C-04 | alta | `basis` é parte da chave, "controlado por indicador", mas só há uma lista global. Na 1ª ingestão real, 422 linhas usavam qualificadores (`incl_leases`, `current`, `attributable_to_parent`). | Aceito qualquer *slug* (`^[a-z0-9]+([_:-][a-z0-9]+)*$`). Fora de `post_ifrs16 … na` vira aviso `basis_fora_do_vocabulario` e alerta de comparabilidade na matriz. Bases distintas continuam observações distintas (nada se funde). |
| C-05 | média | O manifesto de documentos está em `data/manifests/documents.jsonl` no contrato e em `data/staging/<entidade>/documents*.jsonl` no protocolo. | Fonte = fichas de staging; manifesto consolidado na tabela Silver `document` (id = sha256). `data/manifests/` não é usado. Hash e tamanho conferidos pelo `local_path` a cada execução que referencia o documento; arquivo deve estar sob `data/` (raw ou restricted). |
| C-06 | média | Para `calculated` o contrato não diz `source_id`, `extraction_method` nem o motivo da nova versão quando um insumo é reapresentado. | `source_id` = fonte comum aos insumos (não há cálculo entre fontes no piloto); `extraction_method` nulo; `document_id` nulo; motivo novo `recalculation` (só para `calculated`). Insumos exatos em `transformation_input`. |
| C-07 | média | Classes A–E (metodologia §8) sem dado que permita A: a ficha não informa asseguração. | Regra do §4 abaixo. A só com `assurance_level` opcional no manifesto (fora do protocolo) — hoje nenhuma observação é A. |
| C-08 | média | O protocolo não diz onde vai o valor de `boolean`/`categorical`. | `boolean` exige `value_bool` (11 linhas rejeitadas); `categorical`/`text` copia `value_raw` verbatim para `value_text`, sem interpretar. |
| C-09 | baixa | Contrato admite `reported` com `manual_entry`/`ocr`; protocolo restringe `reported` a `structured_import`. | Implementada a regra do contrato (só proíbe `reported`+`ai_extraction` e exige `ai_extracted`⇔`ai_extraction`). Coletores não podem enviar `calculated`/`estimated`. |
| C-10 | média | Verificação: o contrato não impede autoverificação nem valida `corrected`. | Verificador ≠ extrator da versão (comparação de texto, fraca); `corrected` exige `resulting_version_id` da mesma observação que substitui a verificada. Verificar não cria versão nem muda natureza. |
| C-11 | média | Datas: fichas com `collected_at` no futuro (ex.: `17:30-03:00` gravado antes das 17:30). | Regra mantida (nada no futuro): rejeitadas. O resultado depende da hora da execução — os coletores devem registrar a hora real. |
| C-12 | baixa | Datetime com fuso no Polars exige base `tzdata`, ausente no Windows. | Timestamps armazenados em **UTC sem fuso** (convenção); entrada com fuso é convertida; sem fuso é tratada como UTC (aviso). |
| C-13 | baixa | Restrição só vinha do documento. | Nível = o mais restritivo entre documento e `storage_permission` da fonte (`unknown` → `internal`). Derivados herdam o mais restritivo dos insumos; `user-provided:` e arquivos em `data/restricted/` exigem `restricted`. Propagado até a matriz e a visão de valores. |
| C-14 | média | Matriz: "granularidade" e precedência entre notas não definidas. | Granularidade = perímetros disponíveis. Precedência: confirmed > indirect > potential > not_available > under_investigation. Nota sem `period_end` vale para todos os exercícios da entidade na matriz. |
| C-15 | baixa | "Exercício" não definido para FY fora do ano civil e para saldos. | Exercício = ano de `period_end` de `fiscal_year`/`instant` (Viva FY jun/2026 → 2026). `quarter`/`half_year`/`ltm` ficam fora da matriz anual. Mais de um `period_end` na célula gera alerta. |
| C-16 | baixa | `indicator_version` está na chave, mas não na ficha. | Preenchida pelo registry (`1.0.0`); se a ficha trouxer valor diferente, rejeita. |
| C-17 | baixa | Margem publicada só com `basis: as_reported` (protocolo) recusa margens "adjusted" publicadas. | Mantido conforme protocolo (8 linhas rejeitadas). |
| C-18 | média | Coletores criaram métricas fora do catálogo (`CTX-MEMBERS`, `CTX-SYSTEM-WIDE-SALES`, `FIN-DA`, `CTX-AUV`…) e arquivos `proposed_metrics*.jsonl`. | Rejeitadas como `indicador_desconhecido`; `proposed_metrics*` não é lido. Catálogo só muda por decisão. |
| C-19 | baixa | `entity_id` `sats` coincide com o ticker. | Mantido (id do protocolo, opaco); identidade nunca se resolve por ticker. |
| C-20 | média | A ingestão exige registry válido; coletores editam `registry/sources/peers_*.yaml` em paralelo. | Registry inválido aborta a ingestão antes de qualquer escrita. |

## 2. Conformidade com o contrato (resumo)

Mantidos: chave natural e UUID v5 (namespace fixo em `seib/pipeline/ids.py`); naturezas
imutáveis e separadas; versões somente-acréscimo com `supersedes_version_id`; dado ausente
não gera observação (rejeição `valor_ausente`); regras de integridade §6.1–6.9 (com C-04,
C-09); evidência obrigatória para não calculadas; normalização só de escala/unidade, sem
câmbio, com `transformation`/`transform_version` e sem criar versão; verificação em tabela
própria; Gold recriável. Pandera valida cada tabela antes do commit.

## 3. Rejeição e quarentena

Toda linha rejeitada vai para `data/quarantine/ingest_<run_id>.jsonl` (arquivo, linha,
motivos `codigo: detalhe`, linha bruta). Resumo e avisos em `data/reports/`. `--strict`
não grava nada se houver qualquer rejeição; `seib-data validate` simula sem gravar.

## 4. Classe de evidência (regra do piloto)

| Classe | Regra |
|---|---|
| A | B + documento com `assurance_level` audited/reasonable/limited no manifesto |
| B | documento da própria entidade (`issuer_entity_id` = `entity_id`), tipo formal (annual/sustainability report, financial statements, regulatory filing, proxy, structured dataset), evidência localizada |
| C | emissor diferente da entidade; ou emissor vazio com fonte de categoria institucional |
| D | natureza `estimated` |
| E | evidência não localizada, `ir_page`/`other`, emissor desconhecido |
| calculada | pior classe entre os insumos |

Asseguração em nível de documento não garante que cada número foi assegurado: o
`esg-specialist` deve revisar antes de usar A como peso.

## 5. Decisões do `architect` (2026-11-16) aplicadas na ingestão

Prevalecem sobre a tabela do §1 onde divergirem (C-01, C-04, C-11, C-12, C-18).

| # | Decisão | Implementação |
|---|---|---|
| D-1 | `basis` é texto livre normalizado | minúsculas e sem espaços nas pontas; vazio é rejeitado; fora do vocabulário recomendado → aviso `basis_fora_do_vocabulario` + alerta `nonstandard basis` na matriz. Bases distintas continuam observações distintas. |
| D-2 | Futuro se compara por DIA | dia de `collected_at` como escrito (no fuso declarado) contra o dia corrente em UTC+14; vale para documento, observação e nota; `period_end` idem. O instante original é preservado (convertido para UTC sem perda). |
| D-3a | `version_reason` da ficha é usado | reapresentação explícita entra no relatório de reapresentações (`inferred: false`). |
| D-3b | Divergência entre documentos diferentes sem motivo | documento com `published_at` maior → nova versão `restatement` (inferida), a anterior preservada. As linhas de cada observação são processadas em ordem de publicação. Se o documento mais antigo chega depois do mais novo já gravado (execução anterior), a linha vai para a quarentena (`reapresentacao_documento_anterior`) e para o relatório — não se insere versão no meio da cadeia. |
| D-3c | Conflito no mesmo documento (ou datas iguais/desconhecidas) | ambas preservadas: a segunda vira versão `conflicting_value`; linha na tabela `conflict` (`same_document` ou `different_documents_same_or_unknown_date`); versões em conflito saem da visão de valores e do cálculo; a matriz mostra o alerta `value conflict`. Conflito se resolve com nova versão justificada ou verificação. |
| D-4 | Catálogo ampliado | `FIN-DA`, `CTX-VISIT-FREQUENCY`, `CTX-GHG-INTENSITY-PER-CLUB`, `CTX-AUDITOR`, 10 `CTX-REM-*`, e (contexto, não pontuáveis) `CTX-SYSTEM-WIDE-SALES`, `CTX-AUV`, `CTX-SAME-STORE-SALES-GROWTH`, `CTX-BOARD-SIZE`, `CTX-NATIONAL-EMPLOYEES`. `proposed_metrics*.jsonl` é lido como observação. `CTX-SYSTEM-SALES` não foi usado por nenhum coletor. Outros IDs desconhecidos → quarentena. |
| D-5 | Localização | `document_id` nulo em nota é válido; `page` nulo é válido com `section` ou `table_ref`. |
| D-6 | tzdata | eliminada a necessidade (C-12); nenhuma dependência nova. |
| D-7 | Diretórios `_*` em staging | ignorados (ex.: `_controversies`). |

Cálculo: a regra de razão aceita `denominator_period: instant_at_period_end` (denominador
`instant` no fim do período, com alerta "not period average") e `require_same_unit: false`
para intensidades. Nenhuma regra de E02/E16/E22/E30/G01/G09/S08/G03 foi cadastrada: a escolha
de denominador (média × fim de período), a soma de escopos em E16 e os IDs de contagem dependem
de decisão metodológica.

## 6. Questões abertas

1. Incluir `version_reason` (opcional) no protocolo de coleta.
2. Vocabulário recomendado de `basis` por indicador, ou campo `component` separado da base.
3. Campos de valor para `boolean`/`categorical` no protocolo (C-08).
4. IDs ainda desconhecidos: `CTX-MEMBERS` (planet-fitness) e `ESG-REPORTS-2021-2025`
   (nota de planet-fitness).
5. Política para `reported` com `manual_entry`/`ocr` (C-09).
6. Quem marca `assurance_level` e com que evidência (C-07).
7. Backup de `data/staging/` e `data/silver/` (risco D-05/D-06 continua aberto).
8. Cálculo entre fontes diferentes e reconciliação de `conflict` entre fontes seguem fora do piloto.
