# Resposta à auditoria da v0.3

Relatório: [`../audits/2026-11-17-auditoria-v0.3-ciclo-2.md`](../audits/2026-11-17-auditoria-v0.3-ciclo-2.md).
Decisões do `architect`.

| Achado | Decisão |
|---|---|
| V-1 | Aceito. O motor passa a tratar denominadores que são contagens de pessoas do mesmo órgão como compatíveis, e a FALHAR (não só avisar) quando descartar uma linha `use` da tabela harmonizada. As notas de G03 2024 publicadas na v0.3 estão erradas e ficam retiradas até a nova execução |
| V-2 | Aceito. **S08 deixa de ter nota e posição**: passa a comparação descritiva, com a definição e o n de cada empresa ao lado, até existir contagem de um nível homogêneo. Consequência: o pilar Social fica sem nenhum indicador ranqueado |
| V-3 | Regra única: quando o documento publica um rótulo de independência por conselheiro, a contagem desses rótulos é transcrição do que está publicado e é aceita para TODAS as empresas, com marca "contagem de rótulos publicados". Só fica fora o que exigiria inferência (subtração, nomes, cargos). A Viva entra em G01 |
| V-4 | Aceito. `not_applicable` só por decisão da metodologia. Tema declarado não material pela empresa é `not_disclosed` com a marca "declarado não material pela empresa". `not_disclosed` exige que o documento-fonte do exercício tenha sido lido; caso contrário, `not_collected` |
| V-5 | Aceito. O cenário exploratório não gera pilares nem rankings; só notas por indicador rotuladas como inconclusivas |
| V-6 | Aceito. O DDQ deixa de ter nota agregada comparada entre empresas: exibem-se os componentes por empresa. Na B3 não há DDQ |
| V-7, V-8, V-9, V-13, V-14 | Aceitos; correção pelo `data-engineer` e pelo `esg-specialist` |
| V-10 | Aceito. O conselho da Smart Fit em 2025 fica registrado como conflito documentado (8 no FRE de 12/01/2026; 9 no RS 2025). A posição não muda em nenhum dos dois |
| V-11 | Aceito; coleta da linha "Corporate clubs" |
| V-12 | A troca S16 → S17 continua pendente de aprovação do usuário. Como nenhum dos dois tem pares, não há efeito nos resultados; fica sinalizada nas saídas |

Processo: durante esta auditoria um agente de pesquisa criou um arquivo em
`registry/sources/` (fontes de qualidade de trabalho). Não altera o objeto auditado, mas
violou o congelamento; a responsabilidade é da coordenação. Regra daqui em diante: nenhuma
delegação escreve em `registry/`, `config/` ou `src/` enquanto houver auditoria em curso.

Nova execução: configuração `pilot_v0.4.yaml`, tabela `harmonized_inputs_v0.4.yaml`. As
correções desta rodada são conferidas contra os valores esperados calculados pelo próprio
auditor (V-1: Basic-Fit 60, The Gym Group 20, SATS 80, Viva 40 em G03 2024), mas **não
passam por nova auditoria independente neste ciclo**.
