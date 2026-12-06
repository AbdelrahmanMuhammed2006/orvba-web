# 🚗 ORVBA — On Road Vehicle Breakdown Assistance Platform

![Status](https://img.shields.io/badge/Build-Passing-brightgreen)
![Version](https://img.shields.io/badge/Version-3.0.0-blue)
![Stack](https://img.shields.io/badge/Stack-MongoDB%20%7C%20Express%20%7C%20React%20%7C%20Node.js%20%7C%20Socket.IO-0f172a)
![License](https://img.shields.io/badge/Academic-ECU%20Capstone%202026%2F2027-indigo)

An enterprise-grade, real-time full-stack web application that connects stranded motorists with vetted roadside mechanics through GPS-assisted dispatch, atomic request locking, live bi-directional chat, invoice tracking, and role-isolated administrative oversight.

---

## 🏛️ Academic & Institutional Metadata

| Attribute | Details |
| :--- | :--- |
| **University & Faculty** | Faculty of Computers & Information Systems — **Egyptian Chinese University (ECU)** |
| **Course** | Level 3 Web Programming Capstone Project (`2026 / 2027`) |
| **Team Identifier** | **Team 39** |
| **Academic Supervision** | **Dr. Sherif** & **Dr. Asmaa** |
| **Project Defense Date** | 7 December 2026 |
| **Live Production Deployment** | https://orvba-web.onrender.com |
| **Interactive API Docs (Swagger UI)** | https://orvba-web.onrender.com/api/v1/docs |
| **Source Code Repository** | https://github.com/AbdelrahmanMuhammed2006/orvba-web |
| **Full Engineering Report** | [`docs/ORVBA_Project_Report.pdf`](docs/ORVBA_Project_Report.pdf) |

---

## 👥 Team 39 Roster & Engineering Contributions

| Full Name | Student ID | Primary Role & Key Deliverables |
| :--- | :--- | :--- |
| **Abdelrahman Mohamed** | `692400609` | **Team Lead, System Architect & Back-End / Real-Time API Engineer** — Designed the 3-tier full-stack architecture, versioned REST APIs (`/api/v1`), JWT + refresh token rotation, RBAC authorization middleware, Socket.IO real-time dispatch & live chat engine, atomic first-accept-wins request claiming, and Render / MongoDB Atlas production deployment. |
| **Yasmeen Ismail** | `692400072` | **Database Designer, Back-End Services & API Documentation Engineer** — Modeled the Chen Entity-Relationship Diagram (ERD) and all 11 MongoDB/Mongoose collections, schema validation rules, 23 compound/unique/TTL indexes, idempotent migration & seeding scripts, OpenAPI 3.0 / Swagger documentation, and automated verification suites. |
| **Youssef Mahmoud Kamal** | `692400642` | **Front-End Lead & User / Mechanic Portals Developer** — Engineered the React 18 Single-Page Application (SPA), protected client-side routing, isolated multi-role session state (`RoleSessionContext`), Vehicle Owner Portal, Mechanic Dispatch Portal, Split Multi-Role Workspace, and responsive UI design. |
| **Mohamed Ahmed Ali** | `692400656` | **Admin Dashboard, System Analysis & Technical Documentation Engineer** — Built the Administrator Control Center (Chart.js visual analytics, live KPI telemetry, mechanic vetting & approval workflow, service category CRUD), Master System Flowchart, UI/UX verification, and capstone technical report compilation. |

---

## 🔑 Demo Accounts & Test Credentials

Use the following pre-seeded accounts on the live deployment (`https://orvba-web.onrender.com`) or local instance to test all three portals and the split multi-role workspace:

| Role / Portal | Portal Route | Login Identifier | Password | Account State & Testing Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **Administrator** | `/admin` | `admin` | `Admin@12345678` | Full system telemetry, Chart.js analytics, service categories & mechanic vetting |
| **Vehicle Owner** | `/user` | `user1@orvba.com` | `User@123456789` | Submit SOS breakdown requests, live chat, payment confirmation & rating (`user2`, `user3` also active) |
| **Mechanic (Approved)** | `/mechanic` | `mech1@orvba.com` | `Mech@123456789` | Go online, claim live SOS dispatches, update job progress & issue invoices (`mech2`, `mech4` also active) |
| **Mechanic (Pending)** | `/mechanic` | `mech3@orvba.com` | `Mech@123456789` | Demonstrates `Pending -> Allowed` verification workflow in the Admin Portal |

> **Tip:** Open `/workspace` on desktop to run the **Vehicle Owner Portal** and **Mechanic Portal** side-by-side in isolated session contexts for live real-time dispatch demonstrations.

---

## ✨ Core Features & Architectural Highlights

### 1. Three Role-Isolated Portals + Split Workspace
* **Vehicle Owner Portal (`/user`):** Guided SOS breakdown request creation (vehicle make/model/plate, service category, GPS/manual location, media attachments), live status timeline, real-time chat with the assigned mechanic, itemized invoice review, payment confirmation, and 5-star feedback submission.
* **Mechanic Dispatch Portal (`/mechanic`):** Online/offline availability toggle, live incoming SOS broadcast queue filtered by specialization, atomic one-click job acceptance, step-by-step status updates (`Accepted -> EnRoute -> InProgress -> Completed`), real-time motorist chat, and digital invoice generation.
* **Administrator Control Center (`/admin`):** Live KPI metrics, Chart.js operational distribution & revenue charts, mechanic credential approval (`Pending` / `Allowed` / `Rejected` / `Suspended`), service category catalog management, dispute oversight, and background job audit logs.
* **Split Multi-Role Workspace (`/workspace`):** Dual-pane live workspace maintaining independent in-memory JWT sessions per role (`RoleSessionContext`) without `localStorage` token collisions.

### 2. Atomic Concurrency Control (`First-Accept-Wins`)
To eliminate race conditions when multiple mechanics attempt to claim the same broadcast SOS request simultaneously, ORVBA enforces an atomic MongoDB compare-and-swap transition (`findOneAndUpdate` conditioned on `status: "Pending"` and `mechanicId: null`). Exactly one mechanic claims the dispatch while competing requests receive an immediate conflict response and Socket.IO queue removal.

### 3. Security & Reliability Engineering
* **Authentication & Authorization:** `bcrypt` password hashing, short-lived JWT access tokens, rotating HTTP-only/stored `RefreshToken` families with reuse detection, and strict Role-Based Access Control (`user`, `mechanic`, `admin`).
* **Hardening:** Helmet security headers, strict CORS origin allowlists, rate-limiting on authentication and OTP reset endpoints, Mongoose schema validation, and SHA-256 hashed OTP password resets.

---

## 🗄️ Database Schema (11 MongoDB Collections)

| # | Collection | Purpose & Key Relationships |
| :-: | :--- | :--- |
| 1 | `Admin` | Platform administrators managing approvals, catalog governance, and system audits. |
| 2 | `User` | Registered motorists submitting roadside assistance requests and ratings. |
| 3 | `Mechanic` | Verified roadside technicians (`status`, `specialization`, `isAvailable`, `ratingAverage`). |
| 4 | `ServiceCategory` | Admin-managed breakdown types (Battery Jump-Start, Flat Tire, Towing, Engine Diagnostics, Lockout, Fuel Delivery). |
| 5 | `Request` | Core SOS dispatch entity linking `User`, `Mechanic`, and `ServiceCategory` with lifecycle state machine & GPS coordinates. |
| 6 | `Message` | Persistent real-time chat history scoped per `Request` room (`senderRole`, `body`, `readAt`). |
| 7 | `Attachment` | Diagnostic photos and evidence linked to a breakdown `Request`. |
| 8 | `Payment` | Itemized service charges, platform fee, payment method (`Cash`, `Card`, `Wallet`), and settlement status (`1 : 0..1` with `Request`). |
| 9 | `Feedback` | Post-completion 1–5 star ratings and written reviews (`1 : 0..1` with `Request`). |
| 10 | `RefreshToken` | Hashed rotating refresh tokens with TTL auto-expiration and revocation tracking. |
| 11 | `JobLog` | Operational audit trail for background workers, seed/migration runs, and system maintenance events. |

---

## 🛠️ Technology Stack

* **Front-End:** React 18, Vite 6, React Router v6, Chart.js, Socket.IO Client, Responsive CSS3
* **Back-End:** Node.js, Express.js, Socket.IO Server, Swagger UI (`openapi.json`)
* **Database:** MongoDB Atlas & Mongoose ODM (11 Collections, 23 Indexes)
* **DevOps & Deployment:** Docker, Render Cloud Web Service, GitHub Actions CI, Node Native Test Runner

---

## 🚀 Local Setup & Execution

1. **Clone the repository and install dependencies:**
   ```bash
   git clone [https://github.com/AbdelrahmanMuhammed2006/orvba-web.git](https://github.com/AbdelrahmanMuhammed2006/orvba-web.git)
   cd orvba-web
   npm install
   ```

2. **Configure environment variables:**
   Copy `.env.example` to `.env` and populate your local or Atlas `MONGO_URI`, `JWT_SECRET`, and demo credentials.

3. **Synchronize database indexes and seed initial data:**
   ```bash
   npm run migrate
   npm run seed
   ```

4. **Build the front-end bundle and run tests:**
   ```bash
   npm run build
   npm test
   ```

5. **Start the production server:**
   ```bash
   npm start
   ```
   Access the application at **`http://localhost:3000`** and API docs at **`http://localhost:3000/api/v1/docs`**.

---

## 📁 Repository Structure

```text
orvba/
├── client/                 # React 18 SPA (Portals, Contexts, Styles, Components)
├── src/                    # Express REST API (/api/v1), Socket.IO Hub, Models, Middleware
├── database/               # Idempotent index migrations & deterministic seeding scripts
├── docs/                   # Final PDF Report (ORVBA_Project_Report.pdf), SRS, ERD & Diagrams
├── tests/                  # Automated configuration, OpenAPI & schema validation tests
├── server.js               # Unified HTTP + Socket.IO entry point
├── Dockerfile              # Multi-stage container build configuration
├── render.yaml             # Render Infrastructure-as-Code blueprint
└── README.md               # Project documentation & submission guide
```