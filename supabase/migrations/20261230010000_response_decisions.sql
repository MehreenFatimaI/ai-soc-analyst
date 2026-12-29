-- What a user decided about each suggested response action. To change a decision, it is deleted and added again.

create table public.response_decisions (
  analysis_id uuid not null references public.analyses (id) on delete cascade,
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  action text not null check (char_length(action) between 1 and 200),
  decision text not null check (decision in ('approved', 'rejected')),
  decided_at timestamptz not null default now(),
  primary key (analysis_id, action)
);

create index response_decisions_user on public.response_decisions (user_id);

alter table public.response_decisions enable row level security;

revoke all on public.response_decisions from anon, authenticated;
grant select, delete on public.response_decisions to authenticated;
grant insert (analysis_id, action, decision) on public.response_decisions to authenticated;

create policy "Users read their own decisions" on public.response_decisions
  for select to authenticated using ((select auth.uid()) = user_id);
-- The inner query only sees the user's own analyses, so a decision cannot be added to someone else's.
create policy "Users add decisions to their own analyses" on public.response_decisions
  for insert to authenticated
  with check (
    (select auth.uid()) = user_id
    and exists (select 1 from public.analyses where analyses.id = analysis_id)
  );
create policy "Users delete their own decisions" on public.response_decisions
  for delete to authenticated using ((select auth.uid()) = user_id);
