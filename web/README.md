# TraceWard AI web app

Next.js frontend of the AI SOC Analyst. The Python package `socanalyst` stays the source of truth for detection.

```bash
npm install
npm run dev        # http://localhost:3000
npm run lint
npm run typecheck
npm run build
```

- `src/app`: routes. `(workspace)` holds the pages that share the sidebar.
- `src/components`: `shell` (navigation), `ui` (shared parts), `overview` (dashboard).
- `src/lib/overview.ts`: data types and `getOverview()`, the one place that will call the API.
- `src/data/demo-overview.json`: real engine output for a synthetic sample. Refresh it from the repository root with
  `python scripts/export_overview.py samples/attack_scenario.log web/src/data/demo-overview.json`.
