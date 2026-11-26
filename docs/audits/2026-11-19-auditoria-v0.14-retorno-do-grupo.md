# Auditoria independente — v0.14, retorno do grupo

Data: 2026-11-19. Auditor: `independent-auditor` (somente leitura; sem participação no trabalho).
Transcrição condensada; vereditos, números e achados são do auditor. Objeto: a árvore de trabalho sobre o
commit `bf8c017`, não commitada (motor 0.11.0, `pilot_v0.14.yaml`, testes, textos da fase 4, ADR-0011 proposto,
entrada `xp-research-esg-radar` no registry, saídas em `exports/ciclo2/`).

## 1. Vereditos

| # | Item | Veredito |
|---|---|---|
| 1 | Nota oficial idêntica à v0.13 | **Cumprido.** Cinco tabelas de nota iguais fora versão, hash e rótulo; reexecução idêntica ao publicado |
| 2 | Cenários C32 (retirado da cópia pública: dado de provedor comercial), C33, C34 | **Cumprido.** Recomputados sem o motor a partir de `indicator_scores.csv`: C33 Smart Fit Ambiental 31,25 e ESG 21,64, The Gym Group 77,08 e 53,27; C34 sem efeito; 30 de 35 cenários com a mesma base, Smart Fit 4ª em todos |
| 3 | Pesos da MSCI na fonte | **Cumprido com ressalva.** Números conferidos na fonte (retirado da cópia pública: dado de provedor comercial). Ressalva de uso (V14-03) |
| 4 | Conselho | **Cumprido com ressalva** (V14-04, V14-05) |
| 5 | Controle acionário | **Cumprido.** Item 1.13 e fator de risco 4.1(b) do formulário de 2026 |
| 6 | Emissões fugitivas | **Cumprido com ressalva** (V14-01) |
| 7 | Comparação com a B3 | **Cumprido com ressalva** (V14-02) |
| 8 | Regras do projeto | **Cumprido.** Só configuração nova; Silver sem commit depois de 2026-11-18; PDFs fora do git; sem valuation; contrafactual igual fora versão e hash |
| 9 | Suíte | **Cumprido com ressalva.** 562 passed, 1 xfailed; lacunas em V14-08 |
| 10 | ADR-0011 | **Cumprido com ressalva** (V14-07) |
| 11 | Lista de conferência | **Cumprido com ressalva** (V14-06). 67 células conferidas; 133 trechos batem com `evidence_index`; 10 células conferidas na fonte primária |

## 2. Achados e tratamento (nenhum crítico)

| # | Severidade | Achado | Tratamento |
|---|---|---|---|
| V14-01 | Importante | "Fugitivas fora para as seis" é falso: o número da Basic-Fit que pontua inclui refrigerantes e o da The Gym Group só as exclui por hipótese. A comparação oficial favorece a Smart Fit contra a Basic-Fit | Três textos reescritos; assimetria declarada no CFA, no relatório e no registro de decisões |
| V14-02 | Importante | "30ª de 49" na B3 mistura duas datas (independência com 9 membros, mulheres com 8). Com uma só data, estimativa do auditor de 35ª a 39ª | Ressalva e faixa no CFA e no relatório; "far from last" retirado. Regras da B3 **não** corrigidas |
| V14-03 | Importante | Relatório da XP: termos não lidos, dado citado em texto externo, arquivo guardado em `data/raw` | Arquivo movido para `data/restricted/user-provided/`; nota do cabeçalho e aviso à equipe no CFA; a decisão de citar fica com a equipe |
| V14-04 | Importante | Composição de 31/12/2025 descrita com erros: o relatório de sustentabilidade lista 9 nomes, não 8; a hipótese da data de publicação é contrariada pela lista; "8 em 31/12/2025" vem do formulário de 12/01/2026 e o conflito V-10 segue aberto | Registro de decisões, relatório e CFA corrigidos |
| V14-05 | Menor | Justificativa da data omitia Planet Fitness, Viva e a data da própria fotografia da Smart Fit | Princípio declarado (divulgação mais próxima do fim do exercício) com as datas |
| V14-06 | Importante | Lista de conferência: 11 de 67 células sem trecho (linhagem só em Silver), proxy da Planet Fitness sem valor, página de apoio omitida, introdução prometia mais do que entrega | Introdução corrigida e valor do proxy exibido. Depois (motor 0.13.0): o gerador percorre a linhagem de Silver; 10 das 11 células ganharam trecho, 1 segue sem insumo de documento |
| V14-07 | Importante | ADR-0011 apresentava como opção aberta o que contradiz a regra P1 em vigor; propunha redefinir o G10; afirmação sobre o Novo Mercado sem citação | ADR reescrito nesses três pontos |
| V14-08 | Menor | Sem validação de que a célula trocada existe e é usável; sem teste de regressão dos números dos cenários; marca dependente do prefixo do id; C33 apaga a marca de limite superior; aplicação do C34 só inferida | Fechado no motor 0.13.0: aviso e registro no manifest de cada valor alternativo; marca pelo campo `hypothetical`; classe de ressalva mantida no cenário; teste de regressão com a base local |
| V14-09 | Menor | Fatos fixos no código do gerador do CFA; sufixo ordinal | Sufixo corrigido; fatos movidos para `docs/phase-4/tools/cfa_facts.yaml`, com fonte |
| V14-10 | Menor | Linha ilegível na validação; valor truncado em vez de arredondado | Corrigido (15,265618); saídas republicadas |
| V14-11 | Menor | Inversão da liderança em C33 e rótulo de teste assimétrico ausentes em dois lugares | Corrigido |
| V14-12 | Menor | `seib-score --export-dir` grava em `data/gold` mesmo numa execução de verificação | A opção já existia (`--dry-run --export-dir <pasta>` grava o Gold numa subpasta `dry-run`); documentada no relatório final, seção 9 |

## 3. Não auditado

O retorno escrito do grupo e as aprovações do usuário (não estão no repositório); outras páginas da XP e outros
itens do formulário de 2026; se o formulário coincide com o publicado na CVM; a MSCI diretamente; as páginas
primárias de Basic-Fit e The Gym Group sobre refrigerantes (usadas as marcas e evidências da base); dashboard e
planilha; **as correções feitas depois desta auditoria**.
