# DragonslayerThe1st — React + TypeScript + Vite

The React application provides the persistent navigation shell. All six original pages are retained in `public/legacy` and loaded inside the shell so their existing interactions, settings, game logic, music controls, and visualizer are not discarded during the migration. Pages can be converted to native React components one at a time after feature parity is verified.

## Local development

```bash
npm install
npm run dev
```

## Checks and production build

```bash
npm run typecheck
npm run build
npm run preview
```

The production output is written to `dist/`.

## Render static-site settings — only after the build is green

- Root directory: `frontend`
- Build command: `npm install && npm run build`
- Publish directory: `dist`

Do not change the live Render settings before the GitHub Actions build passes and the preview has been checked. The root-level HTML site remains intact as a rollback path. The legacy pages and their relative assets must remain under `public/legacy` and `public/assets` respectively.
