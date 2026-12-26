-- Two people of one team holding Finish together froze a phone for two minutes (test of 26/12).
-- A stale revision was refused with SQLSTATE 40001, and the API version in production (PostgREST
-- 14.5) repeats a 40001 transaction without end. PT409 is answered at once as HTTP 409.
-- Only the error code changes: owner, grants, checks and messages of each function stay the same.
begin;
do $$
declare fn oid; changed integer := 0;
begin
  for fn in select p.oid from pg_catalog.pg_proc p join pg_catalog.pg_namespace n on n.oid=p.pronamespace
    where n.nspname in ('public','private') and p.prosrc like '%errcode=''40001''%' loop
    execute pg_catalog.replace(pg_catalog.pg_get_functiondef(fn),'errcode=''40001''','errcode=''PT409''');
    changed := changed + 1;
  end loop;
  if changed=0 or exists (select 1 from pg_catalog.pg_proc p join pg_catalog.pg_namespace n on n.oid=p.pronamespace
    where n.nspname in ('public','private') and p.prosrc like '%40001%') then
    raise exception 'Conflict code not replaced everywhere';
  end if;
end $$;
commit;
