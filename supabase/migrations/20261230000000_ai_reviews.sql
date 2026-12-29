-- What each AI model said about a saved analysis. One review per model; it is removed together with its analysis.

create table public.ai_reviews (
  analysis_id uuid not null references public.analyses (id) on delete cascade,
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  model text not null check (char_length(model) between 1 and 50),
  review jsonb not null,
  created_at timestamptz not null default now(),
  primary key (analysis_id, model)
);

create index ai_reviews_user on public.ai_reviews (user_id);

alter table public.ai_reviews enable row level security;

revoke all on public.ai_reviews from anon, authenticated;
grant select on public.ai_reviews to authenticated;
grant insert (analysis_id, model, review) on public.ai_reviews to authenticated;

create policy "Users read their own reviews" on public.ai_reviews
  for select to authenticated using ((select auth.uid()) = user_id);
-- The inner query only sees the user's own analyses, so a review cannot be added to someone else's.
create policy "Users add reviews to their own analyses" on public.ai_reviews
  for insert to authenticated
  with check (
    (select auth.uid()) = user_id
    and exists (select 1 from public.analyses where analyses.id = analysis_id)
  );
