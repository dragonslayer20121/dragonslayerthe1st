# DragonslayerThe1st

Aayush's personal hub for anime worlds, games, projects and social links.

## Stack

- Frontend: React, TypeScript and Vite, with the original static pages retained during the UI migration.
- Backend: Java 21 and Spring Boot.
- Database: PostgreSQL.
- Deployment: Docker on Render. Spring Boot serves the built frontend and API from one origin.

## Local development

Frontend:
```bash
cd frontend
npm install
npm run dev
```

Backend (Java 21 and Maven required):
```bash
mvn spring-boot:run
```

The API reads `DATABASE_URL` (Render PostgreSQL URL) or `JDBC_DATABASE_URL`. Without either, local development expects PostgreSQL at `localhost:5432/dragonslayer` with user/password `postgres`.

## Render deployment

Create or update a Docker web service using this repository and the root `Dockerfile`. Add the PostgreSQL connection string as the secret environment variable `DATABASE_URL`. The app listens on Render's `PORT`.

The global leaderboard remains available at `/api/leaderboard`. Shadow Hunt XP is calculated by the server, not trusted from the browser.

The original root-level GitHub Pages HTML files are retained separately as a rollback copy. Do not delete them until the Java-backed deployment and all pages have been checked.
