# Auditoria independente final — v0.13 publicada

Data: 2026-11-18. Auditor: `independent-auditor` (somente leitura; sem participação em nenhuma
versão). Transcrição condensada; vereditos, números e achados são do auditor. Objeto:
`exports/ciclo2/` (motor 0.10.0, `pilot_v0.13`, `rubrics_v0.7`, `harmonized_inputs_v0.11`,
`legal_floors_v0.4`), `docs/phase-4/04_RELATORIO_FINAL_SEIB.md`, `05_SECAO_ESG_CFA.md` e seu
gerador, `03_DECISOES_CICLO_4.md` §8–§9, `07_PISOS_LEGAIS_V02.md` e a auditoria da v0.12.

## 1. Vereditos

| # | Item | Veredito |
|---|---|---|
| 1 | Cadeia de versões (pilot v0.10 → v0.13, rubricas, harmonização, pisos legais) | **Validado.** Cada passo muda só o que declara; nenhuma regra de nota mudou depois da v0.10 |
| 2 | Recomputação e reexecução | **Validado.** 0 divergências; 35 CSV idênticos byte a byte; notas, posições e empates idênticos aos da v0.10 |
| 3 | Limite robusto | **Validado com condições.** Só uma célula mudou de classe (emissões por aluno da Smart Fit, 2025); o teste de extremos existe; a confiança alta do Ambiental da Smart Fit é sustentada, mas está no limiar; a regra não alcança a Basic-Fit (VF-03) |
| 4 | Pisos legais v0.3 e v0.4 | **Validado com condições.** As quatro citações existem e sustentam obrigação só de divulgar; `rubrics_v0.7` bate com `legal_floors_v0.4` (28/9/5); marcas coerentes; faltava registrar a proveniência do G27 Reino Unido (VF-02) |
| 5 | Lote .c15 (inventário de GEE da Smart Fit) | **Validado.** 5 de 5 observações conferem com o PDF; Silver só recebeu inclusões |
| 6 | Relatório final | **Validado com condições.** Todos os números conferem; cita só os 13 indicadores; afirmações imprecisas (VF-07, VF-08, VF-12, VF-14) |
| 7 | Seção do CFA | **Validado com condições.** Todos os números conferem; sem ligação com valuation; duas afirmações falsas ou exageradas (VF-01) e imprecisões de redação |
| 8 | Regras gerais | **Validado.** Ausência não vira zero; estimativas marcadas; exploratórias sem nota; nenhum dado comercial ou credencial nos arquivos versionáveis; escopo só ESG |
| 9 | validate e pytest | **OK.** 525 passed, 1 xfailed |

## 2. Esperado × recalculado

| 2025 | E | S | G | ESG | Posição |
|---|---|---|---|---|---|
| SATS | 52,075 | 50,000 | 54,567 | 52,117 | 1 (empate com The Gym Group) |
| The Gym Group | 68,750 | 35,417 | 56,675 | 51,190 | 2 (empate) |
| Basic-Fit | 47,917 | 12,500 | 47,900 | 33,744 | 3 |
| Smart Fit | 39,583 | 24,983 | 10,943 | 23,719 | 4 |
| Planet Fitness (E+G) | 0,000 | — | 49,057 | 28,617 | parcial |
| Viva Leisure (S+G) | — | 8,333 | 45,544 | 25,699 | parcial |

Média 40,193; mediana 42,467. 2024: SATS 51,865 e Basic-Fit 48,594 em empate técnico; parciais
Smart Fit 16,213, Planet Fitness 29,450, The Gym Group 30,309. Estabilidade na mesma base (27 de
32 cenários): SATS 1–2, The Gym Group 1–2, Basic-Fit 3–3, Smart Fit 4–4.

O que mudou da v0.10 para a v0.13: classe de suporte de uma célula (emissões por aluno da Smart
Fit) e, por isso, a confiança do Ambiental dela, de média a alta; saída das marcas de nota
condicional de 2025; cenários C21 e C21b; texto de uma ressalva.

## 3. Achados

| # | Severidade | Achado | Tratamento |
|---|---|---|---|
| VF-01 | Importante | A seção do CFA dizia "audited outputs" e "each release was re-computed from raw files by an independent reviewer before publication"; a v0.11 e a v0.13 foram publicadas sem auditoria, e as auditorias recomputam das tabelas publicadas | Texto corrigido no gerador |
| VF-02 | Importante | Proveniência do G27 Reino Unido (que retira a marca condicional de 2025) só existia em `legal_floors_v0.4.yaml` | Adendo v0.4 no doc 07 e registry atualizado; o auditor fez a segunda leitura do Schedule 8 revisto e confirmou |
| VF-03 | Menor | A regra do limite robusto não alcança as emissões por aluno da Basic-Fit | Registro corrigido (03 §10); marca fica para versão futura. Sem efeito |
| VF-04 | Menor | Ressalvas contraditórias na célula de emissões da Smart Fit (Escopo 2 "confirmado" e "não declarado") | Fica para versão futura da tabela harmonizada |
| VF-05 | Menor | Redação do CFA: "peer mean" incluía a Smart Fit; "at the peer median"; "one of only two peers"; "(0-1 rubric)"; "12%" | Corrigido no gerador |
| VF-06 | Menor | A frase de tendência usava valores fora dos 13 indicadores e omitia a expansão da rede | Reduzida à queda da fatia renovável, com menção à expansão |
| VF-07 | Menor | Motivo do limite das emissões por aluno atribuído errado ("só Brasil") | Corrigido nos dois relatórios |
| VF-08 | Menor | Causa incompleta da nota parcial de 2024 | Corrigido |
| VF-09 | Menor | Frase dos pisos legais omitia fontes secundárias e aplicabilidade | Ressalvas acrescentadas ao CFA e ao doc 07 |
| VF-10 | Menor | CFA não dizia que parte dos dados é extração por IA sem segunda leitura | Acrescentado às limitações |
| VF-11 | Menor | Cabeçalhos inconsistentes em arquivos de configuração preservados | Registrado no doc 07; sem edição dos arquivos |
| VF-12 | Menor | O teto de rubricas é do grupo, não por empresa (Governança da Smart Fit: 57%) | Texto corrigido. Se fosse por empresa: Smart Fit ESG 23,39; posição igual |
| VF-13 | Menor | Independência do comitê de auditoria da Smart Fit: rótulos divergentes entre documentos | Mencionado nos dois relatórios. Faixa do ESG 23,22 a 26,72; 4ª em qualquer caso |
| VF-14 | Menor | "Em todas, o auditor recomputou" contradizia "não auditada"; saídas da v0.12 não arquivadas; ordenação instável de duas linhas do ranking detalhado | Texto corrigido; os outros dois registrados |

## 4. O que pode ir a uma banca

- **Sem ressalva:** a aritmética de 2024 e 2025 e a reprodutibilidade; Smart Fit 4ª e Basic-Fit
  3ª nos 27 cenários de mesma base; Governança da Smart Fit a menor das seis; independência do
  conselho e mulheres no conselho os menores das seis; os 13 indicadores e seus valores.
- **Com ressalva:** SATS × The Gym Group (empate técnico); pesos 25/40/35 (escolhidos depois dos
  resultados; MSCI não conferida); os três valores-limite ambientais da Smart Fit; confiança alta
  do Ambiental da Smart Fit (no limiar); Social indicativo; pisos legais; independência do comitê
  de auditoria da Smart Fit; extração por IA com segunda leitura parcial; queda da fatia
  renovável (perímetro em expansão).
- **Não afirmar:** que cada versão foi auditada antes de publicada; teto de 50% de rubricas por
  empresa; qualquer ordem de 2024; que a regra do limite robusto alcança a Basic-Fit.

## 5. Veredito de encerramento

Notas, posições e saídas da v0.13 corretas, reproduzíveis e idênticas às da v0.10 auditada: podem
ser entregues como estão. Os dois relatórios só deviam ser entregues depois de corrigidos VF-01 e
VF-02, o que foi feito (junto com os menores de texto). O commit pode incluir `config/`, `docs/`,
`registry/`, `src/` e `tests/`, sem nada de `data/` nem de `exports/`.

## 6. Não auditado

Dashboard HTML, planilha e painel por tema (só o JSON); grupo B3; níveis de rubrica por empresa
contra os documentos das empresas; pisos legais além das quatro células pedidas; **as correções
de texto feitas depois desta auditoria**.
