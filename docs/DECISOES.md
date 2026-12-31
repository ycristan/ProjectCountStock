# Decisões do projeto

Registro de decisões e do motivo. **Só acréscimos**, no fim do arquivo: data, decisão, motivo (2 a 5 linhas). Evidências de teste ficam nas PRs.
Consolidado em 2026-10-05 a partir de `docs/`, `.claude/memory/` e das branches das PRs #68, #71, #72, #73 e #74.

## Processo
- GitHub é a fonte de verdade; toda mudança por branch + PR; merge com squash e só com autorização explícita de Yuri naquela vez (já houve dois merges não autorizados, incluindo o rebrand da PR #53, revertido).
- Yuri define o negócio; o agente decide e executa a parte técnica e explica em português simples.
- Após aprovar uma entrega, o agente segue sem pedir "continue". Para só por decisão de negócio nova, acesso, custo ou autorização de produção.
- Toda entrega declara se há teste manual e, se houver, exatamente o que testar. Testes técnicos rotineiros não são transferidos para Yuri.
- Nada de clone, arquivos, tokens ou variáveis do projeto no computador de Yuri. Exceção única (2026-09-18): backup local com pg_dump, autorizado por Yuri; nunca enviar backup ao repositório ou a Actions.

## Banco de dados e segurança
- Toda mudança de schema, RLS ou função vira migration versionada; a PR diz se há aplicação manual.
- Autorização pela tabela protegida `app_user_access` (pode ter mais de um papel por usuário). `user_metadata` só guarda apresentação, como nome.
- `service_role` só depois da conferência de autorização no servidor.
- Inventário com histórico é desativado, nunca excluído.
- Advisor: proteção contra senhas vazadas segue desativada (não alterada); aviso INFO de `app_user_access` sem policies é esperado (acesso só por funções protegidas). Não abrir acesso para sumir com o aviso.
- Backup de 2026-09-18 foi lido integralmente por pg_restore, mas nunca restaurado em banco separado: não afirmar recuperação testada. Não fazer `restore --clean` em produção nem reverter código às cegas depois de cadastrar outras warehouses.

## Solo
- Contador solo usa conta fixa administrada em Configurações, com login 2-PIN. Login por cookie/PIN foi abandonado; não reintroduzir sem nova especificação.
- Proteções publicadas na PR #69 (2026-09-15): registros solo encerrados imutáveis, lista iniciada fechada, BPU bloqueado durante solo aberto.

## Inventory e Warehouses (2026-09-14 a 2026-09-17)
- Contrato completo em [INVENTORY_WAREHOUSES.md](./INVENTORY_WAREHOUSES.md). PR #65 tinha regras superadas e foi fechada sem merge.
- Uma planilha por warehouse; WHS obrigatório e único no arquivo; a importação afeta só aquela warehouse, inclusive a inativação de ausentes.
- Warehouses dinâmicas (não só Main/Service); nome novo exige confirmação do admin. ID interno estável permite renomear sem perder histórico. Comparação de WHS ignora só maiúsculas e espaços nas pontas.
- Brand Code globalmente único. Sessão escolhe a warehouse e só vê os produtos dela.
- 13 cabeçalhos fixos, em qualquer ordem: Brand Code, Brand Name, Category, Category1, BPU, Pallet Size, Weight AVG, BIN Location 1–4, Status, WHS. Weight AVG em gramas.
- Planilha inválida é rejeitada inteira, nunca importada em parte. Duplicatas exigem escolha explícita da linha. Arquivo vazio não desativa tudo.
- Importação em uma única transação, com autorização admin e revalidação no banco; qualquer erro reverte tudo.
- Transferência de produto entre warehouses bloqueada com sessão ativa na origem ou destino.
- BPU corrigido durante contagem: exige duas aprovações de admin, recalcula registros da sessão aberta sem recontagem física; fechados nunca mudam. **Ainda não implementado**: hoje edição de BPU fica bloqueada com equipe ou solo aberto.
- Lista fechada iniciada não recebe produtos novos, nem por admin.
- Exportação: ZIP com uma planilha por warehouse, ativos e inativos, com Status e WHS. Template Excel de upload disponível para download no app.

## Publicação da PR #70 (2026-09-18)
- Merge autorizado por Yuri; migration `warehouse_inventory_import` aplicada pelo conector. Produtos e sessões existentes associados a Main, com hashes de 14 tabelas idênticos antes e depois.

## Incidente de identidade de warehouse (2026-09-24, PR #75)
- O upload "BDS Main Warehouse" criou uma identidade nova e moveu só os códigos presentes; os ausentes ficaram em Main (criado pela migration, não por upload de Yuri). Isso escondia inativos na busca (caso Kinder: 9888 ativo; 9816, 9767, 6152, 2746, 1231 e 1213 inativos).
- Correção: criar warehouse nova é rejeitado se a planilha tiver Brand Code já cadastrado. Renomear deve preservar o ID.
- Recuperação aplicada com `supabase/maintenance/recover-split-inventory.sql` (padrão ROLLBACK, `apply=true` só com aprovação). Main ficou vazio e preservado por histórico; seletor de sessão omite warehouses sem produtos.
- Quatro sessões de teste foram encerradas com autorização de Yuri, sem apagar ou recalcular contagens.

## PINs e perfil Independente (2026-09-21, PR #72, não publicada)
- PIN de equipe e PIN pessoal continuam com 4 dígitos. Senha interna do Auth é derivada do par de PINs: atende a política do Auth, mas NÃO aumenta segurança nem substitui limite de tentativas. Nunca aparece no cliente ou em logs.
- Login tenta a senha derivada e, só em `invalid_credentials`, a senha PIN legada. Não redefinir credenciais existentes.
- Regressão vinda da PR #63: busca, layout e reconciliação ainda liam papel/equipe de `user_metadata`; contas novas caem na tela de lançamento e o Independente vê "Finalise". A correção usa identidade protegida, manda o Independente para `/monitor` e bloqueia lançamento inicial dele no servidor e na RLS.
- A PR #74 incorporou essas correções (sem o bloqueio total de busca do Independente, que contraria R02).

## Fluxo de equipes (2026-09-21 em diante)
- Contrato aprovado em [TEAM_COUNT_FLOW.md](./TEAM_COUNT_FLOW.md); substitui, para o novo fluxo, a contagem tripla fixa, a tolerância em gramas, o admin iniciando conciliação, o encerramento conjunto e a rejeição de todos os registros de quem saiu.
- Novo fluxo é opt-in por equipe; sessões legadas não são convertidas. Não manter dois fluxos completos indefinidamente.
- Resultados de equipe assinada são imutáveis, inclusive frente a correções posteriores de BPU ou cadastro.
- Autoria sempre derivada de `auth.uid()` e vínculo protegido, nunca de parâmetro ou metadata. Pedido, decisão e evento gravados na mesma transação; retry idempotente por UUID; revisão esperada impede decisão sobre tela desatualizada.
- Eventos de finalização não guardam quantidades, PINs nem motivo livre. Contador lê só os próprios eventos.
- Versões de resultado são seladas por revisão; só uma versão completa da revisão atual vai para assinatura; cancelar antes da primeira confirmação preserva a versão antiga.
- Sem limite máximo de participantes (3/4/5 são cenários de teste). Cadastro: Auth provisionado fora da transação com recuperação do mesmo pedido; nada parcial é publicado e nenhum cartão sai antes de completar.
- Seleção da lista delimitada Solo mostra Active e Inactive como a busca de contagem, ambos selecionáveis.
- Monitor distingue ausência, zero explícito, igualdade e diferença provisória; não resolve conciliação automaticamente. Poll de segurança de 15 s complementa o Realtime.

## Memória e laboratório (2026-10-05)
- Memória única em `docs/` na `main`; `CLAUDE.md` só importa `AGENTS.md`; `.claude/memory/`, handoffs e diários de estado removidos. Motivo: três memórias concorrentes se contradiziam e enganavam agentes novos.
- Laboratório no Codespace abandonado (cerca de 10 commits sem chegar a um servidor estável). Validação ponta a ponta passa a ser feita pelo agente em banco descartável, com prints e logs como evidência.

## Limpeza de sobras (2026-10-05)
- Removida a interface de admin antiga em `app/(admin)/` (rotas `/sessao`, `/inventario`, `/upload` fora da proteção `/admin` do `proxy.ts`; os dados já eram protegidos por `isAdmin()`), stubs `export {}`, `ProgressoClient` sem uso, logo do rebrand (`NextChainMark`) e ações legadas `uploadInventory` / `buscarInventarioParaDownload`. Motivo: superfície morta que confundia agentes e Yuri.
- Telas de admin só existem sob `/admin`.
- Branches antigas são apagadas pela automação manual `cleanup-branches.yml` (Actions → Run workflow), disparada por Yuri: simula por padrão, só apaga com `APAGAR` e nunca toca a branch padrão nem branches com PR aberta. Motivo: o ambiente do agente só pode gravar na própria branch. O GitHub apaga automaticamente a branch de cada PR mergeada.

## Prazo da contagem de 02/01/2027 (2026-10-05)
- Datas-limite: fluxo novo em produção até 27/11; contagem simulada com pessoas reais até 11/12; congelamento de 12/12 a 02/01. Motivo: blocos restantes são os mais delicados e fim de ano é janela ruim para publicar.
- Plano B: sem fluxo novo pronto em 27/11, publicar só a correção do Independente no legado e contar 02/01 no fluxo antigo. A sessão de equipes aberta desde 01/10 é de teste.

## Agente único (2026-10-05)
- O projeto passa a ter um único agente (Claude). `AGENTS.md` foi incorporado ao `CLAUDE.md` e removido; o CI recusa a volta de `AGENTS.md`. O trabalho útil do agente anterior é absorvido por revisão, sem menções a ele nos documentos.

## Auditoria da base do fluxo de equipes (2026-10-05)
- Base mantida, sem reescrita: autorização no banco, retry idempotente e histórico estão corretos e testados. O cadastro de equipes é mais complexo do que o necessário, mas fica; nenhum mecanismo desse porte nos blocos 5–12.
- Correções aprovadas para os próximos blocos: carregar o inventário uma vez e recarregar só as contagens; tela de equipe com o mesmo seletor "Add to Count / Edit Count" das telas atuais; monitor em `cases+units`; conferir o limite de tentativas de login do Supabase (PIN de 4 dígitos).
- Pesagem: guardar peso bruto, número de caixas e rodadas de cada lançamento por peso. Esses dados e o histórico de edições aparecem num menu admin "Audit Count", que exporta tudo o que cada pessoa lançou.
- PR só de documentação pode ser mergeada pelo agente após CI verde. Motivo: tirar de Yuri aprovações sem risco.

## Correção: dados da pesagem (2026-10-05)
- O legado nunca guardou peso bruto nem número de caixas (as colunas não existem no banco; o schema antigo da memória estava errado). Guardar esses dados é funcionalidade nova, não regressão do fluxo novo; aguarda confirmação de Yuri.
## Revisão das regras do fluxo de equipes (2026-10-05)
- Tolerância de peso: 2% da maior quantidade (mínimo 1 unidade), no lugar de 50% do BPU; o Independente escolhe qualquer valor ou concilia. Motivo: erro de balança é proporcional ao peso, e "aceitar o maior" inflava o estoque.
- Substituição de contador (R09) e Independente compartilhado (R10) adiados: raros e caros para o prazo. Fica só "contador ausente" marcado pelo Independente (R08), senão a equipe trava.
- Assinatura por PIN + nome completo; desenho é melhoria futura. Ativo não contado só vira zero após confirmação do admin na lista de não contados. Erro após assinatura: ajuste separado por dois admins, sem editar o original (depois de 02/01).
- PIN de 4 dígitos mantido (poucas equipes, contas revogadas ao fim); só conferir o limite de tentativas do Supabase. QR Code futuro traz praticidade, não mais segurança: carrega a mesma credencial.

## Sessão de teste e pesagem (2026-10-05)
- Sessão de equipes de teste aberta desde 01/10 (sem equipes nem contagens) encerrada em produção com autorização de Yuri.
- Aprovado guardar peso bruto, número de caixas e rodadas de cada lançamento por peso no fluxo novo, para o Audit Count.

## Bloco 7 e dados da pesagem (2026-10-05)
- Contagem conciliada do Independente fica em registro próprio, só de acréscimo; as contagens dos contadores nunca mudam. Vale a última por produto e todas ficam guardadas. Motivo: rastreabilidade para o Audit Count.
- Envio ao admin só com todos os produtos resolvidos (igual, valor escolhido na tolerância ou conciliado); o resultado selado é criado na mesma transação.
- Pesagem: o banco recalcula a quantidade a partir das rodadas (caixas e peso bruto), da tara e do peso por unidade e recusa divergência. Fração de 0,7 ou mais sobe, calculada com 6 casas: o formulário arredondava para baixo alguns casos de 0,7 exato (1.070 g / 100 g dava 10, não 11), defeito que também atinge Solo e legado.

## Bloco 8 — revisão do admin (2026-10-07)
- Admin aceita o resultado selado (a equipe passa à coleta de assinaturas, R11) ou devolve produtos que a equipe contou; cada decisão guarda o admin, a versão e a hora, só de acréscimo. Dois admins ao mesmo tempo: vale o primeiro, o segundo recebe "a equipe mudou".
- Na rodada de recontagem só os produtos devolvidos aceitam novo valor; os demais mantêm o resultado e ficam sem nova escolha de tolerância. O valor oficial de um produto devolvido é a última recontagem da última rodada que o incluiu. Motivo: R07 ("itens não selecionados permanecem preservados").
- Cada reenvio gera nova versão selada; as anteriores ficam guardadas para o Audit Count.

## Bloco 11 — assinaturas, ausências e encerramento (2026-10-08)
- Assinatura por PIN na tela da coleta: o servidor entra com o PIN da própria pessoa e é a sessão dela que grava a assinatura. Motivo: o banco confere quem assinou, sem confiar na tela de quem coleta.
- Contador que sai durante a contagem (R08): o Independente marca, com motivo; o acesso é revogado e as contagens dele continuam valendo. Na assinatura, o Independente formaliza a ausência com o próprio PIN.
- Independente ausente: o admin registra o motivo, e a ausência só conta depois que uma testemunha confirma: um contador presente, com o PIN dele, ou um admin (pode ser o mesmo que registrou).
- Cancelar a coleta antes da primeira confirmação volta à revisão e sela de novo o mesmo resultado; a primeira confirmação congela a equipe; a última encerra e revoga todos os acessos na mesma transação.

## Credenciais por PIN (2026-10-07)
- O admin vê os PINs de propósito: precisa imprimir os cartões. Não é falha; o cuidado é não copiar PINs em documentos, commits, logs, PRs ou Sentry.
- Formato do PIN mantido até 02/01 (código de equipe com letras e teclado de 8 letras rejeitados: o teclado reduz as combinações e a troca mexe em login, cadastro e cartões perto do prazo).
- Ao encerrar a equipe, os logins dela são desativados, não só o acesso aos dados.
- Limite de tentativas do Supabase para login por senha: 1.800 por hora por endereço, não ajustável; como o login passa pelo servidor, todos contam como um endereço. Proteção própria do sistema contra tentativas erradas fica proposta para decisão de Yuri.

## Ativos não contados (2026-10-07)
- Ativo que nenhuma equipe contou significa não encontrado na warehouse. O admin só precisa dar ciência: um clique para a lista inteira, com registro de quem e quando. Sai o "mandar contar" (não havia quem contasse depois de todas as equipes encerradas).
- No Excel saem com 0 e a marcação "não contado" (opção A). Motivo: sem a linha, o estoque antigo do item continuaria no sistema da empresa.
- A lista vem ordenada por BIN para deixar visível um corredor inteiro esquecido, já que a divisão de corredores entre equipes não fica no sistema.
- Bloqueio do login após PINs errados: adiado por Yuri, não urgente; fica no backlog.

## Bloco 12 — fechamento, Excel e Audit Count (2026-10-07)
- Colunas do Excel final aprovadas por Yuri: uma aba por equipe (cada contador, conciliado, final e como resolveu), Consolidado só com o final de cada equipe, total e "Not counted", e Template Import Reconc idêntico ao atual.
- A ciência da lista de não contados congela o consolidado e fecha a sessão na mesma operação; se a lista mudou desde que o admin a viu, o sistema pede para revisar de novo.
- Audit Count é um item do menu admin com uma planilha por sessão: todas as contagens e versões substituídas, pesagens, conciliações, recontagens, decisões, ausências e assinaturas. Admins aparecem pelo e-mail; membros de equipe pelo nome (o login deles contém PINs e nunca é exibido).

## Correção do Independente separada da #79 (2026-10-07)
- Yuri aprovou publicar a correção do Independente no legado sozinha, sem esperar a #79. Motivo: a correção não pode depender da PR grande, e o Plano B precisa dela.
- A #79 corrigia só busca, layout e finalização; conciliação do contador, telas do admin e Excel final do legado continuavam lendo papel e equipe do `user_metadata`. A correção separada cobre todos esses pontos e repete a trava do banco que impede o Independente de lançar contagem inicial.
- Ao reabrir a #79 sobre a `main`, tirar dela as políticas `independent_no_initial_*` (já estarão na migration da correção).

## Ferramentas do agente (2026-10-15)
- Ponytail fica copiado no repositório (`.claude/skills/`, commit de origem no LICENSE): plugin instalado no computador de Yuri não carrega em sessão na nuvem.
- `.claude/settings.json` pede confirmação antes de aplicar migration, rodar SQL no Supabase, fazer merge de PR ou enviar para a `main`. Motivo: essas regras eram só texto e dependiam do agente lembrar.
- CI passa a rodar typecheck e lint em toda PR. O Next 16 removeu `next lint` e o lint durante o build; desde então nada checava o código além do build da Vercel.
- CLI do Supabase no CI fixada em 2.120.0 (a usada no último CI verde). Atualizar de propósito, numa PR própria.

## Proteção da `main` (2026-10-16)
- Ruleset `Main` no GitHub: só entra por PR com squash, sem aprovação obrigatória, checks `Typecheck and lint` e `memory` verdes, sem apagar a branch, lista de exceções vazia. Motivo: a trava local de push só pegava uma forma de escrever o comando; o servidor bloqueia qualquer caminho (git, conector, outro agente).
- Saem do `.claude/settings.json` as regras de push para a `main` (autorizado por Yuri); ficam as confirmações de migration, SQL e merge. O agente não altera as próprias permissões sem autorização explícita.
- Só são obrigatórios checks que rodam em toda PR: checks com filtro de pasta travariam PRs que não tocam essas pastas. Renomear um check obrigatório exige atualizar o ruleset na mesma hora.

## Aviso de lint reprova PR (2026-10-16)
- `npm run lint` roda com `--max-warnings 0`. Motivo: avisos como `react-hooks/exhaustive-deps` costumam ser bugs reais e passavam despercebidos. Corrigir o aviso; `eslint-disable` só com motivo escrito ao lado.
- Na data, a `main` e a #79 tinham um único aviso cada, o mesmo (tela de Combinação), corrigido nesta mudança.

## Migrations da #79 com data nova (2026-10-21)
- As 9 migrations do fluxo novo passam a ter data 20261021 (mesma ordem de antes), depois da última aplicada em produção (20261007120000). Motivo: com data antiga, a ferramenta do Supabase as trataria como fora de ordem.
- Saem da `reconcile_legacy_team_pin` as políticas `independent_no_initial_*`; ficam só na migration da #85, já aplicada.
- O teste de atualização do fluxo de equipes no CI parte do estado real de produção (20261007120000), e não mais de 20260917073526.
- Job do banco no CI fixado em `ubuntu-24.04`: o `ubuntu-latest` passou a ser 26.04, onde o Playwright 1.58.2 não instala o navegador. Atualizar Playwright e sistema juntos, numa PR própria.

## Migrations do fluxo novo aplicadas em produção (2026-10-21)
- Yuri autorizou aplicar as 9 migrations. Estrutura de produção conferida antes e depois contra o teste local: idêntica, sem nenhum dos 332 itens antigos alterado.
- O conector do Supabase trava (60 s, sem gravar nada) em qualquer comando com `drop`. Por isso a `team_flow_weighing` e a `team_flow_signatures` entraram em partes, e as remoções (versões antigas de `save_team_count` e troca de `team_admin_reviews_decision_check`) ficaram para o editor SQL do Supabase.
- Autorização de Yuri vale para a entrega inteira; o agente só para por decisão de negócio nova ou para ligar o fluxo para usuários.

## Sessões novas só no fluxo novo (2026-10-22)
- Yuri decidiu: com `TEAM_SETUP_ENABLED` ligado, toda sessão nova de equipes usa só o fluxo novo. Sessão que já tem equipe do legado continua no legado. Motivo: evitar escolher a tela errada no dia; o Plano B é desligar a variável.
- `?flow=1` na tela de equipes mantém o formulário legado alcançável para o teste de navegador dele; não aparece em nenhum menu.

## Backup automático e histórico do inventário (2026-10-28)
- Yuri confirmou: backup diário pelo GitHub Actions, criptografado, restaurado e conferido num banco descartável a cada execução, guardado 30 dias como artefato. Substitui o "nunca enviar backup ao repositório ou a Actions" de 2026-09-18. Motivo: o Supabase gratuito não tem backup acessível e o backup local nunca foi testado.
- Quem tiver a senha do backup e acesso ao repositório lê os dados, inclusive os logins de PIN de 4 dígitos: a senha vale tanto quanto a do banco.
- Contagem simulada com 9 pessoas trocada por: mini-teste com 1 equipe real (2 contadores + Independente) e teste automático do agente com 9 usuários em paralelo num banco descartável. Motivo: Yuri não consegue reunir 9 pessoas. O fluxo novo nunca foi usado por pessoas; a contagem grande validou só o fluxo antigo.
- Yuri aprovou histórico de alterações do inventário (quem, quando, antes e depois, inclusive importações), visível no Audit Count. Motivo: a mudança de 2.295 para 2.301 produtos no BDS é inexplicável, porque `inventory_items` não guarda data nem autor.

## Inventory com abas por warehouse (2026-10-22)
- Yuri decidiu: a tela Inventory terá uma aba por warehouse (até cerca de 5 previstas). Cadastro manual entra na warehouse da aba ativa; o download traz só a warehouse da aba (ativos e inativos), no lugar de "sempre o inventário completo". Motivo: deixar claro o que pertence a cada warehouse e evitar cadastro na warehouse errada.
- Sem exclusão de produto: desativar pelo toggle preserva o histórico das contagens.
- Implementação depois da contagem simulada, para não disputar atenção com o prazo de 27/11.

## Resultado do mini-teste do fluxo novo (2026-10-29)
- Yuri decidiu a ordem de fechamento da equipe: contadores assinam primeiro, o Independente por último, o admin confirma a finalização e só então os acessos de contadores e Independente são revogados. Substitui "Independente primeiro" (R11) e o encerramento automático na última assinatura (R12). Motivo: no teste o admin ficou sem tela ao fechar e o fluxo pareceu invertido.
- Cartões impressos com QR e PINs (um por pessoa, guardado até o fim) voltam a ser o "Print" das sessões novas: no fluxo novo tinham virado só a tabela. Cabeçalho com o nome de quem está logado volta em todas as telas de equipe.
- Yuri reprovou o visual: botões que parecem texto, telas genéricas, sem padrão, não pensadas para celular; o monitor perdeu as cores e o "flash" da tela do legado. O escopo e a data dessa padronização visual são decisão pendente de Yuri (prazo de 27/11).


## Visual "Chão de armazém" e padrão de navegação (2026-10-30)
- Yuri aprovou a proposta visual: sinalização industrial, amarelo de segurança sobre grafite, fundo concreto, números grandes. Contadores e Independentes usam só celular (mobile first, linguagem simples, um botão principal por tela); admins usam iPad e notebook (tabela larga ao vivo, com cores e flash).
- Padrão obrigatório em todas as telas: voltar sempre no canto superior esquerdo, abaixo do cabeçalho, dizendo para onde leva; logo leva ao início do perfil; título abaixo do voltar e ações secundárias à direita; ação principal embaixo e larga no celular. Implementado uma vez em `components/ui.tsx` (`AppHeader`, `PageTop`, `Button`, `Tag`); telas não criam estilo próprio de botão ou navegação.
- Motivo: no mini-teste os botões pareciam texto, o fluxo ficou confuso e cada tela tinha o voltar num lugar (ou nenhum).
## Skills de design e de método (2026-10-30)
- Yuri desistiu da UI/UX Pro Max (conteúdo genérico, PR #102 fechada) e pediu `frontend-design` (Anthropic, Apache 2.0) e Superpowers (obra, MIT). Copiadas para `.claude/skills/`, porque plugin não carrega na nuvem.
- Do Superpowers entraram só 4 skills: `systematic-debugging`, `verification-before-completion`, `test-driven-development`, `receiving-code-review`. Ficaram fora brainstorming, planos, worktrees, finalização de branch e o hook de início de sessão. Motivo: gravam specs e planos em `docs/superpowers/` (memória paralela), fazem merge local e impõem um fluxo próprio por cima do CLAUDE.md.

## Busca de produtos (2026-10-30)
- Yuri decidiu: a busca acha qualquer parte do nome, do código ou do BIN, ignorando hífen, espaço e maiúsculas ("009", "05" e "T-05" acham TESTE-009 no BIN T-05). Mais próximos primeiro: código ou BIN exato, depois começo do código ou BIN, começo do nome, e o resto. Vale para contador de equipe, Solo e montagem da lista do Solo.
- Substitui a regra antiga, não documentada, que escolhia o campo pelo primeiro caractere e só olhava o começo de códigos e BINs. Motivo: no teste de Yuri, código e BIN de letras não eram achados.

## Padronização visual de todo o app (2026-10-30)
- Yuri aprovou o plano completo: cantos de 4px em tudo (também nas telas de equipe), ícone sempre com texto, 5 tipos de botão, amarelo só para a ação principal, cabeçalho único para todos os usuários. Admin em partes: painel e menu novo; Inventory; Sessões e Ajustes. Abas por warehouse ficam para depois porque mudam o download.
- Tela do Solo aprovada após o teste de Yuri: o cabeçalho mostrava o login (os dois PINs) no lugar do nome. Regra: o cabeçalho nunca mostra login; o Solo mostra o nome digitado. "Finish count" pede confirmação.

## Contagem ao vivo consolidada no fluxo novo (2026-10-30)
- O fluxo novo trocou, sem decisão registrada, a tela única do admin do fluxo antigo (todas as equipes, colunas por pessoa, linha piscando) por um monitor por equipe. Yuri apontou a regressão e aprovou a tela 5b: todas as equipes numa tabela ao vivo, com placas por equipe, totais e filtros por equipe, status e produto. Prioridade antes do Inventory.
- Sem coluna de hora da última entrada: a leitura das contagens não traz a hora; incluir exigiria mudar função do banco. As contagens que chegam com a tela aberta sobem para o topo e piscam.

## Teste de Yuri no preview: início, assinaturas e navegação (2026-11-02)
- O admin inicia a sessão de equipes inteira com um botão; uma equipe criada depois do início ainda pode ser iniciada sozinha (raro).
- Assinatura no próprio aparelho, com o PIN pessoal: contadores ao mesmo tempo, Independente depois, admin confirma e encerra. Substitui a assinatura de todos num único aparelho (R11 de 29/10). Botão "Sign with Personal PIN Code", para não confundir com o PIN da equipe. Motivo: cada um confirma o encerramento da própria contagem, sem aglomerar todos num aparelho.
- Barra de navegação inferior no celular: proposta visual primeiro, aprovação de Yuri antes do código.

## Assinatura desenhada descartada (2026-11-02)
- Com a assinatura no próprio aparelho, a assinatura oficial é o PIN pessoal. A assinatura desenhada (dedo/caneta), antes melhoria futura, sai do backlog.

## PIN do Solo mantido (2026-11-02)
- Yuri decidiu não trocar o PIN do Solo que apareceu no cabeçalho do preview em 30/10: só ele viu. O cabeçalho já não mostra login (#101).

## Paleta Next Chain (2026-11-02)
- Yuri escolheu a paleta da marca NEXT CHAIN, a mesma para toda a suíte de aplicativos (CountStock é o primeiro módulo): Graphite `#353535`, Yale Blue `#284B63`, Stormy Teal `#3C6E71`, Dust Grey `#D9D9D9`, White. Substitui o amarelo de segurança de 30/10; cantos, botões, cabeçalho e fontes seguem iguais.
- Uso: Graphite no cabeçalho, texto e painéis escuros; Yale Blue na ação principal e no passo atual; Stormy Teal como destaque sobre o Graphite (menu atual, avatar, selo); Dust Grey em bordas e chips de BIN. Tons de apoio (fundo `#F1F3F3`, cinzas de texto) derivados, fora da paleta.
- Cores de status (verde, laranja, azul, vermelho) não mudam. Sobre o Graphite só entram como etiqueta com texto branco: texto colorido direto no fundo escuro fica abaixo de 3:1.
- Mercado da marca: Irlanda e União Europeia (consulta do nome em IPOI e EUIPO ainda pendente).

## Todas as telas no padrão novo (2026-11-02)
- Yuri apontou que Solo do admin, Sessions, Audit e Settings ainda estavam no visual antigo (cinzas e azuis padrão do Tailwind). Foram migradas todas as telas que ainda usavam esse estilo: admin (Solo, Sessions, Audit, Settings, nova sessão, equipes, reconciliação, Combinação, impressão, recuperação) e contador (monitor, reconciliação, finalizar).
- Regra: tela nova ou antiga usa só `components/ui.tsx` (`PageTop`, `Button`, `Tag`, `Notice`, `cardClass`, `inputClass`, tabela com cabeçalho grafite, controle segmentado). Cor de classe numerada do Tailwind (`slate`, `blue`...) não se usa mais.
- Textos, papéis e campos que os testes de navegador leem foram mantidos (`Next →`, `← Back`, `Logins Generated`...). O cartão de impressão A4 continua preto e branco de propósito.

## Tolerância de peso fora do Settings (2026-11-02)
- Yuri confirmou os 2% fixos da R05 e mandou tirar do Settings o campo "Default Weight Tolerance (g)": o fluxo novo nunca o leu. O valor já salvo (`app_settings.default_tolerance_g`) fica intacto e continua sendo copiado para sessões novas, porque o fluxo antigo (Plano B de 02/01) ainda o usa.
- Remover a coluna e o uso no fluxo antigo junto com a retirada dele, depois de 02/01.

## Barra inferior, Hold to finish e confirmação do app (2026-11-02)
- Yuri escolheu a proposta B: no celular, as telas viram abas numa barra embaixo e a última aba, "Me", mostra quem está logado, o Log out e (admin) Settings. No notebook o menu de cima continua. A barra some quando o teclado está aberto.
- Finish da equipe e do Solo: "Hold to finish" (segurar 4 s, contagem 4-3-2-1; soltar antes cancela) e depois a confirmação. Substitui o botão com confirmação de 30/10 também no Solo.
- Toda confirmação é uma janela do próprio app (`components/confirm.tsx`), nunca a caixa do navegador; as 8 que existiam foram trocadas. Motivo: a caixa do navegador quebra o visual e não segue o padrão das telas.

## Inventory por warehouse e Audit Inventory (2026-11-03)
- Yuri decidiu: uma aba por warehouse, sem aba com todas juntas; warehouse sem produtos não ganha aba. Colunas com o nome da planilha, Status primeiro, WHS oculta; cabeçalho fixo, rolagem dentro da tabela, filtros por coluna, toggle de Status, cadastro manual.
- Download volta a ser o ZIP com todas as warehouses (revoga a parte de download de 22/10). Import continua 1 WHS por arquivo: arquivo misturado segue bloqueado, porque um WHS errado numa linha move produto sem ninguém ver (incidente de 24/09).
- Cadastro manual com Brand Code de outra warehouse é bloqueado com aviso; transferência fica para depois.
- Audit Inventory (histórico aprovado em 28/10) gravado por trigger no banco, só de acréscimo, com período e produtos selecionáveis na tela e no Excel. Começa quando a migration for aplicada; o passado não existe no banco.
- Prioridade: Inventory antes dos itens 2/3/4/6 de equipes. Yuri assume o risco no prazo de 27/11; Plano B continua valendo.

## Idioma da aplicação (2026-11-03)
- Yuri: a aplicação é exclusivamente em inglês britânico. Ele viu texto em português na tela Inventory (link da conferência de recuperação, só no preview). Regra nunca estava escrita em `docs/`, por isso escapou.
- Varredura completa (português e grafia americana) é entrega própria, depois do Inventory. Todo texto novo a partir de agora já sai em inglês britânico.

## Inventory: tela revista por Yuri (2026-11-03)
- Sai a busca geral: os filtros por coluna (estilo Excel: ordenar, limpar, buscar, "(Select all)", Apply) a substituem. "BIN Location" vira um cabeçalho só sobre as colunas 1–4.
- A página rola: título, abas e menu saem de vista e o cabeçalho da tabela gruda no topo da tela, para a lista ter o máximo de espaço. A janela de filtro usa a altura da tela.
- Motivo: a primeira versão (busca + filtro abaixo do nome + janela espremida) foi entregue sem conferência visual; agora toda mudança de tela é conferida em captura antes de ir para a PR.

## Filtros, fontes, região e ritmo de PRs (2026-11-03)
- Yuri pediu, no filtro de Brand Code, lista de códigos separados por vírgula com seleção exata; códigos inexistentes são avisados antes do Apply. Ordem natural e lista completa no filtro, porque o código 3 sumia além dos 200 primeiros e 1111 vinha antes de 5.
- Fontes passam a ir dentro do projeto (`app/fonts`, licenças OFL): o build baixava do Google e falhou 2 vezes em 03/11, o que travaria a republicação da produção.
- Achado: a Vercel roda em iad1 (EUA) e o Supabase em eu-west-1 (Irlanda); cada consulta cruza o Atlântico. Suspeito principal da demora de 3 a 4 s. Yuri autorizou a PR que muda para dub1; o ganho será medido por Yuri antes e depois, porque o plano Hobby não guarda log útil.
- Yuri decidiu: uma PR de cada vez, na branch única do agente, para não virar bagunça.

## Caveman obrigatório (2026-11-04)
- Yuri decidiu: skill `caveman` (JuliusBrussee/caveman, Apache-2.0) obrigatória em toda sessão, carregada pelo hook de início de sessão, não por escolha do agente.
- Motivo: gasto de tokens. Ressalva registrada: caveman corta só a fala do agente; a maior parte do custo vem de sessões longas (a de 03/11 relia ~590 mil tokens por resposta). Por isso: uma sessão nova por entrega.
- Só a skill de fala; o proxy e o CLI do caveman ficam fora (rodam no computador do usuário, o que o CLAUDE.md proíbe).

## Mapa do código com graphify (2026-11-04)
- Yuri decidiu: `graphifyy` 0.9.102 (Apache-2.0) instalado e o mapa refeito no início de toda sessão (só análise do código, sem IA, ~10 s); o agente consulta o mapa antes de grep e leitura de arquivo.
- `graphify-out/` fora do git: refazer custa segundos, e versionar geraria 3 MB de diff por PR.
- Sem a skill `/graphify` (48 KB, faz passada com IA nos documentos); `docs/` continua sendo a única memória de regras e decisões.

## Lentidão do Inventory: RLS antes da região (2026-11-04)
- Medido no banco: as policies `admin_all` chamavam `is_admin()` uma vez por linha; uma página de 1000 produtos levava ~800 ms, contra ~3,5 ms com `(select is_admin())`. Explica a maior parte dos 4 a 5 s do Inventory.
- Yuri escolheu: mergear a região dub1 (#114) primeiro e medir, depois a PR da RLS, para separar o ganho de cada uma. A regra de quem acessa não muda.
- `can_read_warehouse(warehouse_id)` dos contadores também roda por linha; fica para investigar se o Solo estiver lento.

## Correção: regra do contador também por linha (2026-11-04)
- Depois de aplicar a #115, a página de 1000 produtos caiu de ~800 ms para ~350 ms, não para os ~3,5 ms previstos: a medição anterior fixou a ordem das regras à mão, e o Postgres testa primeiro `can_read_warehouse(warehouse_id)`, linha a linha, também para o admin.
- Yuri autorizou a PR que calcula uma vez por consulta as warehouses legíveis (`private.readable_warehouse_ids()`); medido ~4 ms. Quem pode ler não muda.

## PR 5 do Inventory e mapa graphify (2026-11-10)
- Yuri mandou começar pela PR 5 (corrige defeito em produção) antes da 5a. Edição e cadastro manual gravam produto e BINs numa função só (`save_inventory_item`); falha no meio não deixa mais produto sem BIN.
- Achado: BPU já era bloqueado no banco durante sessão de equipes desde 17/09 (`guard_inventory_warehouse`, com teste). O ESTADO dizia o contrário. A PR só troca a mensagem da tela.
- Cadastro manual em janela própria; código existente na mesma warehouse abre a edição dele (inclusive inativo), nunca cria outro.
- graphify passa a ignorar `docs/`, `.claude/` e `*.md` (`.graphifyignore`): documentos e skills puxavam a busca para nós errados.

## Cadastro manual e separador decimal (2026-11-10)
- Yuri decidiu: cadastro manual bloqueado enquanto houver contagem de equipes aberta na mesma warehouse. Solo e outras warehouses não bloqueiam. Conferido no banco, não só na tela.
- Achado no teste da PR 5: o campo numérico do navegador transformava "2,5" em 25 sem aviso (Weight AVG 10x maior estraga a contagem por peso). Vírgula e ponto passam a valer como decimal; mais de 2 casas é recusado, para "1.250" (milhar) nunca virar 1,25. Telas dos contadores ficam como estão: só recebem inteiros.

## Audit Inventory no banco (2026-11-12)
- Yuri: 5a antes da 6; a 6 pode entrar antes de 02/01.
- Uma linha por produto e transação, com o produto inteiro antes e depois (BINs inclusos), comparado no commit. Motivo: edição e importação apagam e reinserem BINs; registrar linha a linha geraria ruído e uma reimportação igual pareceria mudança.
- Origem (tela, importação, manutenção) não é gravada como campo: autor e papel do banco já separam admin de manutenção. Rever na tela 6 se fizer falta.

## Auditor: acesso só de leitura à contagem ao vivo (2026-11-24)
- Yuri aprovou. Entidade nova "Auditor" (empresa terceira, só observa). Vê só a tela ao vivo das equipes: sem PINs, sem botões, sem recontagem, sem encerrar, sem Excel nem Audit Excel. Nada do fluxo depende dele.
- Um PIN por sessão, criado junto com as equipes, usado por vários auditores ao mesmo tempo. Admin revoga a qualquer momento.
- O acesso termina quando a contagem encerra (Yuri descartou o prazo de 24 horas). O banco já recusa leitura em sessão fechada, então não precisa de exceção.
- Yuri aceitou que o Auditor veja as contagens enquanto as equipes ainda contam (empresa terceira, sem contato com os contadores).
- Segurança: papel só de leitura conferido no banco e no servidor; toda função que grava recusa o Auditor, com teste negativo em cada uma.
- Criação do acesso: um clique do admin na tela de equipes ("Create Auditor access"), não dentro do setup de equipes. Motivo: a criação automática alongava a ação do setup e quebrou o teste de navegador dele no CI; o setup é o caminho mais crítico e não ganha risco por causa do Auditor.
- Cartão impresso (Yuri, 24/11): um único cartão do Auditor por sessão, com QR para o login e os dois PINs, igual ao das equipes. Botão "Print card" no bloco do Auditor; a impressão das equipes o inclui como última página. Nunca um cartão por equipe.

## Assinatura no próprio aparelho, testemunha e envio do Independente (2026-11-24)
- Yuri achou no teste: a tela do Independente aceitava assinar com o PIN dos outros contadores; os botões de testemunha apareciam depois de o Independente assinar. Causa: a tela ainda seguia o desenho de 29/10 e a condição do botão de testemunha não checava o tipo da confirmação. O banco já recusava a testemunha tardia ("No absence waiting for a witness").
- Decisão: vale o R11 de 02/11, agora também no servidor: o PIN pessoal só funciona na sessão da própria pessoa. Absent: Independente marca contadores; só o admin marca o Independente. Testemunha por PIN só no aparelho do contador que testemunha.
- "Submit to Admin" do Independente passa a "Hold to submit to admin": segurar 4 s e depois confirmar, igual ao "Hold to finish" dos contadores.

## Título da sessão de equipes (2026-11-24)
- Yuri: título obrigatório nas sessões novas (ex.: "End Of Year Count CCH - Main Warehouse 2026"), como no solo. Sessões antigas ficam sem título e aparecem por warehouse e data.
- Obrigatório só pela ação de criar sessão (até 120 caracteres, sem espaços nas pontas). No banco a coluna é opcional, com checagem de título em branco ou longo, para não quebrar sessões existentes nem testes que inserem sessão direto.
- Aparece na lista de sessões, na home do admin, no Audit Count, na tela de equipes e na contagem ao vivo do admin. Fora desta entrega: Auditor, telas dos contadores e nome do Excel (exigiriam mudar `read_team_count`, usada por todos).

## Repetição automática em colisões do fluxo de equipes (2026-11-25)
- Yuri aprovou: quando "Finish" ou "Accept/Reject" de pessoas da mesma equipe chegam no mesmo instante e colidem na revisão do time, a tela repete sozinha com a revisão atual (até 5 vezes), em vez de mostrar "The team changed" e pedir que a pessoa repita. Motivo: o teste com 9 usuários mostrou 4 de 5 contadores tendo de repetir. Na colisão o banco não grava nada; ele continua conferindo papel, etapa e estado do contador.

## Excel final em inglês e Note na aba de importação (2026-11-26)
- Yuri: nenhum termo em português nos Excels. A aba "Consolidado" passa a "Consolidated" (fluxo novo e fluxo antigo) e os arquivos a `team-count-…`, `count-…`.
- Yuri: a coluna "Note" ("Not counted") da aba Consolidated é repetida como 5ª coluna da aba "Template Import Reconc". Risco avisado: um importador que aceite só as 4 colunas antigas pode recusar o arquivo; nesse caso, apagar a coluna antes de importar.

## Vigilância de erros com o Sentry (2026-11-26)
- Yuri aprovou: o Sentry separa preview de produção também no navegador; falhas que o celular só mostra na tela (leitura da equipe, gravação sem resposta) vão ao Sentry como aviso, uma vez por tipo por página, sem ids de pessoa, nomes, PINs ou dados; alerta por e-mail para todo problema novo em produção; monitor de disponibilidade do `/login`; o agente confere o Sentry no início de cada sessão (CLAUDE.md).
- Mapas de código (stack legível) ficam para depois: precisam de um token do Sentry nas variáveis da Vercel, que o conector não grava.

## Testes de navegador com vídeo no lugar de teste manual (2026-11-30)
- Yuri: o agente testa as telas com vários aparelhos ao mesmo tempo, como no teste dos 9 usuários, grava cada tela e a grade, e entrega o vídeo como prova de sucesso ou falha. Motivo: cobre mais com menos esforço de Yuri e deixa prova.
- Roda em banco descartável (CI e container do agente); vídeos guardados 90 dias no artefato `test-videos` do CI. Não prova a produção: aplicação de migration e configuração continuam conferidas pelos conectores, e o que só existe fora do sistema (impressão, importação em outro sistema) segue como teste manual.

## Tabela ao vivo depois do encerramento (2026-11-30)
- Yuri aprovou o item 3 dos achados de 02/11: a contagem ao vivo do admin mantém a equipe encerrada, só leitura, com o resultado congelado da equipe (a mesma fonte do Excel final), em vez de "A team is closed or unavailable". Motivo: o admin continuava precisando ver os números depois de encerrar.
- O Auditor não ganha esse acesso: o dele termina no encerramento (decisão de 24/11).

## Force Close e Delete de sessão de equipes (2026-12-04)
- Yuri: os dois botões da lista de sessões devem funcionar também no fluxo novo. Force Close fecha sem resultado oficial, congela as equipes, tira o acesso das pessoas e mantém contagens e histórico para auditoria, registrando quem fechou. Delete apaga a sessão inteira, com histórico e logins das equipes.
- Limite do agente: Delete nunca apaga sessão com resultado oficial (esse é o registro da contagem). Motivo dos dois: sessões de teste interrompidas ficavam abertas sem saída pela tela.

## Tela ao vivo do admin lê só a equipe que mudou (2026-12-04)
- Yuri aprovou cortar a releitura: cada evento de tempo real relê só a sua equipe; leitura completa no timer de 15 s, no foco e na reconexão. Motivo: no teste de carga de 03/12, reler todas as equipes a cada evento multiplicava as leituras no banco gratuito.

## Skill de telas: impeccable no lugar de frontend-design (2026-12-07)
- Yuri trocou `frontend-design` pela `impeccable` (pbakaus, Apache 2.0), copiada para `.claude/skills/impeccable`, sem hooks e sem telemetria. Motivo: a anterior é briefing de identidade visual para sites e não tem critério que se meça; a impeccable tem modo Operate, auditoria de telas existentes e detector com regras fixas (contraste, texto estourado, rótulo acima de título, ícone feito com emoji).
- Avaliadas e descartadas no mesmo dia: UI UX Pro Max (catálogo de estilos, já recusada na #102), taste-skill (feita para landing page; só a ideia do verificador por largura foi aproveitada) e ui-skills (catálogo de terceiros).
- Regras de tela medidas pela CI: sem rolagem lateral, botão com borda ou relevo. Detector começa só relatando; vira bloqueio depois que os achados atuais forem corrigidos.

## Visual novo, sem cara de IA (2026-12-07)
Yuri aprovou os mockups de 07/12 e pediu que tudo entre antes do congelamento de 12/12, sem outra mudança funcional. Revoga os cantos de 4px (30/10) e a fonte condensada em caixa alta: agora uma família só (IBM Plex Sans), texto com maiúscula só no início, cantos de 8 a 10px, cards com borda fina e sombra leve, etiquetas de status em tom suave, cabeçalho e menu em Yale Blue, menu lateral no admin a partir do notebook (lg). A paleta Next Chain continua.
Motivo: a caixa alta em todo lugar, as bordas pretas grossas, os ícones em quadrado preto e a faixa zebrada davam ao app aparência de tela gerada.
Na conciliação, se a diferença está dentro da tolerância, o botão principal é "Reconcile" (os dois contadores podem estar errados); "Use X" vira atalho secundário.

## Vídeo de briefing da contagem (2026-12-08)
- Yuri: vídeo para contadores e Independentes, do login à assinatura; admin só numa cena curta. Inglês com legenda em inglês, voz sintética masculina e calma, até 5 minutos.
- Estilo: fundo azul do app, linhas neon brancas se formando, telas reais do app (capturadas em banco descartável). Momento central: "Hold to finish".
- Conteúdo além do fluxo: consolidado entre equipes, Auditor acompanhando ao vivo e Audit Count como rastro completo.
- Ferramenta: HyperFrames (Apache 2.0). Remotion descartado: licença paga para empresa com mais de 3 funcionários e faz o mesmo trabalho.

## Parcelas da contagem editáveis (2026-12-08)
- Yuri aprovou como requisito futuro, só no fluxo de equipes: escolher qual parcela editar quando houver mais de uma, anular parcela com "Hold to exclude" + aviso + PIN pessoal, e "Add to Count" também por peso. Regras em TEAM_COUNT_PLAN.md.
- Motivo: hoje um erro numa adição só se corrige recalculando o total de cabeça. Fica para depois de 02/01 por causa do congelamento.
- Total continua em `team_count_records`; parcelas ficam por baixo dele para não mexer em comparação, reconciliação e relatórios.

## Cartões de login em etiqueta Zebra (2026-12-16)
- Yuri pediu cada cartão (Team PIN, PIN pessoal e QR) numa etiqueta de 101 × 51 mm da Zebra ZD420, agora, antes de 02/01. Etiqueta é o padrão da impressão; o A4 continua a um clique como plano B se a impressora falhar.
- Cada etiqueta traz o nome da equipe, porque etiquetas soltas se misturam. Texto longo diminui de tamanho em vez de ser cortado: equipes que só diferem no fim precisam continuar distinguíveis.
- Sem fundo preto atrás do QR (gasta ribbon e borra na térmica). Impressão pelo navegador com o driver da Zebra; ZPL direto descartado porque exige instalar programa da Zebra no computador.

## Exclusão e assinatura em pop-up (2026-12-18)
- Na contagem oficial do Service Warehouse em 18/12 nenhuma exclusão chegou ao servidor: com o PIN na tela, o "Save Edit" do rodapé continuava ativo, e os contadores o apertaram. O resultado foi uma edição com o mesmo valor ou com 0 (P814, P70003, P70005, 096922, 097676).
- Correção: depois do hold, o aviso, o PIN e o "Exclude count" ficam num pop-up que bloqueia a tela. A assinatura também virou pop-up, e ele abre sozinho quando chega a vez da pessoa, sem rolar nem procurar botão (pedido de Yuri). Cancel fecha e ele não volta sozinho; o botão no painel reabre.
- Comentário opcional na exclusão e na reconciliação (ex.: "brand code incorreto", "contador confundiu duas brands parecidas"): aprovado por Yuri para depois de 02/01, numa PR separada, porque exige migration.
- Modo offline (fila no aparelho): não entra antes de 02/01 sem decisão de Yuri. Só a contagem e a edição podem ficar na fila; exclusão, término e assinatura precisam do servidor.

## Queda de conexão não apaga a contagem aberta (2026-12-18)
- Uma falha de leitura (Wi-Fi que pisca, ou o tempo real demorando a conectar) recriava a busca do contador e apagava o formulário aberto. Agora a tela se mantém, o salvamento não é bloqueado pela falha de leitura e, se não salvar, o contador aperta salvar de novo quando a rede volta. O servidor continua conferindo fase e revisão, e repetir o envio não duplica a contagem.
- Não é modo offline: sem rede, nada é salvo. O "Hold to finish" continua exigindo conexão confirmada.

## Vídeo de briefing v4 e PDFs por papel (2026-12-21)
- Yuri trocou o roteiro pelo v4 (24 cenas) e aceitou passar dos 5 minutos: voz a 1.3 (cerca de 11 minutos) e a música "Efficiency Briefing" em loop. Um vídeo só, porque todos assistem juntos na sala.
- Nomes de botão seguem o app, exceto "Team PIN" e "Personal PIN", que seguem o cartão impresso. Cena de ausência corrigida para o fluxo real: o Independente marca o contador ausente; a ausência do Independente é marcada pelo admin e testemunhada por um contador.
- PDF por e-mail: um para Contadores 1 e 2, um para o Independente, um para o admin.

## Vídeo de briefing v5 (2026-12-21)
- Yuri achou o v4 amador e com tela vazia; aprovou o visual v5 pelas telas-modelo (cenas 9, 11 e 15) e pediu as 24 cenas nele.
- Regra de Yuri: nenhum texto ou imagem cobre outro. O `overlap.mjs` confere o vídeo inteiro a cada 0,1 s antes de renderizar.
- Telas de admin aparecem num laptop; a coluna de PINs da tela de fechamento vai borrada, mesmo com dados fictícios.

## Calculadora na contagem (2026-12-21)
- Não haverá calculadora de mão para os contadores. Quem precisar calcular (caixas por camada, caixas por pallet) usa a calculadora do próprio celular.
- Motivo: decisão de Yuri; o vídeo de briefing e o PDF dos contadores dizem isso.
- Vídeo: o verificador de sobreposição (overlap.mjs) também confere texto e desenho dentro de cada card, e marks.json + folha de conferência mostram cada anel/toque sobre a tela real.

## Tela desatualizada é recusada com PT409, nunca 40001 (2026-12-26)
- A API do Supabase em produção (PostgREST 14.5) repete sem parar uma transação recusada com 40001: o celular trava e o banco fica em laço. As funções passam a usar PT409, que volta na hora, e a repetição automática aprovada em 25/11 volta a funcionar.
- Função nova de banco não usa 40001; um teste da CI reprova. A CI roda com a mesma versão da API de produção: o defeito passou despercebido porque ela usava uma versão mais nova. Se o Supabase atualizar a produção, atualizar a versão nos dois workflows.

## Nada flutua nas telas de contagem no celular (2026-12-31)
- Na contagem de 30/12, no iPhone, "Hold to finish", "Confirm Count" e a barra "Count / Me" paravam no meio da tela depois de o teclado fechar, e parte da lista de produtos aparecia em branco. Causa provável das barras: defeito do iOS 26 com elementos presos à tela; o branco vinha do atalho que não desenha linhas "fora da tela".
- Yuri autorizou o conserto no congelamento. Contador, Independente e Solo: os botões ficam no lugar deles na página, o "Hold to finish" aparece no fim e só com a busca vazia, e a barra "Count / Me" fecha a página. A lista desenha todas as linhas. Admin no celular continua com a barra presa embaixo.
- Yuri: o cartão azul "Counting" sai enquanto o contador conta, para dar espaço à busca, à lista e ao teclado. Ele volta depois do Finish, porque é o aviso de esperar o Independente.
- O Chromium da CI não reproduz o defeito do iPhone: o ensaio reprova qualquer elemento preso à tela nessas telas, e a prova final é um iPhone real.

## Exceção: itens não estocáveis apagados do BDS Main (2026-12-31)
- Yuri enviou a lista "non stockable" (72 Brand Codes): esses itens nunca deveriam ter entrado no inventário. 29 estavam no BDS Main (16 ativos, 13 inativos); os outros 43 não existiam em nenhuma warehouse.
- Exceção autorizada por Yuri só para esta lista: os 29 foram apagados de vez em produção, com seus BINs, 82 linhas de resultado com zero de 4 sessões fechadas de julho (warehouse "Main") e 1 contagem Independente fechada com zero (9643). Nenhum tinha contagem de equipe. A regra "desativar, nunca excluir" continua valendo para todo o resto.
- Antes de apagar, o agente exportou uma cópia dos dados afetados, porque o backup diário falha desde 17/11. O upload não tem coluna "Non Stockable": se a planilha de origem trouxer esses códigos de novo, eles voltam.

## Planilha nova do BDS Main: pesos, BINs e códigos (2026-12-31)
- Yuri: peso sempre em gramas (KG ×1000). Peso duvidoso de item inativo é apagado. Ficam sem peso: libras, "Case Grams", valor dentro da unidade, peso zero, sanduíches ativos (Food - Sandwiches) e as meals Carroll/Nutriquick. Bulk: o peso é o do pacote × BPU.
- BINs vêm das etiquetas dos racks. Item inativo fica sem BIN, salvo 121 e 3114 (sem conflito). Ativo sem BIN fica em branco: "N/A" viraria um BIN real compartilhado. BPU divergente entre rack e inventário: vale o inventário.
- Parts/Parts - New ficam fora da planilha da Main. Saem também os 72 não estocáveis e mais 25 códigos de dinheiro, serviço, teste e Micro Market (Float, Sundry, Gas, test etc.).
- O código 52 vira 0052: o 52 fica inativo com seu histórico e o 0052 entra como item novo. Renomear exigiria desligar as travas dos resultados oficiais, e Yuri escolheu não fazer isso.
