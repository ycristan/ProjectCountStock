# Estado — 2026-12-07

Reescrever do zero a cada PR. Máximo 40 linhas. PRs, migrations e deploy: consultar os conectores.

## Prazo
Próxima contagem oficial de equipes: **02/01/2027**. Produção congelada de 12/12 a 02/01, só correção urgente.
Plano B: contar 02/01 no fluxo antigo (já com a correção do Independente).

## Em produção
`main` com fluxo novo desde 29/10: painel do admin, contagem ao vivo, Inventory por warehouse, Audit Inventory, Auditor, assinatura no aparelho, Excel em inglês, Sentry, "Start session count" (#131), Force Close e Delete de sessão de equipes (#133, migration aplicada em 04/12).
#134 (07/12): no celular, comparação e contagem ao vivo da equipe viram cartões; reconciliação do Independente sem busca, só diferenças; botão cinza liso removido do app; inventário sem estourar a página em 1280px; busca do Solo com "Add all".
Pendente de Yuri: teste manual da #128 (Excel do Solo, Excel de equipes e importação da aba com 5 colunas); fechar ou apagar "Load test 03/12" e "Rehearsal 02/12" na warehouse TESTE.

## Em andamento — impeccable no lugar de frontend-design (PR desta branch)
- Skill copiada para `.claude/skills/impeccable`, sem hooks e sem telemetria; `CLAUDE.md` passa a exigir modo Operate e lista as regras de tela que a CI reprova.
- Detector da impeccable roda nas telas de admin renderizadas (notebook e tablet), via porta DevTools, só relatando: `design-findings.json` no artefato `test-videos`.
- Próximo: lista P0–P3 dos achados para Yuri; corrigir antes de 12/12 o que afeta as telas da contagem de 02/01; estender a varredura às telas de celular (contador, Independente) pelo ensaio; tornar o detector bloqueante quando zerar.

## Teste de carga de 03/12 (produção, warehouse TESTE, autorizado por Yuri)
- 15 equipes e 45 aparelhos: sem erro e sem perda. Encerramento simultâneo esgotou o pool de conexões do plano gratuito (15:55 a 16:02 UTC), principalmente pela repetição agressiva do script.
- `tests/load/team-finish-load.mjs` não roda em produção sem nova autorização; `LOAD_SERIAL=1` roda uma equipe por vez.
- Plano gratuito do Supabase: cotas mensais (2 milhões de mensagens de tempo real, 5 GB de saída), 200 conexões de tempo real; pausa após 7 dias sem uso.

## Decisões pendentes de Yuri
- Tolerância em gramas e `solo_sessions.access_pin` sem uso: remover depois de 02/01.
- Título da sessão fora do Auditor, das telas dos contadores e do nome do Excel: só se Yuri pedir.
- Rede do ambiente `countstock`: o GitHub serve artefatos de vários hosts `productionresultssa*.blob.core.windows.net`; liberar um curinga só pelas configurações do ambiente.

## A verificar
- Pedido de término da Equipe 1 da sessão de carga estourou o tempo em 04/12 com 3 pessoas; conferir se repete num ensaio normal.
- Teste de nove usuários falhou uma vez (07/12) com a busca do contador vazia logo após o início da contagem; passou na execução seguinte. Se repetir, investigar a remontagem da busca na troca de fase.
- Idioma: 13 mensagens do banco ainda dizem "authorized" (exige migration).
- O conector da Vercel não grava variáveis (403): produção é republicada por merge na `main`.

## Backlog aprovado, não iniciado
- Bloqueio do login após PINs errados (não por IP); aprovação dupla de BPU; itens desconhecidos com foto; código de barras; ajuste pós-assinatura; substituição e Independente compartilhado; transferência de produto entre warehouses.
