# Política de dados comerciais

Vale para FactSet e para qualquer provedor cujo acesso dependa de licença, contrato ou
programa (p. ex. CFA Research Challenge). Decisão formal: ADR-0005.

## Situação de acesso

- **Confirmado pelo usuário:** FactSet Workstation via CFA Research Challenge.
- **Não confirmado:** FactSet Developer Portal e APIs.
- **Não conhecido pelo projeto:** os termos exatos de uso, armazenamento e
  redistribuição aplicáveis ao acesso do usuário. Enquanto não forem confirmados (D-02),
  vale a interpretação mais restritiva abaixo.

## Proibições

1. Automatizar, raspar ou controlar por script a interface da Workstation.
2. Desenvolver integração que dependa de credenciais ou APIs não confirmadas.
3. Versionar no git qualquer dado comercial, bruto ou derivado identificável.
4. Redistribuir dados comerciais ou incluí-los em artefatos compartilháveis sem
   autorização registrada.
5. Registrar credenciais em qualquer arquivo do repositório.

## Importação controlada

Único caminho admitido: arquivo exportado **manualmente** pelo usuário por mecanismo
que a licença autorize.

1. O usuário exporta e coloca o arquivo em `data/restricted/<provedor>/inbox/`.
2. Um manifesto é preenchido antes de qualquer processamento:

   | Campo | Conteúdo |
   |---|---|
   | `provider` / `source_id` | Provedor e id no Source Registry |
   | `export_mechanism` | Como foi exportado (função/tela, formato) |
   | `exported_at` / `exported_by` | Data e responsável |
   | `content_description` | Universo, campos, período |
   | `license_basis` | Contrato ou programa que ampara o uso |
   | `usage_restrictions` | O que a licença permite e proíbe |
   | `retention` | Prazo de retenção, se houver (p. ex. fim do programa) |
   | `sha256` | Hash do arquivo |

3. Sem manifesto completo o arquivo não é ingerido.
4. O arquivo original permanece intacto em `data/restricted/`.
5. Observações derivadas carregam `restriction_level: restricted`, que se propaga a
   toda tabela Gold que as utilize.

O importador será implementado na Fase 3, após a confirmação dos termos (D-02).

## Derivados

Um agregado, razão ou score calculado com dado restrito é tratado como restrito até que
a licença diga o contrário. Publicações (relatórios, apresentações) que usem dado
restrito precisam de verificação explícita da licença pelo usuário.

## Preparação para integração futura

A arquitetura isola cada fonte atrás de um contrato de conector. Se o acesso a APIs
FactSet for confirmado, um conector poderá ser adicionado sem alterar as demais
camadas. Até lá, o SDK e as APIs ficam no registry com `integration_status: blocked`.
