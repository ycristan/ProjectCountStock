begin;
create extension if not exists pgtap with schema extensions;
select no_plan();
-- Synthetic fixtures only. "Start session count" (TEAM_COUNT_PLAN.md, findings of 02/11, item 2):
-- the admin starts every team of a session that is still in setup, in one transaction.
insert into auth.users(id,email) values
('50000000-0000-0000-0000-000000000001','start-admin@example.invalid'),
('50000000-0000-0000-0000-000000000002','start-counter@example.invalid');
insert into public.app_user_access(user_id,access_kind) values('50000000-0000-0000-0000-000000000001','admin');
insert into public.warehouses(id,name) values('50000000-0000-0000-0000-000000000900','Start WH');
insert into public.count_sessions(id,warehouse_id) values
('50000000-0000-0000-0000-000000000100','50000000-0000-0000-0000-000000000900'),
('50000000-0000-0000-0000-000000000101','50000000-0000-0000-0000-000000000900'),
('50000000-0000-0000-0000-000000000102','50000000-0000-0000-0000-000000000900'),
('50000000-0000-0000-0000-000000000103','50000000-0000-0000-0000-000000000900');
insert into public.teams(id,session_id,team_name) values
('50000000-0000-0000-0000-000000000200','50000000-0000-0000-0000-000000000100','A setup'),
('50000000-0000-0000-0000-000000000201','50000000-0000-0000-0000-000000000100','B setup'),
('50000000-0000-0000-0000-000000000202','50000000-0000-0000-0000-000000000100','C already counting'),
('50000000-0000-0000-0000-000000000203','50000000-0000-0000-0000-000000000101','Other session'),
('50000000-0000-0000-0000-000000000204','50000000-0000-0000-0000-000000000102','Closed session'),
('50000000-0000-0000-0000-000000000205','50000000-0000-0000-0000-000000000103','Complete'),
('50000000-0000-0000-0000-000000000206','50000000-0000-0000-0000-000000000103','Missing counters');
insert into public.team_flows(team_id) select id from public.teams where id::text like '50000000-%';
-- Every team but the last gets an Independent and two assigned counting positions.
do $$
declare t uuid; ind uuid; c uuid; s uuid;
begin
  for t in select id from public.teams where id::text like '50000000-%' and team_name<>'Missing counters' order by id loop
    ind := gen_random_uuid();
    insert into auth.users(id,email) values(ind, ind||'@example.invalid');
    insert into public.team_memberships(id,team_id,user_id,display_name,role,display_order) values(gen_random_uuid(),t,ind,'Independent','independent',0);
    for i in 1..2 loop
      c := gen_random_uuid(); s := gen_random_uuid();
      insert into auth.users(id,email) values(c, c||'@example.invalid');
      insert into public.team_memberships(id,team_id,user_id,display_name,role,display_order) values(c,t,c,'Counter '||i,'counter',i);
      insert into public.team_count_slots(id,team_id,ordinal) values(s,t,i);
      insert into public.team_slot_assignments(team_id,slot_id,membership_id) values(t,s,c);
    end loop;
  end loop;
end $$;
update public.team_flows set phase='counting',revision=1 where team_id='50000000-0000-0000-0000-000000000202';
-- The versioned close workflow guards this table; the test only needs the resulting state.
alter table public.count_sessions disable trigger user;
update public.count_sessions set status='fechada' where id='50000000-0000-0000-0000-000000000102';
alter table public.count_sessions enable trigger user;

set local role anon;
select throws_ok($q$select public.start_session_count('50000000-0000-0000-0000-000000000100')$q$,'42501',null,'Anonymous cannot start a session');
reset role;
-- A counter of a team in the session is still not an admin.
insert into public.team_memberships(team_id,user_id,display_name,role,display_order)
select '50000000-0000-0000-0000-000000000206','50000000-0000-0000-0000-000000000002','Counter','counter',1;
set local role authenticated;
select set_config('request.jwt.claim.sub','50000000-0000-0000-0000-000000000002',true);
select throws_ok($q$select public.start_session_count('50000000-0000-0000-0000-000000000100')$q$,'42501',null,'A counter cannot start a session');
select set_config('request.jwt.claim.sub','50000000-0000-0000-0000-000000000001',true);
select is(public.start_session_count('50000000-0000-0000-0000-000000000100'),'{"started":2}'::jsonb,'Admin starts the two teams still in setup');
reset role;
select is((select array_agg(phase||':'||revision order by team_id) from public.team_flows
  where team_id in ('50000000-0000-0000-0000-000000000200','50000000-0000-0000-0000-000000000201','50000000-0000-0000-0000-000000000202')),
  array['counting:1','counting:1','counting:1'],'Both setup teams count from revision 1; the running team keeps its revision');
select is((select phase from public.team_flows where team_id='50000000-0000-0000-0000-000000000203'),'setup','A team of another session is untouched');
set local role authenticated;
select set_config('request.jwt.claim.sub','50000000-0000-0000-0000-000000000001',true);
select is(public.start_session_count('50000000-0000-0000-0000-000000000100'),'{"started":0}'::jsonb,'A second press (double click, retry) starts nothing');
select throws_ok($q$select public.start_session_count('50000000-0000-0000-0000-000000000102')$q$,'P0001','Session unavailable','A closed session cannot be started');
select throws_ok($q$select public.start_session_count('50000000-0000-0000-0000-000000000999')$q$,'P0001','Session unavailable','An unknown session cannot be started');
select throws_ok($q$select public.start_session_count('50000000-0000-0000-0000-000000000103')$q$,'P0001',
  'Team requires independent and assigned counting positions','A team without its people blocks the whole start');
reset role;
select is((select phase from public.team_flows where team_id='50000000-0000-0000-0000-000000000205'),'setup','All or nothing: the complete team of that session did not start');
set local role authenticated;
select set_config('request.jwt.claim.sub','50000000-0000-0000-0000-000000000001',true);
-- The single-team start still works for a team added later.
select is(public.start_team_count('50000000-0000-0000-0000-000000000203',0)->>'phase','counting','Starting one team alone still works');
reset role;
select * from finish();
rollback;
