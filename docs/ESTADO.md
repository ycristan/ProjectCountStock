# Estado — 2026-12-31

Reescrever do zero a cada PR. Máximo 40 linhas. PRs, migrations e deploy: consultar os conectores.

## Prazo
Próxima contagem oficial de equipes: **02/01/2027**. Produção congelada de 12/12 a 02/01, só correção urgente. Plano B: contar no fluxo antigo.
- 31/12: 29 não estocáveis apagados do BDS Main. Yuri importou a planilha nova (2.300 itens; regras em DECISOES); o banco confere com ela. 32 códigos antigos ficaram inativos, 30 deles duplicados sem o zero à esquerda (ex.: 52/0052).

## Telas de contagem no iPhone: corrigido em produção (31/12)
- Barras paravam no meio da tela e produtos apareciam em branco. Yuri testou no iPhone e autorizou. Se algo der errado em 02/01: voltar ao deploy de 26/12 na Vercel (sem migration).
- "Hold to finish" agora fica no fim da página, só com a busca vazia. O vídeo de briefing v5 e o PDF dos contadores ainda mostram a tela antiga.
- "Pre Count Snack Side": Yuri precisa revisar os 19 registros com zero, entre eles o produto 16, salvo durante a gravação de tela.
- Depois de 02/01: no Solo contado pelo próprio admin ("Myself"), a barra de baixo continua presa à tela no celular.

## "Hold to finish" travava: corrigido em produção (26/12)
- Se algum celular ficar preso em 02/01: recarregar a página e segurar o botão de novo. Três sessões "Full test" de 26/12 ficaram na TESTE; duas têm resultado oficial e não podem ser apagadas.

## Contagem oficial do Service Warehouse (18/12)
- Equipe fechada com 464 registros. Nenhuma exclusão chegou ao servidor. Itens zerados por edição em vez de excluídos: P814, P70003, P70005, 096922, 097676. Yuri precisa revisar esses 5 no resultado.
- Quedas de conexão por Wi-Fi fraco no armazém. Cobertura de rede é a solução mais rápida.

## Depois de 02/01
- Backup diário do banco falha desde 17/11, na conferência de restauração (coluna nova do Auth). Yuri decidiu corrigir só depois da contagem oficial.
- Demais achados da análise de 26/12 (PINs visíveis entre colegas no fluxo antigo, dependências com alerta de segurança): também depois.
- Atualizar o projeto Supabase (API nova) só depois do backup consertado, com horário marcado e testes na versão nova.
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
