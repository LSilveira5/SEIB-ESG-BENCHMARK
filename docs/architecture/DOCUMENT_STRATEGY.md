# Estratégia documental (Document Intelligence)

Status: proposta do agente `document-intelligence`, 2026-11-16. Nenhuma ferramenta foi
instalada e nenhum documento foi baixado ou processado. Decisões de licença e de
dependências dependem do `architect`/usuário (CLAUDE.md, regras 8 e 10).

Legenda das afirmações: **[V]** verificada na documentação/API consultada em 2026-11-16
(link); **[NV]** não verificada (hipótese ou conhecimento geral; exige teste).

Fontes consultadas (todas em 2026-11-16): APIs do GitHub
(`https://api.github.com/repos/<owner>/<repo>` e `/releases/latest`), READMEs e arquivos
de licença em `raw.githubusercontent.com`, metadados de modelos em
`https://huggingface.co/api/models/<id>`. O detalhe por ferramenta está em
`registry/repositories/document_processing.yaml`.

## (a) Comparação das seis ferramentas

### Licença e execução

| Ferramenta | Licença do código | Modelos/pesos | Execução 100% local |
|---|---|---|---|
| Docling | MIT [V] ([API](https://api.github.com/repos/docling-project/docling)) | Licenças próprias por modelo [V] ([README](https://raw.githubusercontent.com/docling-project/docling/main/README.md)); verificados apache-2.0 (layout-heron, granite-docling) e cdla-permissive-2.0/apache-2.0 (docling-models) [V] ([HF](https://huggingface.co/api/models/docling-project/docling-models)); OCR opcional não auditado [NV] | Sim, inclusive air-gapped [V] (README) |
| PyMuPDF | AGPL-3.0 [V] ([API](https://api.github.com/repos/pymupdf/PyMuPDF)); licença comercial da Artifex existe [V] ([README](https://raw.githubusercontent.com/pymupdf/PyMuPDF/main/README.md)) | Sem modelos de ML no núcleo [NV] | Sim, sem telemetria [V] (README) |
| Camelot | MIT [V] ([API](https://api.github.com/repos/camelot-dev/camelot)) | Extras opcionais `[ml,ocr]` com modelos, licença não auditada [NV] | Sim [NV: README não afirma explicitamente; é biblioteca local] |
| Marker | Código Apache-2.0 [V]; **pesos sob AI Pubs Open RAIL-M modificada** [V] ([README](https://raw.githubusercontent.com/datalab-to/marker/master/README.md), [MODEL_LICENSE](https://raw.githubusercontent.com/datalab-to/marker/master/MODEL_LICENSE)) | Restrição: entidade com receita bruta > US$5M ou funding > US$5M não pode usar, salvo uso pessoal/pesquisa [V] (MODEL_LICENSE); demais usos comerciais via plano pago da Datalab [V] (README) | Sim; modos balanced/vllm sobem servidor de inferência local [V] (README) |
| Unstructured | Apache-2.0 [V] ([API](https://api.github.com/repos/Unstructured-IO/unstructured)) | Licença dos modelos de layout (hi_res) não auditada [NV] | Biblioteca local sim [V]; qualidade superior oferecida via API paga hospedada [V] ([README](https://raw.githubusercontent.com/Unstructured-IO/unstructured/main/README.md)) |
| pypdf | `NOASSERTION` na API; LICENSE em estilo BSD [V] ([LICENSE](https://raw.githubusercontent.com/py-pdf/pypdf/main/LICENSE)). Tratar como BSD-3-Clause é leitura do texto; confirmar formalmente [NV] | Nenhum | Sim, Python puro [V] ([README](https://raw.githubusercontent.com/py-pdf/pypdf/main/README.md)) |

Observação sobre Marker: o enquadramento do usuário/organização na regra de US$5M não foi
avaliado; este documento não é parecer jurídico.

### Dependências pesadas

| Ferramenta | Dependências relevantes |
|---|---|
| Docling | Download de modelos de layout/tabelas; OCR e VLMs opcionais [V] (README); necessidade e ganho de GPU não medidos [NV] |
| PyMuPDF | OCR usa Tesseract e dados `tessdata`; descoberta pode invocar o executável `tesseract` [V] (README) |
| Camelot | Padrão: backend pdfium empacotado, sem dependências de sistema; ghostscript/poppler opcionais [V] ([README](https://raw.githubusercontent.com/camelot-dev/camelot/master/README.md)); `[ml]` usa Table Transformer [V] |
| Marker | PyTorch; modos de maior qualidade exigem GPU e servidor (vLLM/llama.cpp); modo `fast` roda em CPU com pesos ONNX leves [V] (README) |
| Unstructured | `poppler-utils` e `tesseract-ocr` para PDFs [V] (README) |
| pypdf | Nenhuma (extras só para criptografia AES) [V] (README) |

### Capacidades

| Ferramenta | Tabelas | OCR | Coordenadas/página na saída | Português |
|---|---|---|---|---|
| Docling | Estrutura de tabelas [V] (README) | Sim, vários motores [V] | Layout e ordem de leitura [V]; bbox por elemento é esperado mas não confirmado na documentação lida [NV] | [NV] |
| PyMuPDF | `page.find_tables()` [V] (README) | Tesseract, mais de 100 idiomas [V] | Coordenadas de texto por página: capacidade conhecida da API, não verificada na página lida [NV] | OCR com pacote de idioma `por` plausível [NV]; texto nativo independe de idioma [NV] |
| Camelot | Foco exclusivo em tabelas, 5 parsers [V] | Só via extra `[ocr]` com `flavor="ml"` [V] | Posição de células no PDF: esperada, não verificada [NV] | [NV] |
| Marker | Sim [V] (README, benchmark de tabelas) | Sim (VLM) [V] | Saída JSON/markdown [V]; bbox [NV] | Latin sem VLM na rota rápida; CJK/não-latim roteados ao VLM [V]; PT especificamente [NV] |
| Unstructured | Sim, em modo hi_res [NV] | Tesseract [V] | Metadados por elemento [NV] | Idiomas via `tesseract-lang` [V] |
| pypdf | Não [NV: README não cita tabelas] | Não [NV] | Texto por página; sem bbox de primeira classe [NV] | Texto nativo apenas [NV] |

### Adequação aos tipos de documento do SEIB (tudo [NV] até o teste de viabilidade)

- **Relatórios de sustentabilidade:** layout multicoluna, infográficos, tabelas de
  indicadores GRI/SASB, PDFs mistos. Favorecem extratores com análise de layout
  (Docling) e tabelas dedicadas.
- **DFP/ITR/FRE (CVM):** tabelas financeiras longas e numeradas; muitas vezes PDF
  com camada de texto; formatos estruturados oficiais podem existir e devem ser
  preferidos ao PDF (verificar no Source Registry antes de extrair de PDF).
- **10-K (SEC):** costuma estar em HTML/iXBRL; PDF é secundário. Extração de PDF é
  fallback, não rota principal [NV].
- Números em formato brasileiro (`1.234,56`) e negativos entre parênteses exigem
  normalização própria, independentemente da ferramenta.

## (b) Recomendação em camadas

Princípio: o extrator é intercambiável; o contrato de saída (seção c) é o que fica.

1. **Camada 0, triagem e metadados:** pypdf (permissiva, sem dependências). Conta
   páginas, detecta PDF sem camada de texto, lê metadados.
2. **Camada 1, extração de texto e layout padrão:** Docling (MIT; modelos a auditar).
   Entrega estrutura, tabelas e reading order com proveniência de página.
3. **Camada 2, tabelas difíceis:** Camelot (MIT) para tabelas com bordas e
   comparação cruzada com Docling; PyMuPDF `find_tables` só se a licença permitir.
4. **Camada 3, fallback para escaneados/layout ruim:** OCR via Docling (motor a
   escolher e auditar); Marker só após análise jurídica dos pesos.

Marcação de qualidade: a divergência entre duas camadas para o mesmo valor eleva o
item a revisão humana (seção c).

### Alternativas consideradas e impacto de licença

O repositório hoje **não tem licença definida** (afirmação do delegante; não conferida
neste trabalho). Sem licença, o código é por padrão "todos os direitos reservados", e
a escolha futura de licença do projeto fica condicionada às dependências.

| Escolha | Impacto |
|---|---|
| pypdf, Docling, Camelot, Unstructured (BSD/MIT/Apache) | Compatíveis com qualquer licença futura do projeto, inclusive proprietária. Exige conferir licenças dos modelos baixados |
| PyMuPDF (AGPL-3.0) | Se o projeto virar serviço de rede ou for distribuído, obrigação de oferecer o código-fonte sob AGPL; forçaria licença compatível ou compra de licença comercial. Uso apenas local e privado tem risco menor, mas é conclusão jurídica **não verificada** |
| Marker (pesos com limite US$5M) | Código livre, mas pesos restringem uso comercial por porte da organização; risco que depende do usuário |
| Unstructured | Código livre; o ganho de qualidade anunciado exige API paga hospedada, o que enviaria documentos a terceiros (conflito com local-first) |

Recomendação: começar por pypdf + Docling + Camelot; evitar PyMuPDF e Marker até
decisão explícita do usuário sobre licença do projeto.

## (c) Preservação de evidências

### Documento original

- Armazenar o original **imutável** (somente leitura) em `data/raw/` (não versionado,
  conforme CLAUDE.md), com hash SHA-256 do arquivo no nome ou em registro associado.
- Nunca sobrescrever: um novo download com hash diferente cria **nova versão**, não
  substitui a anterior.

### Registro de origem (`document_record`, proposta de campos)

| Campo | Conteúdo |
|---|---|
| `document_id` | Identificador interno estável |
| `sha256` | Hash do arquivo original |
| `source_id` | Fonte no Source Registry |
| `source_url` | URL exata de coleta |
| `collected_at` | Data/hora da coleta |
| `issuer` | Emissor (entidade legal, não só ticker; regra 6) |
| `document_type` | Relatório de sustentabilidade, DFP, ITR, FRE, 10-K etc. |
| `period` | Período de referência (ex.: exercício 2024) |
| `published_at` | Data de publicação, se informada |
| `supersedes` | `document_id` anterior em caso de reapresentação |
| `pages` | Número de páginas e se há camada de texto |

### Localização de cada valor extraído (`evidence_locator`)

`document_id` + `page` (1-based) + `table_id` e `row`/`col` quando tabela +
`bbox` (x0, y0, x1, y1 e unidade/origem) quando a ferramenta fornecer + `snippet`
(trecho literal) + `extractor` (nome, versão, parâmetros) + `extracted_at`. Se a
ferramenta não produz bbox, o campo fica nulo e o motivo é registrado; não se inventa
localização.

### Natureza do dado

- `reported`: valor publicado no documento, transcrito com localização.
- `ai_extracted`: valor produzido por extração automática ou LLM, **pendente de
  verificação**. Nunca promovido automaticamente (regra 5 do CLAUDE.md).
- `calculated`/`estimated`: separados, nunca gravados no mesmo campo.
- Valor ausente é ausente (`null` + motivo), nunca inferido. Ausência de divulgação não
  é desempenho ruim (regra 7).

### Fluxo de verificação humana

1. Extração gera registros `ai_extracted` com localização e sinais de qualidade (OCR,
   divergência entre extratores, soma de linhas não confere, unidade ambígua).
2. Fila de revisão ordena por materialidade e sinais de risco.
3. Revisor abre página/bbox do original, confere valor, unidade e período; registra
   `verified_by`, `verified_at`, decisão (confirmado, corrigido, rejeitado).
4. Apenas após registro de verificação o valor passa a `reported`+verificado; a
   correção preserva o valor original extraído para auditoria.

Verificações automáticas de apoio (não substituem a humana): soma de subtotais,
equação patrimonial, consistência de unidade (milhares/milhões), número de casas
decimais, sinal.

### Reapresentações e inconsistências

- Reapresentação (ex.: DFP retificada): novo documento com `supersedes`; valores antigos
  permanecem consultáveis com validade temporal; consultas padrão usam a versão vigente,
  mas o histórico é exibido.
- Inconsistência entre documentos (relatório de sustentabilidade vs. DFP/FRE, ou ano
  seguinte vs. ano anterior): registrada como achado `conflict` ligando ambas as
  evidências, sem escolher vencedor automaticamente; escalonada ao `architect`
  (agent file: valores conflitantes). Diferenças de definição ou de escopo/perímetro
  são hipóteses a documentar, não correções.

## (d) Plano de teste de viabilidade (executar somente quando autorizado)

Não executar agora; não baixar nem instalar nada sem autorização.

**Instalação isolada:** ambiente separado do projeto (sem alterar `pyproject.toml`
até decisão); versões fixadas e registradas.

**Corpus (público; a definir e confirmar a permissão de uso no Source Registry):**

1. Relatório de sustentabilidade/anual da Smart Fit (PDF), 1-2 exercícios.
2. DFP e ITR da Smart Fit publicados na CVM (PDF, se disponível; caso contrário,
   registrar que a fonte oficial é estruturada).
3. FRE da Smart Fit (seções de governança e remuneração).
4. Relatório de sustentabilidade de uma empresa comparável (outro setor/idioma) para
   diversidade de layout.
5. Um 10-K de empresa listada nos EUA (apenas como controle em inglês).
6. Um PDF escaneado ou degradado (público) para estressar OCR.

Mínimo de 8 a 10 documentos, 60 a 100 páginas anotadas.

**Gabarito:** conjunto de 40 a 60 valores (tabelas e texto) transcritos manualmente
por humano, com página/tabela, sem usar a saída das ferramentas.

**Métricas:**

- Acurácia de valor (match exato após normalização numérica pt-BR), por ferramenta e
  por tipo de documento.
- Recall de tabelas (detectadas / existentes) e acurácia de estrutura (linhas/colunas).
- Correção de página e, quando existir, de bbox (IoU em amostra).
- Taxa de erro de OCR (caracteres/números) nos escaneados.
- Preservação de acentos e de formatação de números brasileiros.
- Tempo por página, memória, necessidade de GPU, tamanho de downloads de modelos.
- Licença efetiva de cada modelo baixado (registrar em registry).
- Reprodutibilidade (mesma saída em duas execuções).

**Critérios de decisão (propostos):** camada padrão deve atingir acurácia de valor
numérico igual ou superior a um limiar a definir com o usuário (sugestão inicial:
95% em tabelas de PDFs digitais) e preservar página para 100% dos valores.

## (e) Limitações e questões em aberto

Limitações:

- Nenhuma ferramenta foi executada; toda adequação a português e a PDFs reais é [NV].
- Licenças de modelos foram verificadas apenas parcialmente (Docling: três modelos;
  Camelot `[ml]`, Unstructured hi_res e OCR opcionais: não auditados).
- A licença do repositório e os requisitos legais de uso comercial não foram avaliados;
  não é parecer jurídico.
- Permissão para armazenar/redistribuir cada documento público depende dos termos da
  fonte (Source Registry); extrair trechos não equivale a redistribuí-los.
- Formatos estruturados oficiais (dados abertos da CVM, XBRL/iXBRL da SEC) podem ser
  mais confiáveis que PDF; escopo desta estratégia é o PDF.

Questões em aberto (decisão do `architect`/usuário):

1. Qual será a licença do repositório? Define se PyMuPDF e Marker são viáveis.
2. A organização se enquadra no limite de US$5M do MODEL_LICENSE do Marker?
3. GPU está disponível/aceitável como dependência local?
4. Autoriza o teste de viabilidade (download de documentos e instalação isolada)?
5. Limiar de acurácia aceitável e política de revisão humana (quem revisa, qual amostra).
6. Esquema de armazenamento de `document_record`/`evidence_locator`: ADR e coordenação
   com o `data-engineer` (contrato de dados, fora do meu domínio).
7. Preferir fontes estruturadas (CVM/SEC) ao PDF quando existirem?
