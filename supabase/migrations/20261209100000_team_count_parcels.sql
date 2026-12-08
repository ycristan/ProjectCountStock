-- Count parcels (approved by Yuri 2026-12-08, rules in docs/TEAM_COUNT_PLAN.md).
-- Each "Add to Count" is a parcel. The record keeps the total (sum of the active parcels),
-- so comparison, reconciliation, results and reports keep reading team_count_records.
-- A parcel is edited (old one ends 'edited', the new one points to it) or excluded
-- ('excluded', who and when). Excluding the last parcel returns the item to not counted:
-- the record stays for the history, marked excluded_at, and every reader skips it.
-- Parcels are append-only; only their end can be written, once.
-- Apply with no team session counting: the old screens send totals, and the new
-- save_team_count signature refuses them instead of adding them again.
begin;

alter table public.team_count_records add column excluded_at timestamptz;
alter table public.team_count_record_history add column excluded_at timestamptz;

create table public.team_count_parcels (
  id uuid primary key default gen_random_uuid(),
  record_id uuid not null references public.team_count_records(id) on delete restrict,
  pallets integer not null default 0 check (pallets >= 0),
  cases integer not null default 0 check (cases >= 0),
  units integer not null default 0 check (units >= 0),
  method text not null check (method in ('manual','weight')),
  weighing jsonb,
  recorded_at timestamptz not null default now(),
  replaces_id uuid references public.team_count_parcels(id) on delete restrict,
  ended_at timestamptz,
  ended_reason text check (ended_reason in ('edited','excluded')),
  ended_by uuid references auth.users(id),
  check ((method='weight') = (weighing is not null)),
  check ((ended_at is null) = (ended_reason is null) and (ended_at is null) = (ended_by is null))
);
create index team_parcels_record_idx on public.team_count_parcels(record_id) where ended_at is null;
create index team_parcels_replaces_idx on public.team_count_parcels(replaces_id);
alter table public.team_count_parcels enable row level security;
revoke all on public.team_count_parcels from public,anon,authenticated,service_role;
grant select on public.team_count_parcels to authenticated,service_role;

-- Blind count: parcels are visible only to their author (and to the admin, for the Audit Count).
create function private.team_parcel_visible(p_record uuid)
returns boolean language sql stable security definer set search_path=''
as $$
  select auth.uid() is not null and (private.is_admin() or exists (
    select 1 from public.team_count_records r
    join public.team_slot_assignments a on a.id=r.assignment_id
    join public.team_memberships m on m.team_id=a.team_id and m.id=a.membership_id
    where r.id=p_record and m.user_id=auth.uid() and m.access_revoked_at is null));
$$;
revoke all on function private.team_parcel_visible(uuid) from public,anon,service_role;
grant execute on function private.team_parcel_visible(uuid) to authenticated;
create policy team_parcel_read on public.team_count_parcels for select to authenticated
using (private.team_parcel_visible(record_id));

create function private.guard_team_count_parcel()
returns trigger language plpgsql security invoker set search_path=''
as $$
begin
  if tg_op='DELETE' or old.ended_at is not null
    or (new.id,new.record_id,new.pallets,new.cases,new.units,new.method,new.weighing,new.recorded_at,new.replaces_id)
      is distinct from (old.id,old.record_id,old.pallets,old.cases,old.units,old.method,old.weighing,old.recorded_at,old.replaces_id)
  then raise exception 'Count parcels are append-only'; end if;
  return new;
end;
$$;
revoke all on function private.guard_team_count_parcel() from public,anon,authenticated,service_role;
create trigger guard_team_count_parcel before update or delete on public.team_count_parcels
for each row execute function private.guard_team_count_parcel();

-- The record guard copies the old total into the history before the update is applied,
-- so the row read here is still the old one: the history keeps whether it was excluded.
create function private.team_history_excluded()
returns trigger language plpgsql security invoker set search_path=''
as $$
begin
  select excluded_at into new.excluded_at from public.team_count_records where id=new.record_id;
  return new;
end;
$$;
revoke all on function private.team_history_excluded() from public,anon,authenticated,service_role;
create trigger team_history_excluded before insert on public.team_count_record_history
for each row execute function private.team_history_excluded();

-- Existing counts (rule 7): the current total becomes a single parcel.
insert into public.team_count_parcels(record_id,pallets,cases,units,method,weighing,recorded_at)
select id,pallets,cases,units,method,weighing,recorded_at from public.team_count_records;

-- Rewrites the record from its active parcels (new revision). No active parcel: not counted.
create function private.sync_team_record(p_record uuid,p_bpu integer,p_pallet_size integer)
returns public.team_count_records language plpgsql security invoker set search_path=''
as $$
declare saved public.team_count_records; n bigint; p bigint; c bigint; u bigint; all_weight boolean; w jsonb;
begin
  select count(*),sum(pallets),sum(cases),sum(units),bool_and(method='weight') into n,p,c,u,all_weight
    from public.team_count_parcels where record_id=p_record and ended_at is null;
  if p>2147483647 or c>2147483647 or u>2147483647 then
    raise exception using errcode='22023',message='Quantity too large'; end if;
  if all_weight then
    select jsonb_build_object('rounds',(select jsonb_agg(x order by q.recorded_at,q.id,o)
        from public.team_count_parcels q,jsonb_array_elements(q.weighing->'rounds') with ordinality y(x,o)
        where q.record_id=p_record and q.ended_at is null),
      'visualCases',sum((weighing->>'visualCases')::bigint),'grossG',sum((weighing->>'grossG')::numeric),
      'boxes',sum((weighing->>'boxes')::bigint),'tareG',max((weighing->>'tareG')::numeric),
      'weightAvgG',max((weighing->>'weightAvgG')::numeric),'netG',sum((weighing->>'netG')::numeric),'parcels',count(*))
      into w from public.team_count_parcels where record_id=p_record and ended_at is null;
  end if;
  update public.team_count_records set pallets=coalesce(p,0),cases=coalesce(c,0),units=coalesce(u,0),
    pallet_size_at_entry=p_pallet_size,bpu_at_entry=p_bpu,
    method=case when all_weight then 'weight' else 'manual' end,weighing=w,
    excluded_at=case when n=0 then now() end,revision=revision+1
    where id=p_record returning * into saved;
  if (saved.quantity_units)>9007199254740991 then
    raise exception using errcode='22023',message='Quantity too large'; end if;
  return saved;
end;
$$;
revoke all on function private.sync_team_record(uuid,integer,integer) from public,anon,authenticated,service_role;

drop function public.save_team_count(uuid,uuid,text,bigint,integer,integer,integer,boolean,integer,integer,numeric,numeric,jsonb);
drop function private.save_team_count(uuid,uuid,text,bigint,integer,integer,integer,boolean,integer,integer,numeric,numeric,jsonb);

-- As 20261021104000, plus p_parcel: null adds a parcel (or makes the first count);
-- a parcel id replaces that parcel. The total is never sent by the screen any more.
create function private.save_team_count(
  p_team uuid,p_command uuid,p_brand text,p_revision bigint,p_parcel uuid,
  p_pallets integer,p_cases integer,p_units integer,p_weight boolean,
  p_bpu integer,p_pallet_size integer,p_weight_avg numeric,p_tare numeric,p_weighing jsonb
) returns jsonb language plpgsql security definer set search_path=''
as $$
declare f public.team_flows; actor public.team_memberships; a public.team_slot_assignments;
  item public.inventory_items; previous public.team_count_records; saved public.team_count_records;
  payload jsonb; command private.team_count_commands; wh uuid; tare numeric; v_weighing jsonb;
  v_method text; replaced uuid; added uuid;
begin
  if auth.uid() is null or private.is_admin() or not private.team_flow_visible(p_team,false) then
    raise exception using errcode='42501',message='Count operation not authorized';
  end if;
  select * into f from public.team_flows where team_id=p_team for update;
  select * into actor from public.team_memberships where team_id=p_team and user_id=auth.uid()
    and departed_at is null and access_revoked_at is null;
  if actor.id is null or actor.role<>'counter' or not private.team_flow_visible(p_team,false) then
    raise exception using errcode='42501',message='Count operation not authorized';
  end if;
  if p_command is null or p_brand is null or p_weight is null or p_pallets is null
    or p_cases is null or p_units is null or least(p_pallets,p_cases,p_units)<0
    or p_revision<0 or (not p_weight and p_weighing is not null) then
    raise exception using errcode='22023',message='Invalid count'; end if;
  payload:=jsonb_build_array(p_brand,p_revision,p_pallets,p_cases,p_units,p_weight,p_bpu,p_pallet_size,p_weight_avg,p_tare,p_weighing,p_parcel);
  select * into command from private.team_count_commands where team_id=p_team and command_id=p_command;
  if command.command_id is not null then
    if command.actor_id<>auth.uid() or command.payload<>payload then
      raise exception using errcode='22023',message='Command identifier already used'; end if;
    return command.receipt;
  end if;
  if f.phase<>'counting' or f.frozen_at is not null or actor.finish_state<>'counting' then
    raise exception using errcode='42501',message='Counting is blocked'; end if;
  select * into a from public.team_slot_assignments where team_id=p_team and membership_id=actor.id and ended_at is null;
  if a.id is null then raise exception using errcode='42501',message='No counting assignment'; end if;
  select s.warehouse_id,coalesce(s.box_tare_g,300) into wh,tare from public.teams t
    join public.count_sessions s on s.id=t.session_id where t.id=p_team and s.status<>'fechada';
  select * into item from public.inventory_items where brand_code=p_brand and warehouse_id=wh for share;
  if item.brand_code is null then raise exception using errcode='42501',message='Item outside warehouse'; end if;
  if (item.bpu,coalesce(item.pallet_size,0),coalesce(item.weight_avg,0),tare)
    is distinct from (p_bpu,p_pallet_size,p_weight_avg,p_tare) then
    raise exception using errcode='40001',message='Product changed; refresh before counting'; end if;
  if item.bpu<1 or (p_pallets>0 and coalesce(item.pallet_size,0)=0)
    or (item.bpu=1 and (p_pallets>0 or p_cases>0))
    or (p_weight and (coalesce(item.weight_avg,0)<=0 or p_pallets<>0)) then
    raise exception using errcode='22023',message='Counting method unavailable'; end if;
  if p_weight then v_weighing:=private.team_weighing(p_weighing,p_pallets,p_cases,p_units,item.weight_avg,tare); end if;
  if ((p_pallets::bigint*coalesce(item.pallet_size,0)+p_cases)*item.bpu+p_units)>9007199254740991 then
    raise exception using errcode='22023',message='Quantity too large'; end if;
  v_method:=case when p_weight then 'weight' else 'manual' end;
  select * into previous from public.team_count_records where team_id=p_team and slot_id=a.slot_id and brand_code=p_brand;
  -- An excluded item reads as not counted, so the screen sends no revision for it.
  if (previous.id is null or previous.excluded_at is not null) and p_revision is not null
    or previous.id is not null and (previous.assignment_id<>a.id
      or previous.excluded_at is null and previous.revision is distinct from p_revision) then
    raise exception using errcode='40001',message='Count changed; refresh before editing'; end if;
  if p_parcel is not null then
    update public.team_count_parcels set ended_at=now(),ended_reason='edited',ended_by=auth.uid()
      where id=p_parcel and record_id=previous.id and ended_at is null returning id into replaced;
    if replaced is null then raise exception using errcode='40001',message='Count changed; refresh before editing'; end if;
  end if;
  if previous.id is null then
    insert into public.team_count_records(team_id,assignment_id,slot_id,brand_code,pallets,cases,units,
      pallet_size_at_entry,bpu_at_entry,method,weighing)
    values(p_team,a.id,a.slot_id,p_brand,p_pallets,p_cases,p_units,coalesce(item.pallet_size,0),item.bpu,
      v_method,v_weighing) returning * into saved;
  end if;
  insert into public.team_count_parcels(record_id,pallets,cases,units,method,weighing,replaces_id)
  values(coalesce(saved.id,previous.id),p_pallets,p_cases,p_units,v_method,v_weighing,replaced) returning id into added;
  if previous.id is not null then saved:=private.sync_team_record(previous.id,item.bpu,coalesce(item.pallet_size,0)); end if;
  command.receipt:=jsonb_build_object('revision',saved.revision::text,
    'final_cases',saved.quantity_units/item.bpu,'final_units',saved.quantity_units%item.bpu,'brand_name',item.brand_name,
    'parcel',added);
  insert into private.team_count_commands values(p_team,p_command,auth.uid(),payload,command.receipt);
  return command.receipt;
end;
$$;
revoke all on function private.save_team_count(uuid,uuid,text,bigint,uuid,integer,integer,integer,boolean,integer,integer,numeric,numeric,jsonb)
  from public,anon,authenticated,service_role;
create function public.save_team_count(p_team uuid,p_command uuid,p_brand text,p_revision bigint,p_parcel uuid,
  p_pallets integer,p_cases integer,p_units integer,p_weight boolean,
  p_bpu integer,p_pallet_size integer,p_weight_avg numeric,p_tare numeric,p_weighing jsonb default null)
returns jsonb language sql security invoker set search_path='' as $$
  select private.save_team_count(p_team,p_command,p_brand,p_revision,p_parcel,p_pallets,p_cases,p_units,p_weight,
    p_bpu,p_pallet_size,p_weight_avg,p_tare,p_weighing);
$$;
revoke all on function public.save_team_count(uuid,uuid,text,bigint,uuid,integer,integer,integer,boolean,integer,integer,numeric,numeric,jsonb)
  from public,anon,authenticated,service_role;
grant execute on function public.save_team_count(uuid,uuid,text,bigint,uuid,integer,integer,integer,boolean,integer,integer,numeric,numeric,jsonb),
  private.save_team_count(uuid,uuid,text,bigint,uuid,integer,integer,integer,boolean,integer,integer,numeric,numeric,jsonb)
  to authenticated;

-- Exclusion. The personal PIN is checked by the server action, which calls this under
-- the person's own one-off session (same model as the signature, R11).
create function private.exclude_team_count_parcel(p_team uuid,p_command uuid,p_brand text,p_revision bigint,p_parcel uuid)
returns jsonb language plpgsql security definer set search_path=''
as $$
declare f public.team_flows; actor public.team_memberships; a public.team_slot_assignments;
  previous public.team_count_records; saved public.team_count_records; payload jsonb;
  command private.team_count_commands; ended uuid;
begin
  if auth.uid() is null or private.is_admin() or not private.team_flow_visible(p_team,false) then
    raise exception using errcode='42501',message='Count operation not authorized';
  end if;
  select * into f from public.team_flows where team_id=p_team for update;
  select * into actor from public.team_memberships where team_id=p_team and user_id=auth.uid()
    and departed_at is null and access_revoked_at is null;
  if actor.id is null or actor.role<>'counter' then
    raise exception using errcode='42501',message='Count operation not authorized';
  end if;
  if p_command is null or p_brand is null or p_revision is null or p_parcel is null then
    raise exception using errcode='22023',message='Invalid count'; end if;
  payload:=jsonb_build_array('exclude',p_brand,p_revision,p_parcel);
  select * into command from private.team_count_commands where team_id=p_team and command_id=p_command;
  if command.command_id is not null then
    if command.actor_id<>auth.uid() or command.payload<>payload then
      raise exception using errcode='22023',message='Command identifier already used'; end if;
    return command.receipt;
  end if;
  if f.phase<>'counting' or f.frozen_at is not null or actor.finish_state<>'counting' then
    raise exception using errcode='42501',message='Counting is blocked'; end if;
  select * into a from public.team_slot_assignments where team_id=p_team and membership_id=actor.id and ended_at is null;
  if a.id is null then raise exception using errcode='42501',message='No counting assignment'; end if;
  select * into previous from public.team_count_records where team_id=p_team and slot_id=a.slot_id and brand_code=p_brand;
  if previous.id is null or previous.excluded_at is not null or previous.assignment_id<>a.id
    or previous.revision<>p_revision then
    raise exception using errcode='40001',message='Count changed; refresh before editing'; end if;
  update public.team_count_parcels set ended_at=now(),ended_reason='excluded',ended_by=auth.uid()
    where id=p_parcel and record_id=previous.id and ended_at is null returning id into ended;
  if ended is null then raise exception using errcode='40001',message='Count changed; refresh before editing'; end if;
  saved:=private.sync_team_record(previous.id,previous.bpu_at_entry,previous.pallet_size_at_entry);
  command.receipt:=jsonb_build_object('revision',saved.revision::text,
    'final_cases',saved.quantity_units/saved.bpu_at_entry,'final_units',saved.quantity_units%saved.bpu_at_entry,
    'brand_name',(select brand_name from public.inventory_items where brand_code=p_brand),
    'excluded',saved.excluded_at is not null);
  insert into private.team_count_commands values(p_team,p_command,auth.uid(),payload,command.receipt);
  return command.receipt;
end;
$$;
revoke all on function private.exclude_team_count_parcel(uuid,uuid,text,bigint,uuid) from public,anon,authenticated,service_role;
create function public.exclude_team_count_parcel(p_team uuid,p_command uuid,p_brand text,p_revision bigint,p_parcel uuid)
returns jsonb language sql security invoker set search_path='' as $$
  select private.exclude_team_count_parcel(p_team,p_command,p_brand,p_revision,p_parcel);
$$;
revoke all on function public.exclude_team_count_parcel(uuid,uuid,text,bigint,uuid) from public,anon,authenticated,service_role;
grant execute on function public.exclude_team_count_parcel(uuid,uuid,text,bigint,uuid),
  private.exclude_team_count_parcel(uuid,uuid,text,bigint,uuid) to authenticated;

-- Excluded items are not counted: the comparison (and so results and reconciliation) skips them.
create or replace function private.team_comparison(p_team uuid)
returns table(brand_code text, status text, tolerance_limit bigint, cells jsonb)
language sql stable security invoker set search_path = ''
as $$
  with slot as (
    select s.id slot_id, s.ordinal, a.membership_id active_member
    from public.team_count_slots s
    left join public.team_slot_assignments a on a.team_id=s.team_id and a.slot_id=s.id and a.ended_at is null
    left join public.team_memberships m on m.team_id=a.team_id and m.id=a.membership_id and m.role='counter'
    where s.team_id=p_team
  ), cell as (
    select b.brand_code, q.ordinal, coalesce(ra.membership_id,q.active_member) membership_id,
      r.id record_id, r.quantity_units, r.method
    from (select distinct c.brand_code from public.team_count_records c where c.team_id=p_team and c.excluded_at is null) b
    cross join slot q
    left join public.team_count_records r
      on r.team_id=p_team and r.slot_id=q.slot_id and r.brand_code=b.brand_code and r.excluded_at is null
    left join public.team_slot_assignments ra on ra.team_id=r.team_id and ra.id=r.assignment_id
    where q.active_member is not null or r.id is not null
  )
  select c.brand_code,
    case
      when bool_or(c.record_id is null) then 'reconcile'
      when min(c.quantity_units)=max(c.quantity_units) then 'equal'
      when bool_and(c.method='weight')
        and max(c.quantity_units)-min(c.quantity_units) <= greatest(1, max(c.quantity_units)*2/100) then 'tolerance'
      else 'reconcile'
    end,
    greatest(1, coalesce(max(c.quantity_units),0)*2/100),
    jsonb_agg(jsonb_build_object('membershipId',c.membership_id,'recordId',c.record_id,
      'quantity',c.quantity_units::text,'method',c.method) order by c.ordinal)
  from cell c group by c.brand_code;
$$;

-- As 20261124100000, plus: excluded records are skipped and the author gets their active parcels.
create or replace function private.read_team_count(p_team uuid)
returns jsonb language plpgsql stable security definer set search_path=''
as $$
declare actor public.team_memberships; f public.team_flows; monitor boolean; auditor boolean;
begin
  auditor:=private.auditor_can_read_team(p_team);
  if not (private.team_flow_visible(p_team,false) or auditor) then
    raise exception using errcode='42501',message='Team access unavailable';
  end if;
  select * into strict f from public.team_flows where team_id=p_team;
  select * into actor from public.team_memberships where team_id=p_team and user_id=auth.uid()
    and departed_at is null and access_revoked_at is null;
  monitor:=private.is_admin() or actor.role='independent' or auditor;
  if not exists(select 1 from public.teams t join public.count_sessions s on s.id=t.session_id
    where t.id=p_team and s.status<>'fechada') or f.phase='closed' then
    raise exception using errcode='42501',message='Team access unavailable';
  end if;
  return jsonb_build_object(
    'teamId',p_team,'phase',f.phase,'revision',f.revision::text,
    'role',case when private.is_admin() then 'admin' when auditor then 'auditor' else actor.role end,
    'membershipId',actor.id,'finishState',actor.finish_state,
    'teamName',(select team_name from public.teams where id=p_team),
    'warehouseName',(select w.name from public.teams t join public.count_sessions s on s.id=t.session_id
      join public.warehouses w on w.id=s.warehouse_id where t.id=p_team),
    'members',coalesce((select jsonb_agg(jsonb_build_object('id',m.id,'name',m.display_name,
      'role',m.role,'order',m.display_order,'finishState',m.finish_state,'departed',m.departed_at is not null) order by m.display_order)
      from public.team_memberships m where m.team_id=p_team),'[]'),
    'records',coalesce((select jsonb_agg(jsonb_build_object('brandCode',r.brand_code,
      'membershipId',a.membership_id,'pallets',r.pallets,'cases',r.cases,'units',r.units,
      'quantity',r.quantity_units::text,'method',r.method,'revision',r.revision::text)
      -- Parcels only for their author (blind count).
      || case when a.membership_id=actor.id then jsonb_build_object('parcels',(select jsonb_agg(jsonb_build_object(
        'id',p.id,'pallets',p.pallets,'cases',p.cases,'units',p.units,'method',p.method,'recordedAt',p.recorded_at)
        order by p.recorded_at,p.id) from public.team_count_parcels p where p.record_id=r.id and p.ended_at is null))
        else '{}'::jsonb end order by r.brand_code)
      from public.team_count_records r join public.team_slot_assignments a on a.id=r.assignment_id
      where r.team_id=p_team and r.excluded_at is null and (monitor or a.membership_id=actor.id)),'[]')
  );
end;
$$;

-- As 20261204100000, plus the parcels.
create or replace function private.delete_team_session(p_session uuid)
returns uuid[] language plpgsql security definer set search_path=''
as $$
declare teams uuid[]; logins uuid[]; tab text;
  guarded constant text[] := array['public.count_sessions','public.team_flows','public.team_memberships',
    'public.team_count_slots','public.team_slot_assignments','public.team_count_records',
    'public.team_count_record_history','public.team_count_parcels','public.team_finish_events','public.team_departures',
    'public.team_item_decisions','public.team_reconciliations','public.team_recount_items',
    'public.team_admin_reviews','public.team_confirmations','public.team_result_items',
    'public.team_result_versions','private.team_setup_receipts'];
begin
  if auth.uid() is null or not private.is_admin() then
    raise exception using errcode='42501',message='Not authorized';
  end if;
  perform pg_catalog.pg_advisory_xact_lock(6969, 1);
  perform 1 from public.count_sessions where id=p_session for update;
  if not found then raise exception using errcode='22023',message='Session not found'; end if;
  if exists (select 1 from public.team_session_results where session_id=p_session) then
    raise exception 'A session with an official result cannot be deleted';
  end if;
  select coalesce(array_agg(t.id), '{}') into teams from public.teams t where t.session_id=p_session;
  if not exists (select 1 from public.team_flows where team_id=any(teams)) then
    raise exception 'Not a team session';
  end if;
  select coalesce(array_agg(distinct m.user_id), '{}') into logins from public.team_memberships m where m.team_id=any(teams);
  -- Transaction-local: the locks keep every other transaction out until commit re-enables them.
  foreach tab in array guarded loop
    execute format('alter table %s disable trigger user', tab);
  end loop;
  delete from public.team_count_parcels p using public.team_count_records r
    where p.record_id=r.id and r.team_id=any(teams);
  delete from public.team_count_record_history h using public.team_count_records r
    where h.record_id=r.id and r.team_id=any(teams);
  delete from public.team_item_decisions where team_id=any(teams);
  delete from public.team_reconciliations where team_id=any(teams);
  delete from public.team_recount_items where team_id=any(teams);
  delete from public.team_confirmations where team_id=any(teams);
  delete from public.team_finish_events where team_id=any(teams);
  delete from public.team_departures where team_id=any(teams);
  delete from public.team_admin_reviews where team_id=any(teams);
  delete from public.team_result_items where team_id=any(teams);
  update public.team_flows set result_version_id=null where team_id=any(teams) and result_version_id is not null;
  delete from public.team_result_versions where team_id=any(teams);
  delete from public.team_count_records where team_id=any(teams);
  delete from public.team_slot_assignments where team_id=any(teams);
  delete from public.team_count_slots where team_id=any(teams);
  delete from public.team_memberships where team_id=any(teams);
  delete from private.team_count_commands where team_id=any(teams);
  delete from private.team_setup_receipts where session_id=p_session;
  delete from public.team_flows where team_id=any(teams);
  delete from private.team_setup_jobs where session_id=p_session;
  delete from public.count_sessions where id=p_session; -- cascades: teams, auditors, approvals, combined results
  foreach tab in array guarded loop
    execute format('alter table %s enable trigger user', tab);
  end loop;
  return logins;
end;
$$;

commit;
