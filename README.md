# ORVBA — On Road Vehicle Breakdown Assistance Platform

Full-stack roadside breakdown assistance platform built with **React 18 + Vite**, **Node.js + Express**, **Socket.IO**, and **MongoDB** (11 interrelated collections), featuring split role-based access control (Vehicle Owner, Mechanic, Administrator), refresh-token rotation, atomic broadcast first-accept-wins dispatch, live request chat, breakdown photo uploads, service invoicing/payments, background job scheduling, and OpenAPI documentation.

---

## Deployment & API Endpoints

- **Local Development URL**: `http://localhost:3000`
- **Production Cloud Deployment URL (HTTPS)**: Not configured yet. Deploy the Render blueprint with a managed MongoDB URI and trusted frontend origin to create the live URL.
- **Health Check Endpoint**: `/api/health` (and `/api/v1/health`)
- **Interactive OpenAPI / Swagger Docs**: `/api/v1/docs` (spec at `/api/v1/openapi.json`)
- **Database Export File**: `database/orvba_db_export.json`

---

## Local Demo Credentials (All 3 Roles)

These credentials are for local/demo databases only. Never use them in production.

| Role | Portal Route | Login Identifier | Password | Status / Details |
| :--- | :--- | :--- | :--- | :--- |
| **Administrator** | `/admin` | `admin` | `admin123` | Super Admin (auto-seeded) |
| **User 1** | `/user` | `user1@orvba.com` or `01010001000` | `user123` | Ahmed Driver (`Hyundai Tucson 2022`) |
| **User 2** | `/user` | `user2@orvba.com` or `01010002000` | `user123` | Sara Motorist (`Toyota Corolla 2021`) |
| **User 3** | `/user` | `user3@orvba.com` or `01010003000` | `user123` | Omar Fleet (`Kia Sportage 2023`) |
| **Mechanic 1** | `/mechanic` | `mech1@orvba.com` or `01020002000` | `mech123` | `Allowed` — Turbo Nasr City (`Nasr City, Cairo`) |
| **Mechanic 2** | `/mechanic?fresh=1` | `mech2@orvba.com` or `01030003000` | `mech123` | `Allowed` — Rescue Nasr City (`Nasr City, Cairo`) |
| **Mechanic 3** | `/mechanic` | `mech3@orvba.com` or `01040004000` | `mech123` | `Pending` — Maadi Auto Care (test Admin approval) |
| **Mechanic 4** | `/mechanic?fresh=1` | `mech4@orvba.com` or `01050005000` | `mech123` | `Allowed` — Heliopolis Quick Fix (`Heliopolis, Cairo`) |

All three portals (`/user`, `/mechanic`, `/admin`) and the side-by-side `/workspace` view use isolated role-scoped storage and rotating refresh tokens so you can remain signed into all roles simultaneously.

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

## Local Setup, Database Restore, Seeding & Testing

1. **Ensure MongoDB 9.0** is running on `127.0.0.1:27017`.
2. **Install dependencies**:
   ```bash
   npm install
   ```
3. **Configure environment** (optional; defaults work locally out of the box):
   Copy `.env.example` to `.env` and adjust `MONGO_URI`, `JWT_SECRET`, `JWT_REFRESH_SECRET`, and `CORS_ORIGINS`.
4. **Initialize Database (choose either import or seed)**:
   - Import the included database snapshot (`database/orvba_db_export.json`):
     ```bash
     npm run migrate
     npm run db:import
     ```
   - Or reset and generate fresh demo data directly:
     ```bash
     npm run migrate
     node src/db/seed.js --reset
     ```
5. **Build React production bundle & start server**:
   ```bash
   npm run build
   npm start
   ```
6. **Run automated test suite (20 integration & WebSocket tests)**:
   ```bash
   npm test
   ```

---

## Cloud Deployment (Render / Railway + MongoDB Atlas)

1. Push the repository to GitHub with `main` as the default branch (`.github/workflows/ci-cd.yml` runs `npm ci`, `npm run build`, `npm run migrate`, and `npm test` automatically on every push).
2. Create a managed **MongoDB Atlas** cluster and copy the `mongodb+srv://...` connection string.
3. Deploy via **Render** (`render.yaml`) or **Docker** (`Dockerfile`), setting `MONGO_URI`, `ADMIN_PASSWORD`, and `CORS_ORIGINS`. Render generates the JWT secrets; production startup rejects missing or weak secrets, a localhost database, and non-HTTPS or wildcard CORS origins.
4. Optionally add `RENDER_DEPLOY_HOOK_URL` as a GitHub Actions **repository secret** (Settings → Secrets and variables → Actions) to enable automatic production redeployment on green `main` builds.
