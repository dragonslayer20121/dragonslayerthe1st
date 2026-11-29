# DragonslayerThe1st

Aayush's personal hub for anime worlds, games, projects and social links.

## Current site

The original static HTML/CSS/JavaScript website remains at the repository root and is kept intact as a rollback version.

## React migration

The new React + TypeScript + Vite application lives in `frontend/`.

- React navigation shell with responsive page tabs.
- All six original pages are preserved in `frontend/public/legacy/` so existing game logic, settings, content and page-specific effects continue to work while the migration proceeds.
- The migrated copy includes a self-contained ambient audio fallback, so it does not depend on a missing MP3 file.
- GitHub Actions checks TypeScript and creates a production build on frontend changes.

### Run locally

```bash
cd frontend
npm install
npm run dev
```

### Render deployment settings (when ready)

- Root directory: `frontend`
- Build command: `npm install && npm run build`
- Publish directory: `dist`

Do not switch the Render service until the build workflow is green and the deployed preview has been checked. The original root-level site is intentionally preserved for rollback.
