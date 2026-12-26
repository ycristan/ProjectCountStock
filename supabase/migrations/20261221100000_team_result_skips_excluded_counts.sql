-- Excluded counts leave the team result (bug found 2026-12-21 while capturing the briefing video).
-- Since parcels (20261209100000) an excluded count stays in team_count_records with excluded_at set,
-- and the comparison skips it. The result guards still required it in the sealed snapshot, so a
-- product whose only count was excluded made "Hold to submit to admin" fail with
-- "Result snapshot must contain exactly the counted products". Same functions, plus
-- "excluded_at is null" in the coverage check, the counted-product check and the source counts.

create or replace function private.guard_team_result_version()
returns trigger language plpgsql security invoker set search_path = ''
as $$
declare f public.team_flows;
begin
  if tg_op='DELETE' then raise exception 'Result versions cannot be deleted'; end if;
  if tg_op='UPDATE' and (old.sealed_at is not null or new.sealed_at is null
    or (to_jsonb(new)-'sealed_at') is distinct from (to_jsonb(old)-'sealed_at')) then
    raise exception 'Result version is immutable';
  end if;
  select * into strict f from public.team_flows where team_id=new.team_id for update;
  if f.phase <> 'admin_review' or f.frozen_at is not null or new.source_revision <> f.revision then
    raise exception 'Result snapshot requires current admin review';
  end if;
  if tg_op='INSERT' then
    if new.sealed_at is not null then raise exception 'Result version must be assembled before sealing'; end if;
    if not exists(select 1 from public.team_memberships where team_id=new.team_id and id=new.created_by
      and role='independent' and departed_at is null and access_revoked_at is null) then
      raise exception 'Result snapshot requires independent attribution';
    end if;
    select t.session_id,s.warehouse_id,w.name,t.team_name
      into new.session_id,new.warehouse_id,new.warehouse_name,new.team_name
      from public.teams t join public.count_sessions s on s.id=t.session_id
      join public.warehouses w on w.id=s.warehouse_id
      where t.id=new.team_id and s.status <> 'fechada';
    if new.session_id is null then raise exception 'Session is closed'; end if;
    select coalesce(jsonb_agg(jsonb_build_object(
      'membership_id',m.id,'user_id',m.user_id,'name',m.display_name,
      'role',m.role,'order',m.display_order,'joined_at',m.joined_at,
      'departed_at',m.departed_at) order by m.display_order),'[]'::jsonb)
      into new.participants from public.team_memberships m where m.team_id=new.team_id;
    new.created_at := clock_timestamp();
  else
    -- Exact coverage of the team's counted brands, never the full warehouse.
    if exists (
      select brand_code from public.team_count_records where team_id=new.team_id and excluded_at is null
      except select brand_code from public.team_result_items where version_id=new.id
    ) or exists (
      select brand_code from public.team_result_items where version_id=new.id
      except select brand_code from public.team_count_records where team_id=new.team_id and excluded_at is null
    ) then raise exception 'Result snapshot must contain exactly the counted products'; end if;
    new.sealed_at := clock_timestamp();
  end if;
  return new;
end;
$$;

create or replace function private.guard_team_result_item()
returns trigger language plpgsql security invoker set search_path = ''
as $$
declare v public.team_result_versions; f public.team_flows; i public.inventory_items;
begin
  if tg_op <> 'INSERT' then raise exception 'Result items are immutable'; end if;
  select * into strict f from public.team_flows where team_id=new.team_id for update;
  select * into strict v from public.team_result_versions where team_id=new.team_id and id=new.version_id;
  if v.sealed_at is not null then raise exception 'Sealed result cannot receive more products'; end if;
  if f.phase <> 'admin_review' or f.frozen_at is not null or v.source_revision <> f.revision then
    raise exception 'Result snapshot requires current admin review';
  end if;
  select * into strict i from public.inventory_items where brand_code=new.brand_code;
  if i.warehouse_id <> v.warehouse_id then raise exception 'Result product belongs to another warehouse'; end if;
  if not exists(select 1 from public.team_count_records where team_id=new.team_id and brand_code=new.brand_code and excluded_at is null) then
    raise exception 'Result product was not counted by this team';
  end if;
  if new.resolved_by is not null and not exists(select 1 from public.team_memberships
      where id=new.resolved_by and team_id=new.team_id and role='independent') then
    raise exception 'Only independent can be attributed a reconciliation';
  end if;
  new.brand_name:=i.brand_name; new.category:=i.category; new.category1:=i.category1;
  new.bpu:=i.bpu; new.pallet_size:=coalesce(i.pallet_size,0);
  new.weight_avg:=coalesce(i.weight_avg,0); new.brand_active:=i.brand_active;
  select coalesce(jsonb_agg(b.bin_location order by b.bin_location),'[]'::jsonb)
    into new.bin_locations from public.item_bin_locations b where b.brand_code=new.brand_code;
  select jsonb_agg(jsonb_build_object(
    'record_id',r.id,'revision',r.revision,'assignment_id',r.assignment_id,'slot_id',r.slot_id,
    'membership_id',m.id,'user_id',m.user_id,'name',m.display_name,
    'pallets',r.pallets,'cases',r.cases,'units',r.units,'pallet_size',r.pallet_size_at_entry,
    'bpu',r.bpu_at_entry,'quantity_units',r.quantity_units,'method',r.method,'recorded_at',r.recorded_at
  ) order by r.slot_id) into new.source_counts
  from public.team_count_records r
  join public.team_slot_assignments a on a.team_id=r.team_id and a.id=r.assignment_id
  join public.team_memberships m on m.team_id=a.team_id and m.id=a.membership_id
  where r.team_id=new.team_id and r.brand_code=new.brand_code and r.excluded_at is null;
  return new;
end;
$$;
