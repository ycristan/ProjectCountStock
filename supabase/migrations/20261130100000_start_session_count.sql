-- "Start session count" (Yuri, 02/11; TEAM_COUNT_PLAN.md, findings item 2): one press starts every
-- team of the session that is still in setup, in a single transaction. Same rule as starting one
-- team (private.start_team_count): admin only, open session, setup -> counting with revision + 1.
-- Teams already counting are left alone, so a double click or retry starts nothing twice.
-- Additive only: no existing function, table or row is changed.
begin;

create function private.start_session_count(p_session uuid)
returns jsonb language plpgsql security definer set search_path=''
as $$
declare started integer;
begin
  if auth.uid() is null or not private.is_admin() then
    raise exception using errcode='42501',message='Only admin can start counting';
  end if;
  perform 1 from public.count_sessions where id=p_session and status<>'fechada' for share;
  if not found then raise exception 'Session unavailable'; end if;
  -- Lock in team order, the same order a single-team start takes, so two admins cannot deadlock.
  perform 1 from public.team_flows f join public.teams t on t.id=f.team_id
    where t.session_id=p_session order by f.team_id for update of f;
  update public.team_flows f set phase='counting',revision=f.revision+1
    from public.teams t
    where t.id=f.team_id and t.session_id=p_session and f.phase='setup' and f.frozen_at is null;
  get diagnostics started = row_count;
  return jsonb_build_object('started',started);
end;
$$;
revoke all on function private.start_session_count(uuid) from public,anon,authenticated,service_role;

create function public.start_session_count(p_session uuid)
returns jsonb language sql security invoker set search_path='' as $$ select private.start_session_count(p_session); $$;
revoke all on function public.start_session_count(uuid) from public,anon,authenticated,service_role;
grant execute on function public.start_session_count(uuid),private.start_session_count(uuid) to authenticated;

commit;
