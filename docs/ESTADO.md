# Estado — 2026-12-26

Reescrever do zero a cada PR. Máximo 40 linhas. PRs, migrations e deploy: consultar os conectores.

## Prazo
Próxima contagem oficial de equipes: **02/01/2027**. Produção congelada de 12/12 a 02/01, só correção urgente.
Plano B: contar 02/01 no fluxo antigo (já com a correção do Independente).

## Urgente, antes de 02/01: "Hold to finish" trava
- Teste em produção de 26/12 (warehouse TESTE, 9 telas): quando dois contadores da mesma equipe terminam quase juntos, um celular fica preso por 2 minutos ou mais. O "Reject" do Independente também trava. Terminando um por vez, o fluxo inteiro passou, até o Excel.
- Correção: migration `20261226210000_stale_screen_conflict_code.sql` e o app, na mesma PR. Aplicar a migration primeiro e depois publicar o app; as duas só com autorização de Yuri.
- Sem a correção em 02/01: um contador termina por vez, o Independente só aceita ou rejeita depois que todos terminarem, e celular preso se resolve recarregando a página.
- Depois de publicar: repetir na TESTE o término simultâneo.

## Contagem oficial do Service Warehouse (18/12)
- Equipe fechada com 464 registros. Nenhuma exclusão chegou ao servidor. Itens zerados por edição em vez de excluídos: P814, P70003, P70005, 096922, 097676. Yuri precisa revisar esses 5 no resultado.
- Quedas de conexão por Wi-Fi fraco no armazém. Cobertura de rede é a solução mais rápida.

## Depois de 02/01
- Backup diário do banco falha desde 17/11, na conferência de restauração (coluna nova do Auth). Yuri decidiu corrigir só depois da contagem oficial.
- Demais achados da análise de 26/12 (PINs visíveis entre colegas no fluxo antigo, dependências com alerta de segurança): também depois.
- Comentário opcional na exclusão e na reconciliação (migration, PR separada; aprovado por Yuri).

## Decisões pendentes de Yuri
- Modo offline: antes ou depois de 02/01.
- Tolerância em gramas e `solo_sessions.access_pin` sem uso: remover depois de 02/01.
- Testes manuais: impressão na Zebra e a #128. Vídeo de briefing v5 e 3 PDFs por papel: na `main`, entregues a Yuri.

## A verificar
- Reabrir um produto menos de 1 segundo depois de um "Add" pode abrir a edição sem perguntar qual contagem (visto pelo robô em 26/12, não investigado).
- Teste de nove usuários: falha rara só no CI, logo após a largada; não reproduz no container.
- Idioma: 13 mensagens do banco ainda dizem "authorized" (exige migration).
- O conector da Vercel não grava variáveis (403): produção é republicada por merge na `main`.

## Backlog aprovado, não iniciado
- Bloqueio do login após PINs errados; aprovação dupla de BPU; itens desconhecidos com foto; código de barras; ajuste pós-assinatura; substituição e Independente compartilhado; transferência entre warehouses.
