# Prompt do próximo ciclo (Ciclo 4)

Escrito em 2026-11-18 a partir da reauditoria da v0.8.1
(`docs/audits/2026-11-18-reauditoria-v0.8.1-ciclo-3.md`). Antes de colar, preencha o bloco
"Decisões do usuário": sem elas a nota continua dependendo de escolhas que ninguém aprovou.

---

**SEIB | CICLO 4: FECHAR O MÉTODO, FORTALECER O SOCIAL E CONGELAR A NOTA PARA O RELATÓRIO**

## Ponto de partida

- Nota ESG preliminar v0.8.1 publicada em `exports/ciclo2/`, reauditada: aritmética validada;
  ranking de 2025 validado com condições; ranking de 2024 não validado como ordem.
- Leia antes de agir: `docs/phase-3/05_RELATORIO_CICLO_3.md`,
  `docs/audits/2026-11-18-reauditoria-v0.8.1-ciclo-3.md`,
  `docs/methodology/SCORING_METHOD_V0.3.md`.
- O Ciclo 3 não está commitado (último commit `01cf607`).

## Decisões do usuário (preencher)

1. Mulheres na liderança (S08) na nota social: [ ] indicativo, como está (recomendado pelo
   architect, com a versão sem ele publicada ao lado) · [ ] só descritivo.
2. Ranking principal só com empresas que têm os três pilares: [ ] sim (recomendado) · [ ] não.
3. Piso legal global (o que é obrigação de ter ou fazer em qualquer das seis jurisdições não
   pontua para ninguém): [ ] sim (recomendado) · [ ] piso por empresa.
4. Canal de denúncia (S23), hoje um único critério que vale metade do Social: [ ] manter com
   cenário publicado · [ ] limitar o peso · [ ] só descritivo.
5. G01 da SATS em 7 de 7: [ ] confirmar · [ ] manter provisório.
6. Commit do Ciclo 3: [ ] autorizado · [ ] aguardar.

## Objetivo

Sair deste ciclo com uma nota ESG **congelada e defensável diante de uma banca**: método
aprovado pelo usuário, pilar Social apoiado em mais do que dois indicadores frágeis, achados
da reauditoria fechados e um texto pronto com o que pode e o que não pode ser afirmado.

## Frente 1 — Fechar os achados da reauditoria (antes de qualquer dado novo)

- Z-2: registrar as decisões acima no manifesto (`pending_user_approval` ou aprovadas), no
  RANKING e no dashboard.
- Z-3: definir uma regra única para "cargo responsável" e "periodicidade anual" no G39 e
  aplicá-la às seis empresas; publicar o cenário simétrico.
- Z-4: publicar o cenário "sem S23" e aplicar a decisão 4.
- Z-5: nova versão em Silver do G13 da Planet Fitness 2024 com o perímetro correto, com
  segunda leitura.
- Z-6 e Z-7: implementar as marcas "piso legal não verificado" e "nível 0 por declaração de
  ausência" nas saídas.
- Z-8 e Z-13: corrigir a explicação do empate técnico (a regra é a faixa de pesos C07–C09),
  marcar notas parciais na tabela de sensibilidade, mostrar o empate Basic-Fit × Smart Fit na
  versão sem o S08, separar a faixa de estabilidade por base de comparação, aplicar a nota de
  "posição relativa" nos dois extremos, remover rótulos antigos.
- Z-9: nova configuração versionada (`pilot_v0.8.2.yaml` ou `v0.9`), sem editar a auditada.
- Z-11: OCR das políticas da Basic-Fit ou exceção explícita registrada.
- Z-12: observações rejeitadas não podem aparecer como cobertura confirmada.
- Segunda leitura dos níveis ≥ 2 de 2024.

## Frente 2 — Pilar Social (o maior ponto fraco)

Hoje o Social é S02 (3 pares), S08 (definições diferentes de "liderança") e uma rubrica
binária. Meta: pelo menos dois indicadores sociais quantitativos com 4 ou mais empresas e
definição homogênea. Candidatos, na ordem:

- Diferença salarial de gênero: declaração legal britânica (The Gym Group), WGEA (Viva, já
  lida), relatórios de transparência salarial do Brasil (Smart Fit: faltam os demais
  estabelecimentos), declaração de igualdade norueguesa (SATS), relatório anual (Basic-Fit).
- Rotatividade, horas de treinamento por empregado, taxa de acidentes, mulheres no quadro
  total (definição mais homogênea que "liderança").
- Planet Fitness: qualquer indicador social comparável; hoje não tem nota social.
- Viva Leisure: qualquer dado ambiental; hoje não tem nenhum.

Derivados e proxies continuam permitidos com identificador próprio, linhagem e marca; proxy
não se mistura com o indicador original.

## Frente 3 — Pisos legais (22 de 42 células sem verificação)

Reino Unido 7, Brasil 5, Austrália 5, EUA 4, Países Baixos 1. Os sites oficiais britânicos e
australianos bloqueiam acesso automatizado e não devem ser contornados. O usuário baixa os
textos legais (lista em `docs/phase-3/02_PISOS_LEGAIS.md`) e os entrega; o agente só lê os
arquivos. Com a regra global, cada confirmação pode retirar um critério de todas as empresas:
rodar a nota antes e depois e mostrar a diferença.

## Frente 4 — Documentos que faltam ler

Basic-Fit Speak-Up Policy e Code of Conduct (sem camada de texto); código de fornecedores da
Planet Fitness; código de ética, política de fornecedores e regimento do comitê de auditoria
da Smart Fit; políticas da Viva de 2024; relatório de remuneração da SATS.

## Frente 5 — Congelar e entregar

- Auditoria independente da versão final (o auditor recebe arquivos, não resumos).
- Um documento de uma página para o relatório do CFA: tabela da nota, três afirmações
  permitidas sem ressalva, afirmações com ressalva e o que não afirmar, com a metodologia em
  um parágrafo.
- Dashboard atualizado só depois da validação.
- Cópia de segurança de `data/` fora desta máquina.

## Restrições (as mesmas dos ciclos anteriores)

- Escopo exclusivamente ESG: nada de valuation, DCF, WACC, projeções ou preço-alvo.
- Não inventar dados; ausência de divulgação não é zero nem desempenho ruim.
- Não alterar observações originais; correções entram como novas versões ou eventos.
- Backup verificado antes de qualquer alteração em `data/`.
- Sem scraping de interfaces nem contorno de controles de acesso; FactSet só por arquivos
  exportados pelo usuário.
- Pares exploratórios não entram no ranking; não aumentar o número de pares para produzir
  ranking.
- Materiais para uso interno; nenhum dado comercial é publicado ou versionado.
- Nenhum commit sem autorização específica; sem reset, rebase ou operação destrutiva.
- Toda mudança de regra de método vai ao usuário **antes** de entrar na nota oficial; o que
  entrar sem aprovação fica como cenário, não como oficial.

## Critérios de aceitação

1. Nenhuma regra da nota oficial está pendente de aprovação do usuário.
2. O Social de 2025 tem pelo menos dois indicadores quantitativos com 4 ou mais empresas, ou
   o relatório diz claramente que isso não foi possível e por quê.
3. Todos os achados Z-2 a Z-13 estão fechados ou têm decisão registrada.
4. Auditoria final sem achado crítico ou importante aberto.
5. Testes passando; nenhuma afirmação do relatório sem correspondência nas saídas.
