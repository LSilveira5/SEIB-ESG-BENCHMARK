# Registro de permissões de uso de dados

Registro das autorizações dadas pelo usuário. Autorização de uso interno **não** é
permissão de redistribuição pública nem de publicação de dados comerciais.

| Data | Origem da confirmação | Escopo | O que autoriza | O que não autoriza |
|---|---|---|---|---|
| 2026-11-16 | Mensagem do usuário na sessão ("tudo liberado, foi do factset mesmo") | Lotes exportados manualmente do FactSet e entregues ao projeto (zip da Smart Fit; pasta "Concorrentes") | Uso de todo o conteúdo no SEIB, inclusive transcrições, notícias e relatórios de participação | Automação ou raspagem da Workstation (CLAUDE.md, regra 1); redistribuição; versionamento no git |
| 2026-11-16 | Instrução "Aceleração do desenvolvimento" | Documentos oficiais públicos das companhias | Download individual e armazenamento para uso interno | Download em massa; contorno de bloqueios; redistribuição |
| 2026-11-17 | Instrução "Ciclo 2", §2 | **Todos os dados e materiais atualmente disponíveis para o projeto**, inclusive os disponibilizados via FactSet | Uso interno no SEIB (coleta, armazenamento em `data/`, extração de observações, scoring, relatórios internos) | Redistribuição pública; publicação de dados comerciais; qualquer uso fora do projeto |

Consequências:

- O achado B-6 da auditoria de 2026-11-17 (documentos armazenados de fontes com
  `storage_permission: unknown`) fica respondido para **uso interno**: o usuário assumiu a
  decisão. Os campos do Source Registry continuam registrando o que os termos de cada
  fonte dizem (ou `unknown`); a autorização do usuário não muda o que a fonte permite a
  terceiros.
- Fontes cujos termos restringem o uso (The Gym Group: uso pessoal e não comercial; PRI:
  reprodução só com consentimento; McKinsey via EBSCO: uso individual) seguem marcadas
  assim, e nada delas é redistribuído.
- Todo material entregue pelo usuário entra com `restriction_level: restricted`, em
  `data/restricted/` ou `data/inbox/`, fora do git.
- Relatórios e interfaces do projeto são de uso interno. Antes de citar dados ou
  documentos de terceiros no relatório do CFA Research Challenge, as regras da competição
  e as licenças devem ser conferidas pelo usuário.
- LSEG continua sem confirmação de acesso.
