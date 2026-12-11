begin;
create extension if not exists pgtap with schema extensions;
select no_plan();
-- Synthetic fixtures only. Count parcels (approved 2026-12-08, TEAM_COUNT_PLAN.md):
-- each "Add to Count" is a parcel, the record keeps the total, a parcel can be edited
-- or excluded, and excluding the last one returns the item to "not counted".
-- Users: 1-2 counters A/B, 3 Independent.
insert into auth.users(id,email) select ('a1000000-0000-0000-0000-'||lpad(n::text,12,'0'))::uuid,
  'par-'||n||'@example.invalid' from generate_series(1,3) n;
insert into public.warehouses(id,name) values('a1000000-0000-0000-0000-000000000900','Parcel WH');
insert into public.inventory_items(brand_code,brand_name,bpu,pallet_size,weight_avg,warehouse_id) values
('par-1','Par 1',10,5,100,'a1000000-0000-0000-0000-000000000900'),
('par-w','Par W',10,5,100,'a1000000-0000-0000-0000-000000000900');
insert into public.count_sessions(id,warehouse_id,box_tare_g) values('a1000000-0000-0000-0000-000000000100','a1000000-0000-0000-0000-000000000900',300);
insert into public.teams(id,session_id,team_name) values('a1000000-0000-0000-0000-000000000200','a1000000-0000-0000-0000-000000000100','Parcel team');
insert into public.team_flows(team_id) values('a1000000-0000-0000-0000-000000000200');
insert into public.team_memberships(id,team_id,user_id,display_name,role,display_order) values
('a1000000-0000-0000-0000-000000000301','a1000000-0000-0000-0000-000000000200','a1000000-0000-0000-0000-000000000001','Anna Counter','counter',1),
('a1000000-0000-0000-0000-000000000302','a1000000-0000-0000-0000-000000000200','a1000000-0000-0000-0000-000000000002','Ben Counter','counter',2),
('a1000000-0000-0000-0000-000000000303','a1000000-0000-0000-0000-000000000200','a1000000-0000-0000-0000-000000000003','Ivy Independent','independent',0);
insert into public.team_count_slots(id,team_id,ordinal) select ('a1000000-0000-0000-0000-00000000040'||n)::uuid,
  'a1000000-0000-0000-0000-000000000200',n from generate_series(1,2) n;
insert into public.team_slot_assignments(team_id,slot_id,membership_id) select 'a1000000-0000-0000-0000-000000000200',
  ('a1000000-0000-0000-0000-00000000040'||n)::uuid,('a1000000-0000-0000-0000-00000000030'||n)::uuid from generate_series(1,2) n;
update public.team_flows set phase='counting',revision=1 where team_id='a1000000-0000-0000-0000-000000000200';

create function pg_temp.as_user(n integer) returns void language sql as $$
  select set_config('request.jwt.claim.sub','a1000000-0000-0000-0000-'||lpad(n::text,12,'0'),true) $$;
create function pg_temp.rec(b text) returns public.team_count_records language sql security definer as $$
  select r.* from public.team_count_records r join public.team_slot_assignments a on a.id=r.assignment_id
  where r.brand_code=b and a.membership_id='a1000000-0000-0000-0000-000000000301' $$;
create function pg_temp.parcels(b text) returns setof public.team_count_parcels language sql security definer as $$
  select p.* from public.team_count_parcels p where p.record_id=(pg_temp.rec(b)).id order by p.recorded_at,p.id $$;
-- Parcels made in one test transaction share recorded_at, so pick them by content.
create function pg_temp.active(b text,c integer) returns uuid language sql security definer as $$
  select id from pg_temp.parcels(b) where ended_at is null and cases=c and method='manual' $$;
create function pg_temp.weighed(b text) returns uuid language sql security definer as $$
  select id from pg_temp.parcels(b) where ended_at is null and method='weight' $$;
create function pg_temp.save(b text,parcel uuid,c integer,u integer,cmd uuid default gen_random_uuid()) returns jsonb language sql as $$
  select public.save_team_count('a1000000-0000-0000-0000-000000000200',cmd,b,(pg_temp.rec(b)).revision
    *case when (pg_temp.rec(b)).excluded_at is null then 1 end,parcel,0,c,u,false,10,5,100,300,null) $$;
create function pg_temp.weigh(b text,grams integer) returns jsonb language sql as $$
  select public.save_team_count('a1000000-0000-0000-0000-000000000200',gen_random_uuid(),b,(pg_temp.rec(b)).revision,null,
    0,0,(grams-300)/100,true,10,5,100,300,jsonb_build_object('rounds',jsonb_build_array(jsonb_build_object('boxes',1,'grams',grams)),'visualCases',0)) $$;
create function pg_temp.exclude(b text,parcel uuid,cmd uuid default gen_random_uuid()) returns jsonb language sql as $$
  select public.exclude_team_count_parcel('a1000000-0000-0000-0000-000000000200',cmd,b,(pg_temp.rec(b)).revision,parcel) $$;
create function pg_temp.mine(b text) returns jsonb language sql as $$
  select x from jsonb_array_elements(public.read_team_count('a1000000-0000-0000-0000-000000000200')->'records') x
  where x->>'brandCode'=b $$;

set local role authenticated;
select pg_temp.as_user(1);

-- 1. First count and additions: each one is a parcel, the record keeps the total.
select is((pg_temp.save('par-1',null,2,0))->>'final_cases','2','First count saves the total');
select is((select count(*) from pg_temp.parcels('par-1')),1::bigint,'First count is one parcel');
select is((pg_temp.save('par-1',null,3,0))->>'final_cases','5','Add to Count adds a parcel to the total');
select is((pg_temp.rec('par-1')).quantity_units,50::bigint,'Record total is the sum of the parcels');
select is((pg_temp.weigh('par-1',1300))->>'final_cases','6','Add to Count by weight keeps its own weighing');
select is((pg_temp.rec('par-1')).quantity_units,60::bigint,'Weighed parcel adds 10 units');
select is((pg_temp.rec('par-1')).method,'manual','Mixed methods make a manual total');
select is((select weighing->>'netG' from pg_temp.parcels('par-1') where method='weight'),'1000','Weighed parcel keeps the net weight');
select is(jsonb_array_length(pg_temp.mine('par-1')->'parcels'),3,'The counter sees their three parcels');

-- 2. Editing one parcel changes only that parcel; the old one stays as history.
select is((pg_temp.save('par-1',pg_temp.active('par-1',3),1,0))->>'final_cases','4','Edit parcel 2 from 3 to 1 case');
select is((select count(*) from pg_temp.parcels('par-1')),4::bigint,'Edited parcel is kept, not overwritten');
select is((select ended_reason from pg_temp.parcels('par-1') where cases=3),'edited','Old parcel is marked edited');
select is((select replaces_id from pg_temp.parcels('par-1') where cases=1),
  (select id from pg_temp.parcels('par-1') where cases=3),'New parcel points to the one it replaced');
select throws_ok($q$select pg_temp.save('par-1',(select id from pg_temp.parcels('par-1') where cases=3),9,0)$q$,
  '40001',null,'An edited parcel cannot be edited again');
select throws_ok($q$select public.save_team_count('a1000000-0000-0000-0000-000000000200',gen_random_uuid(),'par-1',0,null,0,1,0,false,10,5,100,300,null)$q$,
  '40001',null,'Stale screen cannot add');

-- 3. Blind count: parcels only for the counter who made them.
select pg_temp.as_user(2);
select is(pg_temp.mine('par-1'),null,'Other counter does not see the count');
select throws_ok($q$select pg_temp.save('par-1',pg_temp.active('par-1',2),1,0)$q$,'40001',null,
  'Other counter cannot edit a parcel of another record');
select pg_temp.as_user(3);
select is(pg_temp.mine('par-1')->>'quantity','40','Independent monitors the total');
select is(pg_temp.mine('par-1')->'parcels',null,'Independent does not see the parcels');
select throws_ok($q$select pg_temp.exclude('par-1',pg_temp.active('par-1',2))$q$,'42501',null,'Independent cannot exclude');

-- 4. Excluding: the parcel leaves the total but stays recorded; the last one returns the item to not counted.
select pg_temp.as_user(1);
reset role;
create temp table cmd as select gen_random_uuid() id,pg_temp.active('par-1',2) parcel,(pg_temp.rec('par-1')).revision rev;
grant select on cmd to authenticated;
set local role authenticated;
select is((select public.exclude_team_count_parcel('a1000000-0000-0000-0000-000000000200',id,'par-1',rev,parcel) from cmd)->>'final_cases',
  '2','Excluding the 2 cases leaves 20 units');
select is((select ended_reason from pg_temp.parcels('par-1') where cases=2),'excluded','Excluded parcel stays recorded');
select is((select ended_by from pg_temp.parcels('par-1') where cases=2),'a1000000-0000-0000-0000-000000000001'::uuid,'Who excluded is recorded');
select throws_ok($q$select pg_temp.exclude('par-1',(select id from pg_temp.parcels('par-1') where cases=2))$q$,'40001',null,
  'An excluded parcel cannot be excluded again');
select pg_temp.exclude('par-1',pg_temp.active('par-1',1));
select is((pg_temp.rec('par-1')).quantity_units,10::bigint,'Second exclusion leaves the weighed parcel');
select pg_temp.exclude('par-1',pg_temp.weighed('par-1'));
select isnt((pg_temp.rec('par-1')).excluded_at,null,'Last exclusion marks the record excluded');
select is(pg_temp.mine('par-1'),null,'Excluded item reads as not counted');
select is((select count(*) from public.team_count_record_history h where h.record_id=(pg_temp.rec('par-1')).id),6::bigint,
  'Every total stays in the history');

-- 5. Counting it again reuses the record.
select is((pg_temp.save('par-1',null,7,0))->>'final_cases','7','Item can be counted again after exclusion');
select is((pg_temp.rec('par-1')).excluded_at,null,'Record is active again');
select is(jsonb_array_length(pg_temp.mine('par-1')->'parcels'),1,'Only the new parcel is active');
select is((select excluded_at is not null from public.team_count_record_history h where h.record_id=(pg_temp.rec('par-1')).id
  order by revision desc limit 1),true,'History marks the excluded version');

-- 6. Two weighed parcels keep a weighed total, so the 2% weight tolerance still applies.
select pg_temp.weigh('par-w',1300);
select pg_temp.weigh('par-w',2300);
select is((pg_temp.rec('par-w')).method,'weight','Only weighed parcels make a weighed total');
select is((pg_temp.rec('par-w')).quantity_units,30::bigint,'Weighed total is the sum');
select is((pg_temp.rec('par-w')).weighing->>'netG','3000','Weighed total keeps the summed net weight');

-- 7. Retry with the same command returns the same answer.
select is((select public.exclude_team_count_parcel('a1000000-0000-0000-0000-000000000200',id,'par-1',rev,parcel) from cmd)->>'final_cases',
  '2','Exclude retry returns the first receipt');

-- 8. Parcels are append-only.
reset role;
select throws_ok($q$update public.team_count_parcels set cases=99 where cases=7$q$,'P0001',null,'Parcel amounts cannot change');
select throws_ok($q$delete from public.team_count_parcels where cases=7$q$,'P0001',null,'Parcels cannot be deleted');
set local role authenticated;
select throws_ok($q$insert into public.team_count_parcels(record_id,cases,method) select id,1,'manual' from public.team_count_records limit 1$q$,
  '42501',null,'No direct writes');

-- 9. After the finish request everything is locked, edits and exclusions included.
reset role;
update public.team_memberships set finish_state='requested' where id='a1000000-0000-0000-0000-000000000301';
set local role authenticated;
select throws_ok($q$select pg_temp.save('par-1',null,1,0)$q$,'42501',null,'No add after the finish request');
select throws_ok($q$select pg_temp.save('par-1',pg_temp.active('par-1',7),1,0)$q$,'42501',null,'No edit after the finish request');
select throws_ok($q$select pg_temp.exclude('par-1',pg_temp.active('par-1',7))$q$,'42501',null,'No exclusion after the finish request');

select * from finish();
rollback;
