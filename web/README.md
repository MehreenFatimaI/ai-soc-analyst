# TraceWard AI web app

Next.js frontend of the AI SOC Analyst. The Python package `socanalyst` stays the source of truth for detection.

```bash
npm install
npm run dev        # http://localhost:3000
npm run lint
npm run typecheck
npm test           # access rules of the database
npm run build
```

- `src/app`: routes. `(site)` holds the public pages, `(auth)` login and registration,
  `(workspace)` the pages that share the sidebar.
- `src/components`: `site` and `home` (public pages), `shell` (navigation), `ui` (shared parts), `overview` (dashboard),
  `analyze` (log upload and its result).
- `src/app/api/analyses`: passes an uploaded log to the Python API. Start that API from the repository root with
  `python scripts/api.py`. Outside development, set `ANALYSIS_API_URL` to its address and
  `ANALYSIS_API_KEY` to its key (see `../docs/DEPLOYMENT.md`); without an address, upload is off.
- `src/lib/auth.ts`: accounts through Supabase. Copy `.env.example` to `.env.local` and fill in the project address and
  publishable key. The "Confirm signup" and "Reset password" email templates must contain `{{ .Token }}`, because the
  website asks for that code.
- `src/lib/history.ts`: saved logs and results. The tables, the private `logs` bucket and their access rules are in
  `../supabase/migrations`. Run those files once, in order, in the SQL editor of the Supabase project.
- `src/app/(workspace)/dashboard`: the saved results of the logged-in user, newest first. `/overview` stays the public demo.
- `src/lib/overview.ts`: data types and `getOverview()`, the data of the live demo.
- `src/data/demo-overview.json`: real engine output for a synthetic sample. Refresh it from the repository root with
  `python scripts/export_overview.py samples/attack_scenario.log web/src/data/demo-overview.json`.
