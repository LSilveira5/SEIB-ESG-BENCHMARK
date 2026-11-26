# Resposta à auditoria independente de 2026-11-17

Relatório: [`../audits/2026-11-17-fase-2-piloto.md`](../audits/2026-11-17-fase-2-piloto.md).
Decisões do `architect`; correções executadas pelos responsáveis de cada domínio.

| Achado | Decisão | Estado |
|---|---|---|
| C-1 (crítico) — pilar G das academias só fecha com G07 empatado | Aceito. `drop_if_all_tied` passa a valer para mapas fixos (`pilot_v0.2.yaml`). Consequência assumida: o pilar G de 2025 volta a "insuficiente" e o ciclo 1 **não tem nota de pilar nem ranking** no grupo de academias. O ranking de governança divulgado antes da auditoria fica retirado | Corrigido e testado (2026-11-17) |
| B-1 (crítico) — ano da composição de conselho na B3 | Aceito. Composição de administradores do FRE passa a ser atribuída pela data de entrega da versão, com janela de 6 meses após o exercício (`board_snapshot_rule`); empregados seguem o ano de referência | Corrigido e testado (2026-11-17) |
| C-2 — Smart Fit com valores diferentes de conselho por grupo | Aceito. Depois de B-1 os dois grupos devem usar a composição de 31/12; o G03 de 2025 da tabela harmonizada (FRE de 25/05/2026) será revisto na v0.3 pelo `esg-specialist` | Pendente (v0.3) |
| C-3 — configuração alterada sem nova versão | Aceito. Nova versão em arquivo novo (`pilot_v0.2.yaml`); `pilot_v0.1.yaml` marcado como substituído. Regra daqui em diante: nenhuma edição no lugar em `config/scoring/` | Feito |
| C-4 — afirmações dos exports sem sustentação | Aceito | Corrigido e testado (2026-11-17) |
| C-5 — verificação dos derivados | Aceito: derivado herda o pior estado de verificação dos insumos | Corrigido e testado (2026-11-17) |
| B-2 — derivações do scoring em Silver | Aceito: derivações da tabela harmonizada passam a viver em Gold | Corrigido e testado (2026-11-17) |
| B-3 — conflito marca versão divergente como vigente | Aceito | Corrigido e testado (2026-11-17) |
| B-4 — reapresentação de documento mais antigo fora de Silver | Aceito | Corrigido e testado (2026-11-17) |
| B-5 — contrato desatualizado; lote FactSet sem manifesto | Aceito. Contrato §6.9 e §9 a atualizar; manifesto de origem do lote em `data/restricted/` a criar; `source_id` próprio para o canal FactSet a decidir com o usuário | Pendente |
| B-6 — fontes com permissão `unknown` e documentos armazenados | Depende do usuário (ratificar armazenamento interno; The Gym Group restringe a uso pessoal não comercial) | Pendente do usuário |
| B-7 — teste de guarda fraco | Aceito: teste deve impedir importação cruzada e escrita do scoring em Silver | Pendente (`testing-qa`) |
| B-8 — verificação não idempotente; `validate` grava arquivos | Aceito | Corrigido e testado (2026-11-17) |
| Parte A — 2 atribuições de indicador rejeitadas (TGG S15; Xponential G20) | As versões ficam rejeitadas; os valores devem ser reclassificados pelo coletor (S35 e G-controles) no próximo ciclo | Pendente |

Processo: a árvore mudou durante a auditoria porque a harmonização v0.2 e a correção do
motor rodaram em paralelo. No próximo ciclo o objeto é congelado antes (commit autorizado
pelo usuário ou cópia com hashes) e nada roda em paralelo à auditoria.

## Estado após as correções (2026-11-17)

- `uv run pytest`: 245 passed, 1 xfailed. Execução real com `pilot_v0.2.yaml` (0.2.0) e
  `harmonized_inputs_v0.2.yaml`: 49 derivações em Gold, nenhuma escrita em Silver.
- Leituras confirmadas pelo `architect`: (C-1) indicador retirado por empate mantém o peso
  na base do pilar e não soma nota nem cobertura — é o que reproduz a conta do auditor
  (2 de 5 = 40%); (B-1) para o exercício Y vale a versão do FRE mais recente entregue entre
  30/06/Y e 30/06/Y+1.
- Resultado oficial do grupo de academias: nenhum pilar com nota em 2024 ou 2025; sem
  ranking. Grupo B3: "Governança (conselho) — parcial" em 2024 e 2025.
- As correções não foram reauditadas. Pendentes: C-2 (tabela harmonizada v0.3), B-5, B-6,
  B-7 e nova versão do arquivo de regras da B3, cujo texto ainda descreve a regra antiga.
