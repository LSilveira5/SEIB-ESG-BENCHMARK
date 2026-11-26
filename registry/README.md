# Registry — guia de preenchimento

O registry é um conjunto de arquivos YAML versionados, validados pelo schema em
[`src/seib/registry/models.py`](../src/seib/registry/models.py) (ADR-0003).
Valide sempre com `uv run seib-registry validate` antes de entregar.

| Diretório | Chave raiz | Conteúdo |
|---|---|---|
| `sources/` | `entries` | **Source Registry**: `data_source`, `api`, `dataset`, `commercial_provider`, `official_documentation` |
| `repositories/` | `entries` | **Repository Registry**: `repository`, `library` |
| `indicators/` | `themes` | Taxonomia **provisória** de temas (até a importação dos 120 indicadores) |
| `coverage/` | `links` | Coverage Matrix: relação indicador/tema × fonte |

Cada arquivo tem **um único agente responsável** (ver `docs/agents/DELEGATION_MATRIX.md`).
Um `id` é único em todo o registry.

## Regras de preenchimento

1. **Nada sem evidência.** Toda entrada tem ao menos uma `evidence` com URL de fonte
   primária (documentação oficial, página de licença, termos de uso, API do GitHub),
   uma nota dizendo o que a URL comprova e a data de acesso.
2. **Não sabe? Escreva `unknown`.** Nunca preencha por suposição. Uma entrada com
   qualquer campo `unknown` é `verification_status: partially_verified` — ou
   `unverified`, quando nenhuma evidência comprova algo (p. ex. a única evidência
   registra uma falha de acesso). `verified` nunca convive com `unknown`.
3. **Código aberto ≠ dados abertos.** `code_openness`/`code_license` descrevem o
   software; `data_openness`/`data_license` descrevem os dados que ele entrega.
   Uma biblioteca MIT que consulta uma API paga é `open_source` + `proprietary`.
   Uma ferramenta que não distribui dados usa `data_openness: not_applicable`.
4. **Permissões são do dado, não do código.** `storage_permission` e
   `redistribution_permission` refletem os termos de uso dos dados. Sem termos
   localizados: `unknown`.
5. **Custo**: `free`, `freemium`, `paid`, `restricted` (acesso condicionado, p. ex.
   programa acadêmico) ou `unknown`.
6. **`integration_status`** nesta fase é `cataloged`, `under_evaluation`, `deferred`,
   `blocked` ou `rejected`. Não existe conector implementado: `integrated` é proibido
   (há teste) e `approved` depende de decisão do Architect/usuário.
   O schema recusa `approved`/`integrated` quando a permissão de armazenamento é
   `unknown` ou `prohibited`.
7. **Atividade de repositório**: registre em `repo_activity_note` a data do último
   release e do último push **como verificados** (API do GitHub), não de memória.
   O schema exige ao menos uma data `AAAA-MM-DD` na nota.
8. **`related_indicators`** usa ids de `indicators/indicator_themes.yaml`.

## Exemplo de entrada

```yaml
entries:
  - id: exemplo-fonte               # slug minúsculo com hífens, único
    name: Nome oficial
    entry_type: dataset
    category: regulatory
    provider: Órgão ou empresa
    url: https://exemplo.gov.br/dados
    repository: null
    code_openness: not_applicable
    code_license: null
    data_openness: open_with_conditions
    data_license: "ODbL-1.0"
    access_type: public_download
    authentication: none
    cost: free
    geographic_coverage: Brasil
    historical_coverage: "2010–presente"
    update_frequency: mensal
    related_indicators: [X-FIN, G-BOARD]
    storage_permission: allowed_with_conditions
    redistribution_permission: allowed_with_conditions
    repo_activity: not_applicable
    repo_activity_note: null
    integration_status: cataloged
    priority: P1
    last_verified: 2026-11-16
    verification_status: verified
    evidence:
      - url: https://exemplo.gov.br/dados/licenca
        note: Página de licença declara ODbL com atribuição.
        accessed: 2026-11-16
    limitations: Texto livre sobre lacunas, defasagens e restrições.
    notes: null
```

## Coverage Matrix — significado das classes

| Classe | Critério |
|---|---|
| `confirmed` | Documentação primária comprova que a fonte publica o dado do tema **para o escopo de interesse** (Smart Fit ou o universo de comparação). Exige `evidence`. |
| `potential` | A fonte cobre o tema em geral, mas a disponibilidade para o escopo de interesse não foi verificada. |
| `indirect` | A fonte fornece apenas um proxy ou insumo que exige cálculo/estimativa. |
| `not_available` | Verificado que a fonte não cobre o tema. |
| `under_investigation` | Ainda não avaliado. |

Para temas de contexto (`X-MARKET`, `X-MACRO`) o "escopo de interesse" é o próprio
mercado ou país: não se exige dado específico da companhia. Para os demais temas,
comprovar que a fonte existe e que a companhia é obrigada a reportar **não basta** para
`confirmed`: é preciso evidência de que o dado da companhia está lá.

`potential` **nunca** é promovida a `confirmed` sem nova evidência. Toda relação
registra `rationale` e `limitations`.

```yaml
links:
  - indicator_ref: G-BOARD
    source_id: exemplo-fonte
    coverage: potential
    rationale: O formulário inclui seção de composição do conselho.
    limitations: Não verificado o preenchimento pela companhia no período.
    evidence: []
    last_verified: 2026-11-16
```
