# Relatório do Ciclo 3 — nota ESG, ranking e médias

Data: 2026-11-18. Resultado **preliminar**. Motor `seib.scoring@0.8.1`, configuração
`config/scoring/pilot_v0.8.yaml` (método v0.3.1). Saídas em `exports/ciclo2/` (v0.7 arquivada
em `exports/ciclo2/_v0.7/`). **Nada do Ciclo 3 está commitado**; o último commit é `01cf607`.

A versão publicada aqui incorpora as correções da auditoria independente da versão candidata
(`docs/audits/2026-11-17-auditoria-v0.8-ciclo-3.md`) e passou por **reauditoria independente**
(`docs/audits/2026-11-18-reauditoria-v0.8.1-ciclo-3.md`): aritmética validada em 100% das
células; ranking de 2025 validado **com condições**; ranking de 2024 **não validado como
ordem**. Os achados da reauditoria (Z-1 a Z-13) estão na seção 8; só Z-1 e os de texto foram
tratados.

## 1. Resultado

### Ranking ESG principal (empresas com nota nos três pilares)

**2025**

| Posição | Empresa | ESG | Ambiental | Social | Governança | Confiança |
|---|---|---|---|---|---|---|
| 1 | SATS | 49,31 | 52,08 plena | 50,00 indicativa | 46,24 plena | média |
| 2 | The Gym Group | 49,21 | 68,75 plena | 25,00 indicativa | 56,67 plena | média |
| 3 | Basic-Fit | 35,52 | 47,92 plena | 12,50 indicativa | 47,90 plena | média |
| 4 | Smart Fit | 25,91 | 39,58 plena | 29,15 indicativa | 10,94 plena | baixa |

SATS e The Gym Group estão em **empate técnico**. Todas as notas ESG são indicativas.

ESG parcial (dois pilares; fora do ranking): Viva Leisure 26,94 (S+G); Planet Fitness 26,42
(E+G; E = 0,00 por posição, com proxy de emissões por clube).

**2024**: ranking principal com duas empresas, em empate técnico: Basic-Fit 52,97; SATS 47,49.
ESG parcial: The Gym Group 31,88 (S+G); Planet Fitness 27,18 (E+G); Smart Fit 15,88 (S+G). Viva
sem nota ESG.

### Médias de 2025

| Medida | Empresas | Média | Mediana |
|---|---|---|---|
| ESG, ranking principal | 4 | 39,99 | 42,36 |
| ESG, todas com nota (referência) | 6 | 35,55 | 31,23 |
| Ambiental | 5 | 41,66 | — |
| Social | 5 | 25,00 | — |
| Governança | 6 | 42,73 | — |

Smart Fit: 14,1 pontos abaixo da média do ranking principal.

### Duas versões lado a lado (exigência da auditoria, Y-1)

| Empresa | Oficial 2025 | Sem "mulheres na liderança" na nota |
|---|---|---|
| SATS | 1ª · 49,31 | 1ª · 49,31 |
| The Gym Group | 2ª · 49,21 | parcial (E+G) · 62,25 |
| Basic-Fit | 3ª · 35,52 | 2ª · 31,14 |
| Smart Fit | 4ª · 25,91 | 3ª · 30,28 |
| Viva Leisure | parcial · 26,94 | sem nota ESG |
| Planet Fitness | parcial · 26,42 | parcial · 26,42 |

### Estabilidade em 25 cenários (2025, ranking principal)

| Empresa | Oficial | Faixa | Leitura |
|---|---|---|---|
| SATS | 1ª | 1ª–2ª | estável |
| The Gym Group | 2ª | 1ª–2ª (sem posição em 6 cenários) | instável |
| Basic-Fit | 3ª | 2ª–3ª | estável |
| Smart Fit | 4ª | 3ª–6ª | instável |

O que se sustenta: SATS no topo; Smart Fit na última ou penúltima posição entre as empresas
com três pilares. O que não se sustenta: a ordem entre SATS e The Gym Group; o ranking de 2024
como ordem.

## 2. Método v0.3.1 (regras aplicadas neste ciclo)

O usuário autorizou o ciclo e mandou seguir com as recomendações do architect, mas **três
regras não têm aprovação explícita** e seguem pendentes: S08 como indicativo, ranking principal
só com três pilares e piso legal global. Juntas elas definem o topo de 2025.

- Temas sem nenhum indicador comparável ficam "não avaliados"; o peso é redistribuído.
- Nota **plena** de pilar: cobertura ≥ 50% dos temas avaliados **e** do pilar inteiro;
  **indicativa** entre 25% e 50% ou quando depende de indicador com 3 pares, de proxy ou só
  de rubricas.
- Indicador com 3 pares tem nota indicativa.
- Rubricas (0 a 3) para política e gestão. Em 2025 pontuam E19, S23, G27 e G39; em 2024, S23,
  S38, G27 e G39 (E19 de 2024 é só dado). G13 saiu por empate nos dois anos; S38 saiu por
  empate em 2025; G24 é só dado. Teto de 50% do peso do pilar.
- Proxy só substitui o indicador para quem não tem o dado direto, com desconto.
- Ranking principal só com três pilares; dois pilares = ESG parcial.
- Pesos 30/35/35. G01 da SATS em 7 de 7 (provisório).
- Mulheres na liderança (S08) como **indicativo** — decisão do architect, apontada como achado
  crítico pela auditoria por falta de aprovação explícita; mantida com a alternativa publicada
  ao lado.

## 3. O que foi feito

1. Especificação do método e do motor (`docs/methodology/SCORING_METHOD_V0.3.md`,
   `docs/phase-3/01_ESPECIFICACAO_MOTOR_V08.md`).
2. Passada de rubrica uniforme nas seis empresas (lote `.c11`: 287 observações de critério,
   313 notas de cobertura) e evidência simétrica da Smart Fit (lote `.c12`).
3. Conferência dos pisos legais (`02_PISOS_LEGAIS.md`): 11 células confirmadas, 9 corrigidas,
   22 não verificadas (Reino Unido 7, Brasil 5, Austrália 5, EUA 4, Países Baixos 1).
4. Motor 0.8.0 e 0.8.1 (`src/seib/scoring/{v03,engine_v03,rubrics}.py`); com o método
   desligado, as tabelas de nota da v0.7 saem com o mesmo conteúdo; 513 testes passando.
5. Rubricas v0.3 e v0.4, passadas v0.1 e v0.2, harmonização v0.8
   (`03_RUBRICAS_E_HARMONIZACAO_V08.md`, `04_RESPOSTA_AUDITORIA_V08.md`).
6. Auditoria independente da candidata e correções.
7. Dashboard: abas "Nota ESG e ranking" e "Sensibilidade".

## 4. Auditoria e tratamento

A auditoria validou a aritmética (recomputação independente em 100% das células) e não
validou a ordem completa do ranking.

| Achado | Tratamento |
|---|---|
| Y-1 S08 indicativo sem aprovação do usuário | Mantido por decisão do architect; versão sem ele publicada lado a lado no RANKING e no dashboard. **Segue pendente de confirmação do usuário** |
| Y-2 renormalização premiava a falta de um pilar | Ranking principal só com três pilares; ESG parcial à parte |
| Y-3 Smart Fit sem nível em G39 | Leitura simétrica: nível 1 (evidência registrada no lote `.c12`) |
| Y-4 G27 assimétrico | Métrica de clientes não conta como ESG para ninguém; Smart Fit permanece em 0; The Gym Group permanece em 2 pelo engajamento de empregados |
| Y-5 S23 The Gym Group × Basic-Fit | Regra única: as duas pelo relatório anual; Basic-Fit com a ressalva das políticas não lidas |
| Y-6 rótulo "plena" enganoso | Plena exige cobertura estrutural ≥ 50% |
| Y-7 piso legal por empresa | Piso global: obrigação de ter ou fazer em qualquer das seis jurisdições não pontua para ninguém |
| Y-8 G13 premiava perímetro estreito | Nível 2 exige maioria do quadro; G13 saiu por empate |
| Y-9 pisos britânicos não verificados | Só cenários C21/C21b. A marca "condicional" da The Gym Group **não foi implementada** nas saídas (Z-6). **Pendente** |
| Y-10 segunda leitura | Registrada em Silver para as quatro células de 2025 com nível ≥ 2 (17 eventos). As de 2024 seguem provisórias |
| Y-11, Y-15, Y-16 apresentação | Coberturas, empate técnico, explicação de posição relativa, tabela lado a lado, comentários corrigidos |
| Y-12 cenários faltantes | C20–C24 e C21b |
| Y-13 E19 da SATS 2024 | Exclusão mantida; cenário C24 (aceita: The Gym Group 1ª em 2024) |
| Y-14 punição da declaração de ausência | Cenário C23. A marca na apresentação não foi implementada (Z-7) |

## 5. Onde a nota depende de método e não de dado

- Todas as notas ESG são indicativas; nenhum pilar Social é pleno.
- O Social quantitativo é S02 (3 pares) e S08 (definições não homogêneas). Sem o S08 a The
  Gym Group sai do ranking principal.
- Rubricas medem gestão, não desempenho, e chegam a metade de um pilar.
- O E da Smart Fit apoia-se em três valores-limite (confiança baixa); o E05 dela foi mantido
  contra a auditoria da v0.7.
- 22 de 42 células de piso legal não foram verificadas na fonte.
- O ranking de 2024 tem duas empresas e muda com uma célula de fronteira.
- A Viva não tem nenhum dado ambiental; a Planet Fitness não tem nota social.
- G01 da SATS em 7 de 7 é provisório.

## 6. Erros do architect neste ciclo

- Adendo do S08 sem aprovação explícita do usuário (Y-1).
- Duas observações do lote `.c12` gravadas com o documento errado; corrigidas por novas
  observações e pelas erradas marcadas como rejeitadas (nada apagado; nenhuma nota as usou).

- Evento de segunda leitura do painel SBTi gravado com autoria errada (Z-1); corrigido por
  novo evento, o anterior mantido.
- Relatório afirmava marcas que não existem nas saídas e regras "aprovadas pelo usuário" que
  estão pendentes (Z-2, Z-6, Z-10); texto corrigido.
- `pilot_v0.8.yaml` editado no lugar depois da auditoria da candidata, sem versão nova (Z-9).

## 7. Pendências

- Confirmação do usuário sobre o S08 (Y-1), o piso global (Y-7) e o ranking de três pilares
  (Y-2): aplicados por recomendação do architect.
- Achados Z-2 (manifesto e saídas), Z-3 a Z-9 e Z-11 a Z-13 da reauditoria (seção 8).
- Pisos legais não verificados: Reino Unido 7, Brasil 5, Austrália 5, EUA 4, Países Baixos 1;
  vigência norueguesa da CSRD.
- Segunda leitura dos níveis ≥ 2 de 2024; simetria dos níveis 2 e 3 de G39 entre Basic-Fit e
  Smart Fit.
- Documentos não lidos: políticas da Basic-Fit sem camada de texto; código de fornecedores da
  Planet Fitness; código de ética e política de fornecedores da Smart Fit; políticas da Viva
  de 2024; relatório de remuneração da SATS.
- Commit do Ciclo 3.

## 8. Reauditoria da versão publicada (2026-11-18)

Relatório completo: `docs/audits/2026-11-18-reauditoria-v0.8.1-ciclo-3.md`.

| Achado | Efeito | Situação |
|---|---|---|
| Z-1 evento de verificação com autoria errada (SBTi) | nenhum na nota | corrigido por novo evento |
| Z-2 decisões pendentes apresentadas como aprovadas | nenhum na nota | texto corrigido; manifesto, RANKING e dashboard pendentes |
| Z-3 G39 níveis 2 e 3 assimétricos | nenhuma posição muda | pendente (regra de cargo e periodicidade) |
| Z-4 S23 binário vale 50% do Social e não tem cenário | sem ele: SATS 66,81 · Basic-Fit 39,89 · Smart Fit 24,46; The Gym Group parcial | pendente |
| Z-5 perímetro do G13 da Planet Fitness 2024 mal gravado | muda notas parciais de 2024, não a ordem | pendente |
| Z-6 marca "condicional" inexistente | — | texto corrigido; marca pendente |
| Z-7 marca de declaração de ausência inexistente | — | pendente |
| Z-8 textos e marcas do dashboard | — | pendente |
| Z-9 configuração editada sem versão nova | — | pendente |
| Z-10 imprecisões deste relatório | — | corrigido |
| Z-11 passada S23 da Basic-Fit com políticas não lidas | nenhuma posição muda | pendente |
| Z-12 observações rejeitadas com cobertura "confirmed" na matriz | nenhuma nota as usa | pendente |
| Z-13 empate técnico Basic-Fit × Smart Fit sem o S08 não exibido | "Smart Fit em último" não vale nessa versão | pendente |

O que a reauditoria autoriza afirmar:

- **Sem ressalva:** a aritmética; nenhuma nota ESG é plena; a Smart Fit tem a menor nota de
  Governança entre as seis (10,94, posição relativa).
- **Com ressalva:** SATS e The Gym Group empatadas no topo de 2025 (a presença da The Gym
  Group depende do S08 e do S23); Basic-Fit em 3º; Smart Fit em último entre as quatro com
  três pilares, empatada com a Basic-Fit na versão sem o S08; médias com quatro empresas.
- **Não afirmar:** a ordem SATS × The Gym Group; qualquer ordem de 2024; liderança da The Gym
  Group a partir da nota parcial 62,25; que o método foi aprovado pelo usuário; que os pisos
  legais foram verificados.
