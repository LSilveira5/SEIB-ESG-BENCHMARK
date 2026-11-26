# Registro de desempenho dos modelos

Objetivo: avaliar o desempenho real dos modelos **neste projeto**, em vez de depender
de rankings externos. Pontuações de benchmark não são garantia de qualidade e não
entram aqui.

## Como registrar

Uma linha por execução relevante de agente (delegações, escalonamentos, auditorias).
Quem registra é quem delegou.

- **Identificador:** o alias passado na invocação ou configurado no frontmatter. A
  versão resolvida só é registrada se a plataforma a informar.
- **Dificuldade:** T1–T4 (`MODEL_ROUTING.md`).
- **Resultado:** `aceito`, `aceito com correções`, `rejeitado`, `escalonado`.
- **Retrabalho:** o que precisou ser refeito e por quem.
- **Tokens / Tempo:** somente valores informados pela plataforma; caso contrário `n/d`.
  Nunca estimar.

## Registro

| Data | Agente | Modelo (alias) | Categoria de tarefa | Dif. | Resultado | Erros | Retrabalho | Tokens | Tempo | Justificativa do modelo |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-16 | document-intelligence | sonnet | Catálogo de 6 ferramentas + estratégia documental | T2 | aceito | nenhum detectado na consolidação | nenhum | 117.469 | 167 s | padrão do agente |
| 2026-11-16 | research | sonnet | Repository Registry, 14 repositórios | T2 | aceito | API anônima do GitHub esgotou o limite; 3 repositórios verificados por via alternativa | nenhum | 133.423 | 255 s | padrão do agente |
| 2026-11-16 | financial-analyst | opus | Transmissão financeira e necessidades de dados | T3 | aceito | baixou um PDF público para leitura (fora do "só leitura" estrito) | nenhum | 116.910 | 306 s | padrão do agente |
| 2026-11-16 | research | sonnet | Fontes sociais, governança e controvérsias, 14 entradas | T2 | aceito com correções | muitas fontes oficiais bloquearam acesso automatizado; 3 entradas com evidência fraca | Architect ajustou `related_indicators` de 1 entrada | 144.380 | 325 s | padrão do agente |
| 2026-11-16 | research | sonnet | Provedores comerciais e FactSet, 12 entradas | T2 | aceito com correções | YAML inválido corrigido pelo próprio agente; várias páginas só retornaram o título | Architect ajustou `related_indicators` de 1 entrada | 149.447 | 344 s | padrão do agente |
| 2026-11-16 | research | sonnet | Fontes corporativas e financeiras, 16 entradas | T2 | aceito | YAML inválido (": " sem aspas) quebrou a validação dos demais até ser corrigido; trecho incoerente no handoff sobre a contagem de `verified` | nenhum | 140.638 | n/d (interrompido por limite de uso e retomado) | padrão do agente |
| 2026-11-16 | geospatial-climate | sonnet | 7 ferramentas, 16 fontes, 24 relações | T2 | aceito | 1 entrada `unverified`; várias páginas-índice | nenhum | 161.543 | n/d (interrompido e retomado) | padrão do agente |
| 2026-11-16 | esg-specialist | opus | 19 frameworks + revisão metodológica | T3 | aceito | baixou PDFs de normas para o diretório temporário da sessão e usou `pypdf` fora do ambiente do projeto | nenhum | 237.702 | n/d (interrompido e retomado) | padrão do agente |
| 2026-11-16 | data-engineer | opus | Revisão técnica da arquitetura e do registry | T3 | aceito | nenhum detectado | nenhum | 120.088 | 164 s | padrão do agente |
| 2026-11-16 | testing-qa | sonnet | Avaliação da suíte + 10 testes novos | T2 | aceito com correções | um dos 5 defeitos apontados era ambiguidade de regra, não de conteúdo | Architect decidiu a regra e ajustou 1 teste | 139.772 | 177 s | padrão do agente |
| 2026-11-16 | independent-auditor | opus | Auditoria das Fases 0 e 1 | T3 | aceito | nenhum detectado; 15 achados, amostra de 15 itens | nenhum | 185.436 | 548 s | padrão do agente |
| 2026-11-16 | testing-qa | haiku | Fase 1.5: execução mecânica de três comandos | T1 | aceito | nenhum | nenhum | 72.351 | 20 s | T1 → haiku por invocação (primeira execução em haiku) |
| 2026-11-16 | independent-auditor | opus | Fase 1.5: revisão das correções pós-auditoria | T3 | aceito | nenhum detectado; 11 achados, 4 importantes | nenhum | 142.167 | 251 s | padrão do agente |
| 2026-11-16 | research | sonnet | Fase 1.5: fatos do universo de comparação | T2 | aceito com ressalvas | muitos itens não verificados em fonte primária; arquivo acima do tamanho pedido; handoff gravado também dentro do arquivo | nenhum | 145.255 | 250 s | padrão do agente |
| 2026-11-18 | architect | não informado pela plataforma (sessão principal) | ADR-0010: módulo de análise contrafactual (ADR, extensão do motor, módulo, testes, documentos) | T3 | aceito com ressalvas | um teste novo com expectativa errada (mapa fixo 33,3); texto do CFA descrevia errado o nível 2 do E19; ressalva do G09 ausente; versão do motor não subiu contra o que o ADR dizia | 1 rodada de correções depois da auditoria | não informado | não informado | coordenação e implementação direta (tarefa de um só domínio, scoring) |
| 2026-11-18 | independent-auditor | padrão do agente (`config/model_routing.yaml`) | ADR-0010: auditoria do módulo contrafactual, com recomputação independente | T3 | aceito | nenhum detectado; 12 achados, 3 importantes | nenhum | 210.624 | 758 s | padrão do agente; 46 chamadas de ferramenta |
| 2026-11-19 | architect | não informado pela plataforma (sessão principal) | v0.14: conferência do retorno do grupo, motor 0.11.0, três cenários, textos, ADR-0011 proposto | T3 | aceito com ressalvas | afirmou ao usuário, antes de conferir, que o conselho certo era o de 9 membros; descreveu errado o relatório de sustentabilidade (8 nomes); escreveu que as fugitivas estavam fora para as seis; guardou material de corretora em data/raw | 1 rodada de correções depois da auditoria | não informado | não informado | implementação direta |
| 2026-11-19 | independent-auditor | padrão do agente (`config/model_routing.yaml`) | v0.14: auditoria com recomputação independente dos cenários e leitura das fontes primárias | T3 | aceito | nenhum detectado; 12 achados, 6 importantes; a reexecução regravou data/gold (V14-12) | nenhum | 250.859 | 869 s | padrão do agente; 78 chamadas de ferramenta |
| 2026-11-19 | architect | não informado pela plataforma (sessão principal) | v0.15: regra de data única na comparação com a B3 (motor 0.12.0) | T3 | rejeitado depois da auditoria (regra não adotada) | cabeçalho descrevia errado o efeito da exclusão; textos afirmavam mesma data com base em totais iguais; efeito em 2024 mal descrito | regra desligada, configuração v0.14 mantida | não informado | não informado | implementação direta |
| 2026-11-19 | independent-auditor | padrão do agente (`config/model_routing.yaml`) | v0.15: auditoria com recomputação a partir de Silver, sem executar o motor | T3 | aceito | nenhum detectado; 10 achados, 5 importantes | nenhum | não informado | não informado | padrão do agente |
| 2026-11-19 | architect | não informado pela plataforma (sessão principal) | Motor 0.13.0: pendências menores das auditorias da v0.14 e da v0.15, geradores e documentos | T3 | aceito com ressalvas | o aviso de valor alternativo órfão não chegava ao manifest e o teste correspondente era vazio (V16-01); explicação imprecisa da célula da SATS | nenhum | não informado | não informado | corrigido depois da auditoria |
| 2026-11-19 | independent-auditor | padrão do agente (`config/model_routing.yaml`) | Motor 0.13.0: auditoria com reexecução em memória e conferência da linhagem em Silver | T3 | aceito | nenhum detectado; 8 achados, 1 importante | nenhum | 231.512 | 609 s | padrão do agente; 57 chamadas de ferramenta |

Notas desta rodada:

- Tokens e tempo são os totais informados pela plataforma ao fim de cada subagente; não
  há separação entre entrada e saída. Custo monetário não é informado e não foi estimado.
- Os agentes foram executados por um agente genérico instruído a carregar o arquivo de
  `.claude/agents/`, com o modelo passado por invocação (ver `ACCEPTANCE_TEST_REPORT.md`).
- Nenhum escalonamento de modelo foi necessário.
- "Erros" lista o que quem delegou observou; a auditoria independente pode acrescentar.
