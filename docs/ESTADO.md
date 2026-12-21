# Estado — 2026-12-21

Reescrever do zero a cada PR. Máximo 40 linhas. PRs, migrations e deploy: consultar os conectores.

## Prazo
Próxima contagem oficial de equipes: **02/01/2027**. Produção congelada de 12/12 a 02/01, só correção urgente.
Plano B: contar 02/01 no fluxo antigo (já com a correção do Independente).

## Em produção
`main` com fluxo novo desde 29/10: painel do admin, contagem ao vivo, Inventory por warehouse, Audit Inventory, Auditor, assinatura no aparelho, Excel em inglês, Sentry, "Start session count", Force Close e Delete de sessão de equipes.
#134: cartões no celular; #135: visual novo + impeccable; #139: parcelas (escolher qual editar, Add por peso, excluir com PIN); #140: cartões de login em etiqueta Zebra 101 × 51 mm.

## Contagem oficial do Service Warehouse (18/12)
- Equipe fechada com 464 registros. Nenhuma exclusão chegou ao servidor: o "Save Edit" ficava ativo ao lado do PIN. Itens zerados por edição em vez de excluídos: P814, P70003, P70005, 096922, 097676. Yuri precisa revisar esses 5 no resultado.
- Quedas de conexão: Sentry com `Load failed` em `team.save` e `team.read`, com o aparelho dizendo que estava online (Wi-Fi fraco no armazém).
- Achado em 18/12: uma falha de leitura recriava a tela do contador e apagava o formulário aberto com os números digitados. Corrigido na PR urgente.

## Bug achado em 21/12 (urgente, antes de 02/01)
- Produto cuja única contagem foi excluída ("Hold to exclude") travava o "Hold to submit to admin" ("Not submitted. Refresh and try again."). Correção: migration `20261221100000_team_result_skips_excluded_counts.sql` na PR do vídeo (#142). Aplicação no banco só com autorização de Yuri.

## Em andamento
- PR urgente (exceção ao congelamento): exclusão e assinatura em pop-up, teste de 10 exclusões em dois celulares. Merge só com autorização de Yuri.
- Depois de 02/01: comentário opcional na exclusão e na reconciliação (migration, PR separada; aprovado por Yuri).
- Modo offline: aguarda decisão de Yuri (antes ou depois de 02/01). Cobertura de rede no armazém é a solução mais rápida.
- Teste manual de Yuri imprimindo na Zebra.
- Vídeo de briefing v5 (24 cenas no visual novo aprovado por Yuri: celular e laptop com telas reais, mão que toca e digita, desenhos animados, legenda em faixa própria, nenhum texto coberto) e 3 PDFs por papel: entregues para revisão de Yuri.

## Decisões pendentes de Yuri
- Tolerância em gramas e `solo_sessions.access_pin` sem uso: remover depois de 02/01.
- Rede do ambiente `countstock`: liberar um curinga `productionresultssa*.blob.core.windows.net` só pelas configurações do ambiente.
- Pendente: teste manual da #128; fechar ou apagar "Load test 03/12" e "Rehearsal 02/12" na warehouse TESTE.

## A verificar
- Teste de nove usuários: falha só no CI, logo após a largada (clique da contagem sem resposta), também antes desta PR; não reproduz no container. O teste agora registra no log o que cada celular mostra na falha.
- Pedido de término com 3 pessoas estourou o tempo em 04/12 (sessão de carga); conferir se repete.
- Idioma: 13 mensagens do banco ainda dizem "authorized" (exige migration).
- O conector da Vercel não grava variáveis (403): produção é republicada por merge na `main`.

## Backlog aprovado, não iniciado
- Bloqueio do login após PINs errados; aprovação dupla de BPU; itens desconhecidos com foto; código de barras; ajuste pós-assinatura; substituição e Independente compartilhado; transferência entre warehouses.
