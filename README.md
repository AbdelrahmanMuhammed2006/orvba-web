# ORVBA — On Road Vehicle Breakdown Assistance Platform

Full-stack roadside breakdown assistance platform built with **React 18 + Vite**, **Node.js + Express**, **Socket.IO**, and **MongoDB** (11 Mongoose models), featuring role-based portals, refresh-token rotation, atomic broadcast dispatch, live request chat, photo uploads, invoice/payment-state records, background jobs, and a route-complete OpenAPI inventory.

---

## Runtime & API Endpoints

- **Live production website:** [https://orvba-web.onrender.com](https://orvba-web.onrender.com)
- **Health checks:** [`/api/health`](https://orvba-web.onrender.com/api/health) and [`/api/v1/health`](https://orvba-web.onrender.com/api/v1/health)
- **Swagger UI:** [`/api/v1/docs`](https://orvba-web.onrender.com/api/v1/docs)
- **OpenAPI JSON:** [`/api/v1/openapi.json`](https://orvba-web.onrender.com/api/v1/openapi.json)
- **Database schema reference:** [`database/schema-reference.json`](database/schema-reference.json), collection names and purposes only.

Live checks on 2026-12-06 returned HTTP 200 with `database: connected` from both health endpoints. Role-specific demo logins and authenticated read requests also succeeded; the admin overview reported 3 users, 4 mechanics, 6 requests, and 2 feedback records. These are point-in-time checks, not uptime guarantees, an Atlas index inventory, or verification of every workflow.

The report includes fresh live screenshots of the landing page, owner login, Swagger UI, and health response. The remaining role-workflow captures are illustrative project screenshots and were not regenerated from the production database.

---

## Demo account identifiers and credential safety

The deployment owner provided these production login identifiers. The supplied password values authenticate live production accounts, so they are treated as secrets and are deliberately not repeated or stored in this repository, report, or archive. Obtain passwords through a private channel and rotate them before a public defense. Changing `ADMIN_PASSWORD` or demo password variables alone does not change existing MongoDB password hashes. Do not run demo seeding against production.

| Role / portal | Login identifier(s) | Credential handling |
|---|---|---|
| Administrator (`/admin`) | `admin` | Live login verified; password withheld. Keep bootstrap variables private in Render. |
| Vehicle owner (`/user`) | `user1@orvba.com`, `user2@orvba.com`, `user3@orvba.com` | `user1` login and request read verified; other accounts not individually login-tested. Password withheld. |
| Mechanic (`/mechanic`) | `mech1@orvba.com`, `mech2@orvba.com`, `mech3@orvba.com`, `mech4@orvba.com` | `mech1` login and request read verified; statuses checked below. Password withheld. |

Production status check: `mech1`, `mech2`, and `mech4` were `Allowed`; `mech3` was `Pending`. On 2026-12-06, `POST /api/v1/admin/auth/login`, `POST /api/v1/user/auth/login`, and `POST /api/v1/mechanic/auth/login` returned HTTP 200. Authenticated `GET /api/v1/admin/overview`, `/api/v1/user/requests`, and `/api/v1/mechanic/requests` also returned HTTP 200. The tested owner and mechanic each had 2 requests. Test refresh tokens were logged out after the checks. Password hashes are not recoverable; production seeding is disabled. Never place passwords, JWT secrets, MongoDB URIs, access tokens, or reset codes in README, screenshots, source control, or this report.

---

## System Architecture

The checked-in editable component diagram documents the implemented React, Express, service, and MongoDB boundaries.

![ORVBA application architecture](docs/diagrams/exports/ORVBA_Architecture.png)

```mermaid
flowchart LR
  Actors[Owner / Mechanic / Admin] --> UI[React 18 + Vite]
  UI -->|REST /api/v1| API[Express API + RBAC]
  UI <-->|Socket.IO / SSE| API
  API --> Logic[Controllers and services]
  Logic --> Models[Mongoose models and indexes]
  Models --> DB[(MongoDB Atlas or local MongoDB)]
```

The production health route verified a connected MongoDB backend. The repository defines 11 Mongoose models and 23 declared schema indexes; MongoDB's default `_id` indexes imply 34 indexes when all 11 collections exist. The public health response does not expose a live collection/index inventory, so the deployed counts require checking through authorized Atlas access.

---

## Languages, Frameworks & Applications

- **Languages:** JavaScript (Node.js and React JSX), HTML, CSS, and JSON. MongoDB data is accessed through Mongoose.
- **Frameworks and libraries:** React 18, Vite 6, Express 4, Mongoose 8, and Socket.IO 4.
- **Applications needed to run locally:** Node.js 22 with npm, MongoDB 7 or a MongoDB Atlas cluster, and a modern web browser. Visual Studio Code is an optional editor; the parent folder contains `ORVBA.code-workspace`, configured to open only this code repository and hide generated or private folders. Use diagrams.net / Draw.io only if editing the diagrams.

Production uses HTTPS at the URL above. Localhost remains a development-only address.

## MongoDB Data Model

The corrected relationship diagrams show only Mongoose `ref` fields as solid associations. Supporting role-scoped IDs without a declared `ref` are called out separately rather than being presented as enforced relationships.

- Core request model: [`ORVBA_ERD.drawio`](docs/diagrams/ORVBA_ERD.drawio)
- Payment references: second page of the ERD source; preview at [`ORVBA_Billing_References.png`](docs/diagrams/exports/ORVBA_Billing_References.png)
- Supporting records: third page of the ERD source; preview at [`ORVBA_Supporting_Records.png`](docs/diagrams/exports/ORVBA_Supporting_Records.png)

---

## Editable Draw.io Diagrams

Open these `.drawio` files with diagrams.net / Draw.io:

- `docs/diagrams/ORVBA_Architecture.drawio`
- `docs/diagrams/ORVBA_ERD.drawio` (three pages: core references, payment references, supporting collections)
- `docs/diagrams/ORVBA_Workflow.drawio`
- `docs/diagrams/ORVBA_Use_Cases.drawio`
- `docs/diagrams/ORVBA_Acceptance_Sequence.drawio`
- `docs/diagrams/ORVBA_Engineering_Lifecycle.drawio`
- PNG exports: `docs/diagrams/exports/`
- [Capstone project report PDF](docs/ORVBA_Project_Report.pdf)
- [Editable full report](docs/ORVBA_Project_Report.md)
- [Printable folder cover sheet](docs/Folder_Cover_Sheet.pdf)
- [Implementation-derived SRS draft](docs/SRS.md)
- [Low-fidelity UI wireframes](docs/WIREFRAMES.md)
- [Technical report index](docs/TECHNICAL_REPORT.md)

The diagrams use consistent architecture, entity-relationship, and workflow notation and contain only ORVBA entities and workflows.

---

## Run Locally, Restore the Database, Seed & Test

1. **Ensure MongoDB** is running on `127.0.0.1:27017` for local development.
2. **Install dependencies**:
   ```bash
   npm ci
   ```
3. **Configure environment**:
   Copy `.env.example` to `.env`, set `MONGO_URI` privately for your local MongoDB instance, set `ADMIN_USERNAME`, `ADMIN_PASSWORD`, `DEMO_USER_PASSWORD`, and `DEMO_MECHANIC_PASSWORD`, and replace `JWT_SECRET` with a unique random value of at least 32 characters (for example, `node -e "console.log(require('node:crypto').randomBytes(48).toString('hex'))"`). Set `CORS_ORIGINS` to exact local origins. Use unique values of at least 12 characters for passwords; never commit `.env`.
4. **Initialize a fresh local database**:
   ```bash
   npm run migrate
   npm run seed
   ```
   Demo seeding requires owner-set `DEMO_USER_PASSWORD` and `DEMO_MECHANIC_PASSWORD` values of at least 12 characters. It is disabled in production. To reset and recreate the disposable demo dataset:
   ```bash
   node src/db/seed.js --reset
   ```
   To restore the bundled, synthetic records instead, set `MONGO_URI=mongodb://127.0.0.1:27017/orvba_web_local` in your local `.env`, then run `npm run db:import:sample`. This import is restricted to that loopback database, refuses production mode, and refuses to write if any of its collections already contain records. Use either sample import or `npm run migrate` plus `npm run seed`; do not combine them in the same database. The sample dataset has non-login account hashes and illustrative attachment metadata; it contains no production records or credentials.
   Optional exports are written to `database/private/orvba_db_export.json`, which is ignored by Git and excluded from the submission archive. Exports contain password hashes and must remain private. To reset data, use MongoDB Compass or `mongosh` on your disposable local database only; never drop a shared or production database.
5. **Build React production bundle & start server**:
   ```bash
   npm run build
   npm start
   ```
6. **Run automated test suite**:
   ```bash
   npm test
   ```
   The integration suite runs against the dedicated local `orvba_test_db`. It is explicitly skipped when MongoDB is unreachable; start MongoDB and rerun the command to execute the database-backed scenarios. Unit/configuration, OpenAPI, security, and synthetic database-fixture tests run without MongoDB.

---

For frontend hot reload during development, run `npm start` in one terminal and `npm run dev:client` in another; open `http://localhost:5173`. To run the built production frontend locally, use `npm run build` followed by `npm start`, then open `http://localhost:3000`.

To rebuild the report and cover sheet and create the Team 39 submission ZIP (written to the parent `submission` folder), run these commands from the `web project` directory:

```powershell
python -m pip install -r .\orvba\docs\requirements-report.txt
python .\orvba\docs\build_report.py
python .\orvba\docs\package_submission.py
```

The package builder validates local documentation links and the report structure, and excludes `.env`, `.git`, `node_modules`, `dist`, private database exports, and uploaded files. Production passwords and infrastructure secrets are intentionally not embedded in the repository or submission archive.

## Cloud Deployment (Render + MongoDB Atlas)

1. Push the repository to GitHub with `main` as the default branch (`.github/workflows/ci-cd.yml` runs `npm ci`, `npm run build`, `npm run migrate`, and `npm test` automatically on every push).
2. Create a managed **MongoDB Atlas** cluster and configure its connection value privately in the `MONGO_URI` environment variable; do not paste it into the repository or report.
3. The current [`render.yaml`](render.yaml) describes the `orvba-web` Docker web service and its Dockerfile, production health path, `PORT`, exact HTTPS `CORS_ORIGINS`, and private `MONGO_URI`, `JWT_SECRET`, `ADMIN_USERNAME`, and `ADMIN_PASSWORD` settings. Keep secrets in Render's environment settings. The old `JWT_REFRESH_SECRET` setting is not used: refresh tokens are random opaque values stored as SHA-256 hashes. Startup validates credentials in every environment and rejects weak JWT secrets, local/private production database hosts, and wildcard, non-exact, or non-HTTPS production origins.
4. Optionally add `RENDER_DEPLOY_HOOK_URL` as a GitHub Actions **repository secret** (Settings → Secrets and variables → Actions) to enable automatic production redeployment on green `main` builds. The CI job skips the deploy call when this optional secret is absent.

The OpenAPI file inventories the versioned Express route registrations and health/documentation paths. Field-level request/response schemas remain incomplete for several operations; do not treat it as a fully specified client contract yet.
