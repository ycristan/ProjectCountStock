-- Force Close and Delete for versioned team sessions (Yuri, 04/12). Both buttons on the session
-- list only knew the legacy team model: on a versioned session Force Close did nothing and Delete
-- was refused by guard_legacy_team_flow_write, both without telling the admin.
--
-- Force Close: admin only. Every team still in progress is frozen: its members lose access and the
-- session becomes 'fechada', which every team write already refuses ("Session is closed"). Counts
-- and history stay for the Audit Count; there is no official result. Who and when is recorded.
-- Delete: admin only, never a session with an official result. Removes the session with its teams,
-- counts and history in one transaction and returns the team login ids, which the server action
-- then removes from Auth. The append-only guards are disabled only inside this transaction, with
-- the team tables locked; foreign keys stay on, so nothing can be left behind.
begin;

create table public.team_session_force_closes (
  session_id uuid primary key references public.count_sessions(id) on delete cascade,
  closed_by uuid not null references auth.users(id),
  closed_at timestamptz not null default now()
);
alter table public.team_session_force_closes enable row level security;
revoke all on public.team_session_force_closes from public, anon, authenticated;
-- guard_legacy_team_flow_write runs as the caller: it must be able to look here. No policy,
-- so a caller sees no row; the forced close itself runs as the function owner.
grant select on public.team_session_force_closes to authenticated;

-- Same guard as before, plus: a forced close may set the session to 'fechada'.
create or replace function private.guard_legacy_team_flow_write()
returns trigger language plpgsql set search_path = ''
as $$
declare target_id uuid;
begin
  if tg_table_name='count_sessions' then
    target_id := old.id;
    if (tg_op='DELETE' or new.status is distinct from old.status) and exists (
      select 1 from public.team_flows f join public.teams t on t.id=f.team_id where t.session_id=target_id
    ) and not (tg_op='UPDATE' and new.status='fechada'
      and (exists (select 1 from public.team_session_results where session_id=target_id)
        or exists (select 1 from public.team_session_force_closes where session_id=target_id))) then
      raise exception 'Use the versioned team session workflow';
    end if;
  else
    if tg_op='DELETE' then target_id := old.team_id; else target_id := new.team_id; end if;
    if exists (select 1 from public.team_flows where team_id=target_id)
      or (tg_op='UPDATE' and exists (select 1 from public.team_flows where team_id=old.team_id)) then
      raise exception 'Legacy writes cannot change a versioned team';
    end if;
  end if;
  if tg_op='DELETE' then return old; else return new; end if;
end;
$$;

create function private.force_close_team_session(p_session uuid)
returns jsonb language plpgsql security definer set search_path=''
as $$
declare s public.count_sessions; revoked integer;
begin
  if auth.uid() is null or not private.is_admin() then
    raise exception using errcode='42501',message='Not authorized';
  end if;
  perform pg_catalog.pg_advisory_xact_lock(6969, 1);
  select * into s from public.count_sessions where id=p_session for update;
  if s.id is null then raise exception using errcode='22023',message='Session not found'; end if;
  if s.status='fechada' then raise exception 'Session is already closed'; end if;
  if not exists (select 1 from public.team_flows f join public.teams t on t.id=f.team_id where t.session_id=p_session) then
    raise exception 'Not a team session';
  end if;
  perform 1 from public.team_flows f join public.teams t on t.id=f.team_id
    where t.session_id=p_session order by f.team_id for update of f;
  -- Before the session closes: the membership guard only accepts changes in an open session.
  update public.team_memberships m set access_revoked_at=now()
    from public.teams t join public.team_flows f on f.team_id=t.id
    where t.session_id=p_session and m.team_id=t.id and m.access_revoked_at is null and f.phase<>'closed'
      and (f.frozen_at is null or f.phase='signing');
  get diagnostics revoked = row_count;
  insert into public.team_session_force_closes(session_id, closed_by) values (p_session, auth.uid());
  update public.count_sessions set status='fechada' where id=p_session;
  return jsonb_build_object('revoked', revoked);
end;
$$;

create function private.delete_team_session(p_session uuid)
returns uuid[] language plpgsql security definer set search_path=''
as $$
declare teams uuid[]; logins uuid[]; tab text;
  guarded constant text[] := array['public.count_sessions','public.team_flows','public.team_memberships',
    'public.team_count_slots','public.team_slot_assignments','public.team_count_records',
    'public.team_count_record_history','public.team_finish_events','public.team_departures',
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

revoke all on function private.force_close_team_session(uuid), private.delete_team_session(uuid)
  from public, anon, authenticated, service_role;
create function public.force_close_team_session(p_session uuid)
returns jsonb language sql security invoker set search_path='' as $$ select private.force_close_team_session(p_session); $$;
create function public.delete_team_session(p_session uuid)
returns uuid[] language sql security invoker set search_path='' as $$ select private.delete_team_session(p_session); $$;
revoke all on function public.force_close_team_session(uuid), public.delete_team_session(uuid)
  from public, anon, authenticated, service_role;
grant execute on function public.force_close_team_session(uuid), private.force_close_team_session(uuid),
  public.delete_team_session(uuid), private.delete_team_session(uuid) to authenticated;

commit;
