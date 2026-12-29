-- Saved log analyses. The log itself is a file in the private "logs" bucket; this table keeps its path and result.

create table public.analyses (
  id uuid primary key,
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  file_name text not null check (char_length(file_name) between 1 and 255),
  file_path text not null generated always as (user_id::text || '/' || id::text || '.log') stored,
  lines_read integer not null check (lines_read >= 0),
  incident_count integer not null check (incident_count >= 0),
  alert_count integer not null check (alert_count >= 0),
  severity text check (severity in ('low', 'medium', 'high', 'critical')),
  result jsonb not null,
  created_at timestamptz not null default now()
);

create index analyses_user_created on public.analyses (user_id, created_at desc);

alter table public.analyses enable row level security;

revoke all on public.analyses from anon, authenticated;
grant select, delete on public.analyses to authenticated;
grant insert (id, file_name, lines_read, incident_count, alert_count, severity, result)
  on public.analyses to authenticated;

create policy "Users read their own analyses" on public.analyses
  for select to authenticated using ((select auth.uid()) = user_id);
create policy "Users add their own analyses" on public.analyses
  for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "Users delete their own analyses" on public.analyses
  for delete to authenticated using ((select auth.uid()) = user_id);

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('logs', 'logs', false, 4194304, array['text/plain']);

-- Every file lives in a folder named after its owner.
create policy "Users read their own logs" on storage.objects
  for select to authenticated
  using (bucket_id = 'logs' and (storage.foldername(name))[1] = (select auth.uid())::text);
create policy "Users add their own logs" on storage.objects
  for insert to authenticated
  with check (bucket_id = 'logs' and (storage.foldername(name))[1] = (select auth.uid())::text);
create policy "Users delete their own logs" on storage.objects
  for delete to authenticated
  using (bucket_id = 'logs' and (storage.foldername(name))[1] = (select auth.uid())::text);
