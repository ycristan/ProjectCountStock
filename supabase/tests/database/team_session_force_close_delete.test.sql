begin;
create extension if not exists pgtap with schema extensions;
select no_plan();
-- Synthetic fixtures only. Force Close and Delete of a versioned team session (Yuri, 04/12):
-- both buttons did nothing on a team session. Session 100 is counting (one count with history),
-- 101 is still in setup, 102 has an official result, 103 is a legacy session without team flows.
insert into auth.users(id,email) values
('60000000-0000-0000-0000-000000000001','fc-admin@example.invalid');
insert into public.app_user_access(user_id,access_kind) values('60000000-0000-0000-0000-000000000001','admin');
insert into public.warehouses(id,name) values('60000000-0000-0000-0000-000000000900','Force close WH');
insert into public.inventory_items(brand_code,brand_name,category,category1,bpu,warehouse_id,brand_active)
values('fc-a1','Force close product','Test','Test',10,'60000000-0000-0000-0000-000000000900',true);
insert into public.count_sessions(id,warehouse_id) values
('60000000-0000-0000-0000-000000000100','60000000-0000-0000-0000-000000000900'),
('60000000-0000-0000-0000-000000000101','60000000-0000-0000-0000-000000000900'),
('60000000-0000-0000-0000-000000000102','60000000-0000-0000-0000-000000000900'),
('60000000-0000-0000-0000-000000000103','60000000-0000-0000-0000-000000000900');
insert into public.teams(id,session_id,team_name) values
('60000000-0000-0000-0000-000000000200','60000000-0000-0000-0000-000000000100','Counting'),
('60000000-0000-0000-0000-000000000201','60000000-0000-0000-0000-000000000101','Setup'),
('60000000-0000-0000-0000-000000000202','60000000-0000-0000-0000-000000000102','Official');
insert into public.team_flows(team_id) select id from public.teams where id::text like '60000000-%';
-- Independent (user ...3x0) and two counters (...3x1, ...3x2) per team; slot ids ...4x1/4x2.
do $$
declare t record; u uuid; s uuid;
begin
  for t in select id, right(id::text,1) n from public.teams where id::text like '60000000-%' loop
    for i in 0..2 loop
      u := ('60000000-0000-0000-0000-000000000' || '3' || t.n || i)::uuid;
      insert into auth.users(id,email) values(u, u||'@example.invalid');
      insert into public.team_memberships(id,team_id,user_id,display_name,role,display_order)
      values(u,t.id,u,'Person '||i,case when i=0 then 'independent' else 'counter' end,i);
      if i>0 then
        s := ('60000000-0000-0000-0000-000000000' || '4' || t.n || i)::uuid;
        insert into public.team_count_slots(id,team_id,ordinal) values(s,t.id,i);
        insert into public.team_slot_assignments(id,team_id,slot_id,membership_id) values(s,t.id,s,u);
      end if;
    end loop;
  end loop;
end $$;
update public.team_flows set phase='counting',revision=1 where team_id='60000000-0000-0000-0000-000000000200';
insert into public.team_count_records(id,team_id,assignment_id,slot_id,brand_code,cases,bpu_at_entry,method) values
('60000000-0000-0000-0000-000000000500','60000000-0000-0000-0000-000000000200',
 '60000000-0000-0000-0000-000000000401','60000000-0000-0000-0000-000000000401','fc-a1',2,10,'manual');
update public.team_count_records set cases=3,revision=1 where id='60000000-0000-0000-0000-000000000500';
-- Session 102 already has its official result; only the resulting state matters here.
alter table public.team_session_results disable trigger user;
alter table public.count_sessions disable trigger user;
insert into public.team_session_results(session_id,warehouse_id,warehouse_name,acknowledged_by,uncounted_count,teams)
values('60000000-0000-0000-0000-000000000102','60000000-0000-0000-0000-000000000900','Force close WH',
  '60000000-0000-0000-0000-000000000001',0,'[]');
update public.count_sessions set status='fechada' where id='60000000-0000-0000-0000-000000000102';
alter table public.count_sessions enable trigger user;
alter table public.team_session_results enable trigger user;
select is((select count(*)::int from public.team_count_record_history where record_id='60000000-0000-0000-0000-000000000500'),1,
  'Fixture: the count has one superseded revision');

-- Only an admin.
set local role anon;
select throws_ok($q$select public.force_close_team_session('60000000-0000-0000-0000-000000000100')$q$,'42501',null,'Anonymous cannot force close');
select throws_ok($q$select public.delete_team_session('60000000-0000-0000-0000-000000000100')$q$,'42501',null,'Anonymous cannot delete');
reset role;
set local role authenticated;
select set_config('request.jwt.claim.sub','60000000-0000-0000-0000-000000000302',true);
select throws_ok($q$select public.force_close_team_session('60000000-0000-0000-0000-000000000100')$q$,'42501',null,'A counter cannot force close');
select throws_ok($q$select public.delete_team_session('60000000-0000-0000-0000-000000000100')$q$,'42501',null,'A counter cannot delete');

-- Force Close.
select set_config('request.jwt.claim.sub','60000000-0000-0000-0000-000000000001',true);
select is(public.force_close_team_session('60000000-0000-0000-0000-000000000100'),'{"revoked":3}'::jsonb,'Admin force closes a counting session; its three people lose access');
select throws_ok($q$select public.force_close_team_session('60000000-0000-0000-0000-000000000100')$q$,'P0001','Session is already closed','A second Force Close is refused');
select throws_ok($q$select public.force_close_team_session('60000000-0000-0000-0000-000000000103')$q$,'P0001','Not a team session','A legacy session keeps its own Force Close');
reset role;
select is((select status::text from public.count_sessions where id='60000000-0000-0000-0000-000000000100'),'fechada','The session is closed');
select is((select closed_by from public.team_session_force_closes where session_id='60000000-0000-0000-0000-000000000100'),
  '60000000-0000-0000-0000-000000000001'::uuid,'Who forced the close is recorded');
select is((select count(*)::int from public.team_count_record_history where record_id='60000000-0000-0000-0000-000000000500'),1,'Counts and history stay for the audit');
select throws_ok($q$update public.team_count_records set cases=4,revision=2 where id='60000000-0000-0000-0000-000000000500'$q$,
  'P0001','Session is closed','Nobody can count after a Force Close');
select is((select phase from public.team_flows where team_id='60000000-0000-0000-0000-000000000201'),'setup','Another session is untouched');

-- Delete.
set local role authenticated;
select set_config('request.jwt.claim.sub','60000000-0000-0000-0000-000000000001',true);
select throws_ok($q$select public.delete_team_session('60000000-0000-0000-0000-000000000102')$q$,'P0001',
  'A session with an official result cannot be deleted','An official result is never deleted');
select throws_ok($q$select public.delete_team_session('60000000-0000-0000-0000-000000000103')$q$,'P0001','Not a team session','A legacy session keeps its own Delete');
select is((select array_agg(x order by x) from unnest(public.delete_team_session('60000000-0000-0000-0000-000000000100')) x),
  array['60000000-0000-0000-0000-000000000300','60000000-0000-0000-0000-000000000301','60000000-0000-0000-0000-000000000302']::uuid[],
  'Deleting the force-closed session returns its three logins');
select is((select array_agg(x order by x) from unnest(public.delete_team_session('60000000-0000-0000-0000-000000000101')) x),
  array['60000000-0000-0000-0000-000000000310','60000000-0000-0000-0000-000000000311','60000000-0000-0000-0000-000000000312']::uuid[],
  'An open session still in setup can be deleted too');
reset role;
select is((select count(*)::int from public.count_sessions where id in ('60000000-0000-0000-0000-000000000100','60000000-0000-0000-0000-000000000101')),0,'Both sessions are gone');
select is((select count(*)::int from public.teams where id in ('60000000-0000-0000-0000-000000000200','60000000-0000-0000-0000-000000000201'))
  + (select count(*)::int from public.team_flows where team_id in ('60000000-0000-0000-0000-000000000200','60000000-0000-0000-0000-000000000201'))
  + (select count(*)::int from public.team_memberships where team_id in ('60000000-0000-0000-0000-000000000200','60000000-0000-0000-0000-000000000201'))
  + (select count(*)::int from public.team_count_records where team_id='60000000-0000-0000-0000-000000000200')
  + (select count(*)::int from public.team_count_record_history where record_id='60000000-0000-0000-0000-000000000500'),0,
  'Teams, people, counts and history are gone with them');
select is((select count(*)::int from public.team_flows where team_id='60000000-0000-0000-0000-000000000202'),1,'The session with an official result keeps its team');
-- The guards are back on after the delete.
select throws_ok($q$delete from public.team_flows where team_id='60000000-0000-0000-0000-000000000202'$q$,'P0001','Team flow cannot be deleted','Guards are enabled again');
select is((select count(*)::int from pg_trigger t where t.tgrelid='public.team_count_record_history'::regclass and not t.tgisinternal and t.tgenabled='D'),0,
  'No guard is left disabled');
select * from finish();
rollback;
