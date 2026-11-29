# DragonslayerThe1st — React + Vite migration

This is the first migration stage. The new application shell is built with React, TypeScript and Vite. The six original pages are retained under `public/legacy` while their individual layouts and interactive scripts are converted into React components in later stages.

## Local development

```bash
npm install
npm run dev
```

## Production build

```bash
npm run build
```

The production output is written to `dist/`.

## Render static-site settings for this folder

- Root directory: `frontend`
- Build command: `npm install && npm run build`
- Publish directory: `dist`

Do not change the live Render settings until the migration is tested. The original root-level HTML site remains intact during this staged migration.