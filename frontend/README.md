# DragonslayerThe1st frontend

The React + TypeScript + Vite frontend is built into the Spring Boot application. The original static pages remain under `public/legacy` while their UI is migrated to native React components; this preserves existing game interactions, settings, music controls and page content during the transition.

## Local frontend development

```bash
npm install
npm run dev
```

## Build

```bash
npm run typecheck
npm run build
npm run preview
```

The production output is written to `dist/`. The root Dockerfile builds this frontend, then packages the output into Spring Boot's static resources so the website and `/api/leaderboard` share one origin.

For a complete local stack, run PostgreSQL, set `DATABASE_URL` (or `JDBC_DATABASE_URL`), and start the Java backend from the repository root with `mvn spring-boot:run`.
