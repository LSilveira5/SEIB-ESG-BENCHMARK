# Protocolo de coleta do piloto

Vale para todo agente que coleta dados no ciclo 1. Complementa
[`01_DATA_CONTRACT_V1.md`](01_DATA_CONTRACT_V1.md) e o
[`AGENT_PROTOCOL.md`](../agents/AGENT_PROTOCOL.md).

## 1. Universo e identificadores de entidade

| `entity_id` | Empresa | Papel |
|---|---|---|
| `smartfit` | Smart Fit (Smartfit Escola de Ginástica e Dança S.A.) | focal |
| `basic-fit` | Basic-Fit N.V. | par principal |
| `planet-fitness` | Planet Fitness, Inc. | par principal |
| `the-gym-group` | The Gym Group plc | par principal |
| `sats` | SATS ASA | par principal |
| `viva-leisure` | Viva Leisure Limited | par complementar |
| `life-time` | Life Time Group Holdings, Inc. | referência complementar (modelo premium) |

Fatos já levantados: [`../phase-1.5/COMPARISON_UNIVERSE_FACTS.md`](../phase-1.5/COMPARISON_UNIVERSE_FACTS.md).
Comparabilidade não é presumida.

## 2. O que coletar (ordem de prioridade)

Exercícios: os **três a cinco últimos efetivamente disponíveis**, respeitando o
exercício fiscal de cada empresa. Se o tempo for curto, cobrir bem os dois mais
recentes vale mais do que cobrir mal cinco.

1. **Financeiro e contexto** — identificadores próprios, fora dos 120:

| ID | Métrica | Observação |
|---|---|---|
| `FIN-REVENUE` | Receita líquida | |
| `FIN-EBITDA` | EBITDA | registrar em `basis`: `as_reported`, `adjusted`, `pre_ifrs16`, `post_ifrs16` |
| `FIN-EBIT` | Resultado operacional (EBIT) | |
| `FIN-NET-INCOME` | Lucro líquido | dizer nas notas se é atribuível aos controladores |
| `FIN-PRETAX-INCOME` | Lucro antes dos impostos | insumo de ROIC |
| `FIN-INCOME-TAX` | Imposto de renda | insumo de ROIC |
| `FIN-CAPEX` | Investimentos (CAPEX) | dizer se inclui aquisições |
| `FIN-NET-DEBT` | Dívida líquida, **como reportada** | `basis` informa se inclui arrendamentos |
| `FIN-GROSS-DEBT` | Dívida bruta (empréstimos e financiamentos) | |
| `FIN-CASH` | Caixa e equivalentes (e aplicações, se a empresa os soma) | |
| `FIN-LEASE-LIABILITIES` | Passivo de arrendamento | |
| `FIN-TOTAL-EQUITY` | Patrimônio líquido | |
| `CTX-CLUBS-TOTAL` | Unidades no fim do período | |
| `CTX-CLUBS-OWNED` / `CTX-CLUBS-FRANCHISED` | Unidades próprias / franqueadas | |
| `CTX-FLOOR-AREA` | Área total | se divulgada |
| `CTX-VISITS` | Visitas no período | se divulgadas |

   Margem EBITDA e ROIC **não são coletados**: são calculados pela plataforma. Só
   registre uma margem se a empresa a publicar, como observação própria com
   `basis: as_reported` em `FIN-EBITDA-MARGIN`.

2. **ESG — os 120 indicadores** de
   [`registry/indicators/original/SEIB_Data_Dictionary_v1.0.csv`](../../registry/indicators/original/SEIB_Data_Dictionary_v1.0.csv).
   Use o ID original (E01–E40, S01–S40, G01–G40). Prioridade do piloto:
   - E: E01, E05, E11, E12, E13, E14, E18, E19, E21, E29, E31 (e intensidades que a
     própria empresa publique: E02–E04, E15, E16, E22–E24).
   - S: S01, S02, S03, S07, S08, S10, S15, S16, S17, S25, S30, S35, S36 (e demais que
     aparecerem).
   - G: G01, G02, G03, G04, G05, G07, G08, G09, G10, G19, G21, G22, G24, G26, G27, G39.
   - Qualquer outro dos 120 encontrado no mesmo documento **deve** ser registrado.

   Indicador qualitativo (existência de comitê, separação CEO/chair, asseguração):
   `value_type: boolean` ou `categorical`, com o trecho que o comprova. **Não atribua
   nota**; a rubrica é da metodologia.

## 3. Fontes e permissões

- Somente documentos oficiais e públicos: relatórios anuais e de sustentabilidade,
  demonstrações financeiras, formulários regulatórios (CVM, SEC, RNS, Oslo Børs, ASX,
  AFM), páginas de RI. Fonte secundária só como pista para achar a primária — nunca
  como origem de observação.
- Baixe **documentos individuais**, um a um, pela URL oficial. Sem rastreamento, sem
  download em massa, sem contornar bloqueio (HTTP 403, login, CAPTCHA): nesses casos
  registre a lacuna. Respeite `robots.txt` e os termos do site.
- **FactSet e LSEG estão bloqueados.** Não use nenhum conector, terminal ou provedor
  comercial.
- Não envie nome, e-mail ou qualquer dado do usuário em requisições. Se um serviço
  exigir contato no `User-Agent` (SEC EDGAR), use um nome de cliente genérico; se for
  recusado, registre a lacuna e siga pelos documentos em PDF/HTML.
- Antes de armazenar dado de uma fonte, ela precisa estar no Source Registry. Fontes
  novas vão em **`registry/sources/peers_<entity_id>.yaml`** (um arquivo por agente,
  chave `entries`), seguindo `registry/README.md` e o schema de
  `src/seib/registry/models.py`. Permissão não verificada é `unknown` — não invente
  licença. Deixe `related_indicators` vazio. Rode `uv run seib-registry validate`.
- Decisão do `architect` para o piloto, a ratificar pelo usuário: o download individual
  de documento oficial público para uso interno foi autorizado pela instrução de
  2026-11-16; os arquivos ficam em `data/raw/` (fora do git), com
  `restriction_level: internal`, e **não são redistribuídos**.

## 4. Onde e como gravar

Ferramentas: PDFs podem ser lidos com a ferramenta Read (parâmetro `pages`, até 20
páginas por chamada) e pesquisados com `uv run --with pypdf python …` (ambiente
efêmero; **não** altere `pyproject.toml`). Scripts auxiliares vão no diretório
temporário, não no repositório.

```
data/raw/<source_id>/<sha256[:2]>/<sha256>.<ext>     documento original, nunca alterado
data/staging/<entity_id>/documents.jsonl             um objeto por documento baixado
data/staging/<entity_id>/observations.jsonl          um objeto por valor
data/staging/<entity_id>/coverage_notes.jsonl        um objeto por dado procurado e não obtido
```

Um objeto JSON por linha, UTF-8, somente acréscimo. Escreva só nos arquivos da **sua**
entidade.

**`documents.jsonl`**: `document_id` (sha256 em hexadecimal), `source_id`,
`origin_url`, `title`, `doc_type` (`annual_report` · `sustainability_report` ·
`financial_statements` · `regulatory_filing` · `structured_dataset` · `ir_page` ·
`proxy_statement` · `other`), `issuer_entity_id`, `reference_period`, `language`,
`published_at` (AAAA-MM-DD ou `null`), `collected_at` (data e hora ISO), `collected_by`,
`local_path`, `bytes`, `restriction_level` (`internal`).

**`observations.jsonl`**:

```json
{"entity_id": "basic-fit", "perimeter": "group", "indicator_id": "E11",
 "period_type": "fiscal_year", "period_start": "2025-01-01", "period_end": "2025-12-31",
 "basis": "na", "nature": "ai_extracted",
 "value_type": "numeric", "value_raw": "12,345", "value_num": 12345.0,
 "unit_reported": "tCO2e", "scale_reported": "units", "currency_reported": null,
 "source_id": "basic-fit-investors", "document_id": "<sha256>",
 "page": 87, "section": "E1-6 Gross Scopes 1, 2, 3", "table_ref": "Table E1-6",
 "text_excerpt": "Gross Scope 1 GHG emissions 12,345",
 "published_at": "2026-03-12", "collected_at": "2026-11-16T18:02:00-03:00",
 "extraction_method": "ai_extraction", "extractor": "document-intelligence/<modelo>",
 "comparability_flags": ["perimeter excludes franchises"], "notes": null}
```

Regras:

- `value_raw` é o texto **exatamente como publicado**; `value_num` é o mesmo número sem
  mudança de escala; a escala vai em `scale_reported` (`units`, `thousands`,
  `millions`, `billions`) e a unidade em `unit_reported`. Não converta moeda nem
  unidade.
- `page` é a página **do PDF** (1 = primeira do arquivo), não a numeração impressa.
- `nature`: `ai_extracted` para tudo que você leu de PDF/HTML; `reported` apenas para
  importação determinística por script de dado estruturado (`extraction_method:
  structured_import`, com `table_ref` = arquivo/linha ou tag XBRL).
- `period_type`: `fiscal_year` para fluxos; `instant` para saldos e contagens em data
  (então `period_start = period_end`).
- `perimeter`: `group`, `country:<ISO2>`, `owned_ops`, `franchise_ops`,
  `segment:<nome>`, `partial:<descrição>`, ou `unstated`.
- Reapresentação: se um relatório posterior traz valor diferente para o mesmo período,
  registre **os dois**, cada um com seu documento, e sinalize em `notes`.
- **Não calcule, não estime, não some linhas.** Se o indicador só sai por cálculo,
  registre os insumos e uma nota de cobertura `indirect` descrevendo a conta.
- Na dúvida sobre o que o número mede, registre com `comparability_flags` explicando;
  se a dúvida for sobre o próprio número, não registre e abra nota de cobertura.

**`coverage_notes.jsonl`**: `entity_id`, `indicator_id`, `period_end`, `source_id`,
`document_id`, `status` (`potential` · `indirect` · `not_available` ·
`under_investigation`), `granularity_available`, `evidence_location`, `rationale`,
`gap`, `collected_at`, `collector`. `not_available` exige que o documento tenha sido de
fato lido na seção pertinente — diga qual. Ausência de divulgação não é desempenho ruim.

## 5. Conferência antes do handoff

- Cada linha de `observations.jsonl` é JSON válido e aponta para um `document_id`
  presente em `documents.jsonl`, cujo arquivo existe em `data/raw/` com o mesmo hash.
- Reabra uma amostra de pelo menos 10 valores no documento e confirme número, unidade,
  escala, período e página.
- Handoff no formato de [`HANDOFF_TEMPLATE.md`](../agents/HANDOFF_TEMPLATE.md), com:
  documentos baixados, contagem de observações por pilar e exercício, o que não foi
  encontrado, problemas de comparabilidade e dados da entidade que faltam confirmar
  (razão social, moeda, fim do exercício, padrão contábil, identificadores).

## 6. Adendo (2026-11-16): materiais fornecidos pelo usuário e universo estendido

O usuário entregou, durante o ciclo, dois conjuntos de arquivos e pediu que fossem
usados, que a pesquisa continuasse e que se coletasse o máximo possível de dados ESG.

| Conjunto | Local | Conteúdo |
|---|---|---|
| Smart Fit (75 arquivos) | `data/restricted/user-provided/inbox/2026-11-16_smartfit_documents_zip/` | Formulários de Referência 2024 e 2025, ITRs, DFP/relatório anual 2025, releases, apresentações, prospectos; e também transcrições de teleconferência, notícias e "Ownership Updates" |
| Concorrentes (≈490 arquivos) | pasta local `Concorrentes/` (somente leitura; **nunca altere, mova ou apague nada lá**) | Subpastas: Basic Fit, Bluefit, Bodytech, Curves Holding, Fast Fitness Japan, Leejam Sports, Life Time Group, Planet Fit, Selfit, The Gym Group, Xponential Fitness |

Regras:

1. **Origem.** Os nomes de arquivo indicam exportação de uma plataforma comercial de
   documentos; o mecanismo e os direitos de uso não estão confirmados (pendência D-02).
   Por isso o lote inteiro é tratado como `restriction_level: restricted`: fica só em
   `data/restricted/`, nunca é versionado nem redistribuído.
2. **O que pode originar observação:** apenas documentos **de autoria da própria
   companhia e de divulgação pública** (relatório anual, demonstrações financeiras,
   formulário regulatório, release, apresentação, prospecto). Use o `source_id` da
   companhia/regulador. Se você já baixou o mesmo documento do site oficial, prefira a
   cópia oficial.
3. **Conteúdo de terceiros ou do provedor** (transcrições de teleconferência, notícias,
   "Ownership Updates"). **Atualização de 2026-11-16:** o usuário confirmou que o lote
   é exportação do FactSet e liberou o uso de todo o conteúdo no projeto. Esse material
   passa a poder originar observação, com `source_id` do provedor, `restriction_level:
   restricted` e a natureza do documento declarada em `doc_type`/`notes`. Continua
   valendo: para indicador que a companhia divulga, o documento da companhia é a
   origem preferida; notícia registra **alegação**, não fato confirmado, e alimenta a
   base de controvérsias, não o desempenho. Nada disso é versionado ou redistribuído,
   e a Workstation não é automatizada nem raspada (CLAUDE.md, regra 1).
4. **Como registrar um documento fornecido:** copie o arquivo usado para
   `data/restricted/user-provided/<sha256[:2]>/<sha256>.<ext>` e registre-o em
   `documents.jsonl` com `origin_url: "user-provided:<nome original do arquivo>"`,
   `restriction_level: "restricted"`, `collected_by` e `local_path`. As observações
   seguem as mesmas regras (página, trecho, `ai_extracted`).
5. **Universo estendido** (candidatas; comparabilidade não presumida; fora do grupo
   principal até decisão do usuário): `xponential-fitness`, `leejam-sports`,
   `fast-fitness-japan`, `curves-holdings`, `bluefit`, `bodytech`, `selfit`.
6. **Bases abertas.** Dados de bases públicas estruturadas (CVM dados abertos, SEC
   XBRL, filings.xbrl.org/ESEF, SBTi, UK Gender Pay Gap Service, Consumidor.gov.br etc.)
   são gravados em arquivos separados por entidade, para não colidir com o coletor da
   empresa: `data/staging/<entity_id>/observations.opendb.jsonl`,
   `documents.opendb.jsonl`, `coverage_notes.opendb.jsonl`. A ingestão lê todos os
   arquivos `observations*.jsonl`, `documents*.jsonl` e `coverage_notes*.jsonl`.
