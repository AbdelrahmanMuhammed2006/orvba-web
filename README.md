# ORVBA — On Road Vehicle Breakdown Assistance Platform

Full-stack roadside breakdown assistance platform built with **React 18 + Vite**, **Node.js + Express**, **Socket.IO**, and **MongoDB** (11 interrelated collections), featuring split role-based access control (Vehicle Owner, Mechanic, Administrator), refresh-token rotation, atomic broadcast first-accept-wins dispatch, live request chat, breakdown photo uploads, service invoicing/payments, background job scheduling, and OpenAPI documentation.

---

## Deployment & API Endpoints

- **Local Development URL**: `http://localhost:3000`
- **Production Cloud Deployment URL (HTTPS)**: Not configured yet. Deploy the Render blueprint with a managed MongoDB URI and trusted frontend origin to create the live URL.
- **Health Check Endpoint**: `/api/health` (and `/api/v1/health`)
- **Interactive OpenAPI / Swagger Docs**: `/api/v1/docs` (spec at `/api/v1/openapi.json`)
- **Database schema reference**: `database/schema-reference.json` (collection names and descriptions only; no account records)

---

## Local-only demo accounts

The optional seed command creates disposable local demo accounts. Set unique passwords in your untracked `.env`; this repository contains no working account passwords. Never reuse these accounts or credentials in production.

| Role | Local login identifier(s) | Password variable in `.env` |
|---|---|---|
| Administrator | Value of `ADMIN_USERNAME` | `ADMIN_PASSWORD` |
| Vehicle owner | `user1@orvba.com`, `user2@orvba.com`, `user3@orvba.com` | `DEMO_USER_PASSWORD` |
| Mechanic | `mech1@orvba.com` through `mech4@orvba.com` | `DEMO_MECHANIC_PASSWORD` |

Use unique passwords of at least 12 characters. Demo seeding is disabled in production. Existing accounts keep their existing password; reset only a disposable local database if you need to recreate demo credentials.

---

## System Architecture

```mermaid
flowchart LR
  U[React SPA Client<br/>/user /mechanic /admin /workspace] -->|HTTPS REST /api/v1/*| API[Express API + OWASP Security<br/>Helmet, CORS, Rate Limit, Sanitizer]
  U <-->|WebSockets| WS[Socket.IO Real-Time Hub]
  API --> RBAC[JWT + Refresh Token Rotation]
  API --> BG[Background Job Queue]
  API --> UP[Multer File Uploads /uploads]
  API --> DB[(MongoDB<br/>11 Interrelated Collections)]
  WS --> DB
  BG --> DB
```

---

## Languages, Frameworks & Applications

- **Languages:** JavaScript (Node.js and React JSX), HTML, CSS, and JSON. MongoDB data is accessed through Mongoose.
- **Frameworks and libraries:** React 18, Vite 6, Express 4, Mongoose 8, and Socket.IO 4.
- **Applications needed to run locally:** Node.js 22 with npm, MongoDB 7 or a MongoDB Atlas cluster, and a modern web browser. Visual Studio Code is an optional editor; the parent folder contains `ORVBA.code-workspace`, configured to open only this code repository and hide generated or private folders. Use diagrams.net / Draw.io only if editing the diagrams.

The public HTTPS deployment is **not configured**. Localhost is for development only; the app becomes public only after a managed MongoDB database and a hosting service are configured with valid secrets and an HTTPS origin.

## Entity-Relationship Overview (11 Collections)

```mermaid
erDiagram
  USER ||--o{ REQUEST : creates
  MECHANIC ||--o{ REQUEST : handles
  SERVICE_CATEGORY ||--o{ REQUEST : categorizes
  MECHANIC }o--o{ SERVICE_CATEGORY : offers
  REQUEST ||--o{ MESSAGE : contains
  REQUEST ||--o{ ATTACHMENT : includes
  REQUEST ||--o| PAYMENT : bills
  USER ||--o{ FEEDBACK : submits
  MECHANIC ||--o{ FEEDBACK : submits
  ADMIN ||--o{ JOB_LOG : monitors
  USER ||--o{ REFRESH_TOKEN : rotates
```

---

## Editable Draw.io Diagrams

Open these `.drawio` files with diagrams.net / Draw.io:

- `docs/diagrams/ORVBA_Architecture.drawio`
- `docs/diagrams/ORVBA_ERD.drawio`
- `docs/diagrams/ORVBA_Workflow.drawio`
- [Capstone project report PDF](docs/ORVBA_Project_Report.pdf)

---

## Run Locally, Restore the Database, Seed & Test

1. **Ensure MongoDB** is running on `127.0.0.1:27017` for local development.
2. **Install dependencies**:
   ```bash
   npm install
   ```
3. **Configure environment**:
   Copy `.env.example` to `.env`, set `ADMIN_USERNAME`, `ADMIN_PASSWORD`, `DEMO_USER_PASSWORD`, and `DEMO_MECHANIC_PASSWORD`, and replace `JWT_SECRET` with a unique random value of at least 32 characters (for example, `node -e "console.log(require('node:crypto').randomBytes(48).toString('hex'))"`). Set `CORS_ORIGINS` to exact local origins. Use unique values of at least 12 characters for passwords; never commit `.env`.
4. **Initialize a fresh local database**:
   ```bash
   npm run migrate
   npm run seed
   ```
   Demo seeding requires owner-set `DEMO_USER_PASSWORD` and `DEMO_MECHANIC_PASSWORD` values of at least 12 characters. It is disabled in production. To reset and recreate the disposable demo dataset:
   ```bash
   node src/db/seed.js --reset
   ```
   Optional local exports are written to `database/private/orvba_db_export.json`, which is ignored by Git and excluded from the workspace. The private export is not included in the repository or submission archive.
5. **Build React production bundle & start server**:
   ```bash
   npm run build
   npm start
   ```
6. **Run automated test suite (26 integration, WebSocket, and configuration tests)**:
   ```bash
   npm test
   ```

---

For frontend hot reload during development, run `npm start` in one terminal and `npm run dev:client` in another; open `http://localhost:5173`. To run the built production frontend locally, use `npm run build` followed by `npm start`, then open `http://localhost:3000`.

## Cloud Deployment (Render / Railway + MongoDB Atlas)

1. Push the repository to GitHub with `main` as the default branch (`.github/workflows/ci-cd.yml` runs `npm ci`, `npm run build`, `npm run migrate`, and `npm test` automatically on every push).
2. Create a managed **MongoDB Atlas** cluster and copy the `mongodb+srv://...` connection string.
3. Deploy via **Render** (`render.yaml`) or **Docker** (`Dockerfile`), setting a remote `MONGO_URI`, `ADMIN_USERNAME`, a unique `ADMIN_PASSWORD` of at least 12 characters, and `CORS_ORIGINS` to the exact deployed HTTPS origin. Render generates the single `JWT_SECRET` used to sign access tokens. The old `JWT_REFRESH_SECRET` setting is not used: refresh tokens are random opaque values stored as SHA-256 hashes. Startup validates credentials in every environment and rejects weak JWT secrets, local/private production database hosts, and wildcard, non-exact, or non-HTTPS production origins.
4. Optionally add `RENDER_DEPLOY_HOOK_URL` as a GitHub Actions **repository secret** (Settings → Secrets and variables → Actions) to enable automatic production redeployment on green `main` builds.
