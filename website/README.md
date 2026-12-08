# website

Static site built with Vite and TypeScript.

- `npm ci`, then `npm run build` (projects `dist/data.json` from claims.json and results/, then builds `dist/`).
- `npm run check`: compares every field in `dist/data.json` back to claims.json and results/.
- `npm run preview`: serves `dist/` on 127.0.0.1.
- `python3 tools/check_export.py <export.json>`: checks a block export from the bench against `dist/data.json`.
- `SITE_BASE` sets the base path (default `./`).
