# Estado — 2026-12-04

Reescrever do zero a cada PR. Máximo 40 linhas. PRs, migrations e deploy: consultar os conectores.

## Prazo
Próxima contagem oficial de equipes: **02/01/2027**. Produção congelada de 12/12 a 02/01, só correção urgente.
Plano B: contar 02/01 no fluxo antigo (já com a correção do Independente).

## Em produção
`main` com fluxo novo ligado desde 29/10: painel do admin, contagem ao vivo (equipe encerrada fica na tabela, #132), Inventory por warehouse, Audit Inventory, Auditor, assinatura no próprio aparelho, título obrigatório, Excel em inglês, Sentry, textos em inglês britânico e "Start session count" (#131). Backup diário desde 28/10.
Pendente de Yuri: teste manual da #128 (Excel do Solo, Excel de equipes e importação da aba com 5 colunas).

## Em andamento — tabelas de equipe viram cartões no celular (PR desta branch)
- No celular, a comparação e a contagem ao vivo da equipe eram tabelas largas: o botão "Enter reconciled count" do Independente ficava na última coluna, fora da tela, exigindo rolagem lateral. Agora, abaixo de `md`, cada produto é um cartão (valores dos contadores lado a lado, status e botões em largura total). Admin em tablet ou notebook segue com a tabela.
- Reconciliação do Independente no celular: sem o bloco de busca, só as diferenças (abertas primeiro) e um botão "Show N equal products"; botões de ação em azul com borda e sombra (`primary`), "Reconcile" em contorno. O botão cinza liso (`dark`) foi removido de todo o app (12 usos viraram `primary`); teste em vídeo `button-look-video.mjs` varre as telas de admin e o ensaio varre reconciliação e assinatura.
- Inventário: tabela com colunas proporcionais à tela; abaixo de 1024px rola dentro do próprio cartão. Antes tinha 1300px fixos e estourava a página em notebook de 1280px.
- Lista delimitada do Solo: a lista de resultados deixa de ser uma caixa de 320 px com rolagem própria, o texto da busca permanece após adicionar um produto e há "Add all N".

## Entregue — Force Close, Delete e leitura da tela ao vivo (#133)
- Force Close e Delete da lista de sessões não faziam nada numa sessão de equipes do fluxo novo, sem avisar. Agora: Force Close congela as equipes, tira o acesso das pessoas e guarda as contagens para o Audit Count (sem resultado oficial); Delete apaga sessão, equipes, contagens e logins, nunca uma sessão com resultado oficial. A tela mostra o erro quando falha.
- Tela ao vivo do admin relê só a equipe que mudou (antes relia todas a cada evento); a releitura completa fica no timer de 15 s, no foco e na reconexão.
- Migration `20261204100000_team_session_force_close_delete.sql`: aplicação manual só com autorização de Yuri. Depois dela, Yuri fecha ou apaga "Load test 03/12" e "Rehearsal 02/12" na warehouse TESTE pela própria tela.

## Teste de carga de 03/12 (produção, warehouse TESTE, autorizado por Yuri)
- Contagem com 15 equipes e 45 aparelhos: sem erro e sem perda. Encerramento simultâneo: o pool de conexões do plano gratuito esgotou e o app ficou indisponível de 15:55 a 16:02 UTC. Causa principal: a repetição agressiva do próprio script, não o uso real.
- `tests/load/team-finish-load.mjs` não deve rodar em produção sem nova autorização; `LOAD_SERIAL=1` roda uma equipe por vez.
- Plano gratuito do Supabase: sem cota diária ou semanal de requisições; cotas mensais (2 milhões de mensagens de tempo real, 5 GB de saída) e 200 conexões de tempo real. Projeto pausa após 7 dias sem uso.

## Decisões pendentes de Yuri
- Tolerância em gramas e `solo_sessions.access_pin` sem uso: remover depois de 02/01.
- Título da sessão fora do Auditor, das telas dos contadores e do nome do Excel: só se Yuri pedir.

## A verificar
- Pedido de término da Equipe 1 da sessão de carga estourou o tempo em 04/12 com 3 pessoas; Yuri atribui a teste interrompido. Conferir se repete num ensaio normal.
- Idioma: 13 mensagens do banco ainda dizem "authorized" (exige migration).
- O conector da Vercel não grava variáveis (403): produção é republicada por merge na `main`.
- Sessão nova deste projeto: escolher o ambiente `countstock`.

## Backlog aprovado, não iniciado
- Bloqueio do login após PINs errados (não por IP); aprovação dupla de BPU; itens desconhecidos com foto; código de barras; ajuste pós-assinatura; substituição e Independente compartilhado; transferência de produto entre warehouses.
