begin;
select plan(1);
-- PostgREST 14 repeats a transaction refused with 40001 forever: the phone hangs (26/12).
select is_empty($$select p.proname from pg_proc p join pg_namespace n on n.oid=p.pronamespace
  where n.nspname in ('public','private') and p.prosrc like '%40001%'$$,
  'No function refuses a stale screen with 40001; use PT409');
select * from finish();
rollback;
