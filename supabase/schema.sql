-- Run once in a new FREE Supabase project's SQL editor.
-- Create your one user in Authentication > Users, then disable public signups.
create table public.backlog_libraries (
  owner uuid primary key references auth.users(id) on delete cascade,
  revision bigint not null default 1,
  payload jsonb not null check (jsonb_typeof(payload) = 'object'),
  updated_at timestamptz not null default now()
);
alter table public.backlog_libraries enable row level security;
revoke all on public.backlog_libraries from anon;
grant select, insert, update on public.backlog_libraries to authenticated;
create policy "Owner reads library" on public.backlog_libraries for select to authenticated using (owner = (select auth.uid()));
create policy "Owner inserts library" on public.backlog_libraries for insert to authenticated with check (owner = (select auth.uid()));
create policy "Owner updates library" on public.backlog_libraries for update to authenticated using (owner = (select auth.uid())) with check (owner = (select auth.uid()));
-- Compare-and-swap prevents an older device from silently replacing newer cloud data.
create function public.save_backlog(new_payload jsonb, expected_revision bigint)
returns jsonb language plpgsql security invoker set search_path = '' as $$
declare current_revision bigint; next_revision bigint;
begin
 if auth.uid() is null then raise exception 'Sign in first'; end if;
 if new_payload->>'version' is distinct from '1' or jsonb_typeof(new_payload->'games') is distinct from 'array' then raise exception 'Invalid library'; end if;
 if octet_length(new_payload::text)>10000000 then raise exception 'Library exceeds 10 MB'; end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(auth.uid()::text,0));
 select revision into current_revision from public.backlog_libraries where owner=auth.uid() for update;
 if coalesce(current_revision,0) is distinct from expected_revision then
  raise exception 'Cloud library changed. Export your local backup, load cloud, then merge the backup before saving.';
 end if;
 next_revision:=coalesce(current_revision,0)+1;
 insert into public.backlog_libraries(owner,revision,payload) values(auth.uid(),next_revision,new_payload)
 on conflict(owner) do update set revision=excluded.revision,payload=excluded.payload,updated_at=now();
 return jsonb_build_object('revision',next_revision);
end; $$;
revoke all on function public.save_backlog(jsonb,bigint) from public, anon;
grant execute on function public.save_backlog(jsonb,bigint) to authenticated;
