# On Road Vehicle Breakdown Assistance (ORVBA)

## Full-Stack Web Application Project Report

**Team:** 39  
**Defense:** Monday, 7 December 2026, 8:30-10:30 AM  
**Room:** B302  
**Assigned examiner:** Dr. Sherif  
**Report revision:** 5 December 2026  
**Project repository:** `AbdelrahmanMuhammed2006/orvba-web` (private GitHub repository)

### Team

| Student | ID | Individual contribution |
|---|---:|---|
| Abdelrahman Mohamed | 692400609 | Not provided |
| Yasmeen Ismail | 692400072 | Not provided |
| Youssef Mahmoud Kamal | 692400642 | Not provided |
| Mohamed Ahmed Ali | 692400656 | Not provided |

Individual work statements were not supplied and are deliberately left unassigned.

---

## Executive summary

ORVBA is a role-based web application for coordinating roadside assistance between vehicle owners, mechanics, and administrators. Its current implementation combines a React single-page application with an Express REST API, MongoDB persistence through Mongoose, and authenticated Socket.IO events. The user journey covers mechanic discovery, direct or broadcast requests, mechanic acceptance, status updates, request chat, invoice records, payment-state recording, and feedback. Administration covers mechanic approval, category management, operational lists, and summary analytics.

The repository contains 11 Mongoose models, 60 versioned Express route registrations, an OpenAPI inventory covering those routes and health/documentation paths, 20 database-backed integration scenarios, 7 runtime-configuration tests, 2 OpenAPI contract tests, and 2 security tests. A React production build succeeds. The production `/api/health`, `/api/v1/health`, and `/api/v1/openapi.json` endpoints returned HTTP 200 on 2026-12-05; a current read-only recheck again returned HTTP 200, with both health responses reporting MongoDB connected. The live OpenAPI document still advertises `/api/v1` as its server base; the corrected production/local server list is in the checked-in source and is not deployed. The local MongoDB-dependent suite could not run because no server was available at `127.0.0.1:27017`; all 11 non-database tests pass locally. Targeted Nodemailer/React Router upgrades and a patched `ws` override leave `npm audit` reporting zero vulnerabilities. GitHub Actions status for the current uncommitted worktree was not verifiable from the available GitHub CLI access.

This report distinguishes source evidence from externally verified behavior. The public HTTPS site and database connectivity were verified; the health API does not expose a live collection/index count or prove every role workflow. No real payment processor, durable media store, or production SMTP configuration was verified. The screenshots illustrate application interfaces and are not substitutes for interactive workflow testing.

## Report map

1. Project scope and users
2. Requirements traceability, course alignment, and rubric status
3. Architecture, component responsibilities, and source-file map
4. MongoDB data model and relationships
5. Authentication, API, and event mechanisms
6. User workflows and operational rules
7. Development tools and their use
8. Interface, responsiveness, and accessibility
9. Security, privacy, and known risks
10. Verification, tests, and CI
11. Development setup and demo accounts
12. Cloud deployment and MongoDB Atlas
13. Limitations, pending work, and defense checklist

## 1. Project scope and users

### Problem and objective

Vehicle breakdowns can leave drivers uncertain how to find suitable assistance and how to coordinate arrival, repair progress, and cost. ORVBA provides one workflow in which a driver describes an issue and location, finds or broadcasts to available mechanics, and tracks the selected provider through completion.

### Roles

| Role | Main responsibilities evidenced in the application |
|---|---|
| Vehicle owner (`user`) | Register/login, maintain profile and vehicle details, find mechanics, create broadcast or direct requests, follow request history, chat with the assigned mechanic, view/pay invoice records, rate completed work, and send feedback. |
| Mechanic (`mechanic`) | Register for review, maintain profile and service categories, set availability, receive/accept/dismiss broadcasts, update assigned request status, chat, submit an invoice, and provide feedback. |
| Administrator (`admin`) | Review/approve/block mechanics, inspect users, requests, feedback and payments, manage service categories, view KPI/chart summaries, run supported background jobs, and change the administrator password. |

### In scope

- Role-specific React portal experiences and a combined multi-role workspace.
- Versioned JSON REST API under `/api/v1`.
- MongoDB persistence, Mongoose schema constraints, indexes, and database migration/seeding scripts.
- Authenticated real-time notifications/chat, broadcast dispatch, status lifecycle, invoice/payment-state records, feedback, and administrative oversight.

### Not evidenced or explicitly out of scope for this implementation

- GraphQL (the application exposes REST, not GraphQL).
- A real card/wallet payment processor or settlement.
- External geocoding, turn-by-turn routing, maps, or live GPS tracking.
- Durable cloud object storage for uploads.
- A verified public production site or managed production database.

## 2. Requirements traceability and rubric status

The separate semester specification/rubric PDF was not present in the supplied web-project folder during this audit. The matrix below maps the requirement summary provided with the task to inspected repository evidence. It is not a substitute for checking exact rubric wording, point values, or required submission format against the official PDF.

| Requirement area | Evidence in this project | Status |
|---|---|---|
| Component-based modern web client | React 18 pages/components under `client/src`; Vite build. | Implemented |
| Responsive UI | CSS breakpoints at 1100, 768, and 420 px; Bootstrap layout utilities and responsive charts. | Implemented* |
| Accessibility | Semantic landmarks, labels, dialog attributes, visible focus styles, and a skip-link style exist. | Partial |
| Protected role portals | Client portal guards; API role middleware on user, mechanic, and administrator routes. | Implemented* |
| Dashboard and analytics | Administrator overview and Chart.js request-status/urgency charts. | Implemented |
| Server-side filtering and pagination | Controller queries use bounded `page`/`limit`, `skip`, filters, and pagination metadata; tests cover representative admin and mechanic searches. | Implemented* |
| Versioned API and API documentation | `/api/v1`, 60 route registrations; OpenAPI lists every versioned route plus health/docs endpoints. Several field-level request/response schemas remain generic. | Partially met |
| Central error handling | `notFoundHandler`, `globalErrorHandler`, application errors, and explicit controller catches. | Implemented* |
| Three or more backend-enforced roles | `requireUser`, `requireMechanic`, and `requireAdmin`; route tests exercise role isolation. | Implemented* |
| Three or more multi-step workflows | Broadcast/direct dispatch; mechanic approval; chat/status/invoice/payment-state/feedback; password reset. | Implemented* |
| MongoDB data model with interrelated entities | 11 Mongoose models, ObjectId links, uniqueness/enums/ranges, indexes, migration and seed scripts. | Implemented* |
| Security controls | bcrypt password hashing; JWT and rotating hashed refresh tokens; Helmet; CORS allowlist; rate limiting; input sanitization; image upload restrictions; production DB host and secret checks. | Implemented* |
| 15+ automated tests | 20 MongoDB integration scenarios, 7 config tests, 2 OpenAPI contract tests, and 2 security tests. Eleven non-database tests pass locally; 20 integration scenarios are blocked by missing local MongoDB. | Cases implemented; full pass not verified |
| Git hygiene and source handoff | Private repository, `.gitignore` excludes `.env`, dependency/build and private DB folders, README, lockfile, CI. Current CORS changes are uncommitted locally. | Mostly met |
| HTTPS deployment and managed cloud DB | Live URL responds over HTTPS; both health routes returned HTTP 200 and `database: connected` on 2026-12-05. Full role workflows and live collection/index counts were not checked. | Service/database connectivity verified; broader acceptance pending |
| CI/CD | GitHub Actions builds React, runs migrations and tests against MongoDB; optional Render deploy hook uses a secret. | Implemented* |
| SRS, ERD, API spec, wireframes, and technical report | Draft `docs/SRS.md`, low-fidelity `docs/WIREFRAMES.md`, editable diagrams, and route-complete but schema-partial OpenAPI contract. No approved stakeholder SRS or official rubric PDF was found. | Partial |

`*` Source evidence exists, but an external usability/accessibility/security/payment test or current full CI result is not implied. Deployment status remains partial because no public service was verified.

### Course concepts applied to this project

The supplied Software Engineering lectures and tutorials were used as modeling guidance, not copied as generic diagrams. Each figure uses the ORVBA domain and is limited to behavior supported by the current source. These are project-specific mappings, not slide reproductions, formal reviews, or evidence of stakeholder sign-off. The separate C/Linux systems-programming lectures on files, processes/IPC, sockets, and threads are out of scope for this Node.js web application.

| Course material | Modeling rule applied | ORVBA example and evidence boundary |
|---|---|---|
| Lecture 0; Tutorial 1 | Explain the user problem, stakeholders, quality goals, and project scope before implementation. | The report describes owners, mechanics, and administrators; security, responsiveness, maintainability, and deployment gaps are stated separately from features. |
| Lectures 1-2 (software processes) | Show specification, design/implementation, verification/validation, and evolution as related activities; prefer incremental feedback over treating development as a single coding step. | `ORVBA_Engineering_Lifecycle.drawio` maps those phases to current artifacts and pending work. Repository history does not prove a particular team process or sprint cadence. |
| Lecture 3; Tutorial 2 (requirements engineering) | Separate functional requirements from quality constraints; write requirements so they can be checked; identify omissions and unresolved stakeholder decisions. | The traceability matrix pairs functional areas with code/tests and marks deployment, accessibility, payments, and external services partial or unverified. It is not a signed-off SRS. |
| Lecture 4; Tutorial 3 (domain/activity diagrams) | Use a clear start, action nodes, decision diamonds, guarded branches, directional flows, and a final state; distinguish process steps from business rules. | The workflow figure models direct versus broadcast requests and the atomic-accept outcome. Guards such as `[direct]`, `[broadcast]`, `[claimed]`, and `[already claimed]` label branch edges, not action boxes. |
| Lectures 5-6; Tutorials 4-5 (class/data models) | Name classes/entities, show their important attributes, distinguish associations from inheritance/composition, and state multiplicities at relationship ends. | The MongoDB model uses explicit ObjectId references and cardinalities. Dashed or omitted associations are not presented as foreign keys when a model only stores a role-scoped ID without `ref`. |
| Lecture 7; UML-to-Code Implementation tutorial | Use cases describe user goals; sequence messages run top-to-bottom in time; call/return direction and actor/system boundaries must be unambiguous. | `ORVBA_Use_Cases` maps role goals to implemented endpoints. `ORVBA_Acceptance_Sequence` shows a competing mechanic acceptance and the database conditional update. |
| Lecture 8; Software Architecture Patterns slides | Describe components, responsibilities, allowed connections, and data flow; name the pattern only where the actual structure supports it. | The architecture figure shows a client-server system with separated React, Express/controller, service, and persistence responsibilities. It does not claim a pure MVC implementation. |
| Lecture 9 (design patterns) | Reuse a pattern only where the code has the corresponding structure and intent. | The report describes observed separation and atomic update behavior; it does not label incidental code as a named design pattern without evidence. |
| Lectures 10-11 (testing) | Verification asks whether the implementation meets its specification; validation asks whether it solves stakeholder needs. Derive tests from expected behavior, including boundary and competing-state cases. | Integration tests cover role isolation, pagination, upload limits, token rotation, and first-accept-wins; they do not prove usability or production readiness. |

![Engineering lifecycle and course alignment](diagrams/exports/ORVBA_Engineering_Lifecycle.png)

**Figure 1.** Specification-to-evolution flow mapped to project evidence, with the separate C/Linux systems-programming scope marked explicitly.

## 3. Architecture and component responsibilities

![ORVBA application architecture](diagrams/exports/ORVBA_Architecture.png)

**Figure 2.** Current application architecture; service boundaries and external services are shown only where present in source/configuration.

### Presentation layer

- `App.jsx` defines routes for `/`, `/user`, `/mechanic`, `/admin`, and `/workspace`.
- `RoleSessionContext.jsx` keeps role-specific session state, makes bearer-authenticated API calls, attempts refresh after 401 responses, and creates authenticated Socket.IO clients.
- `UserPortalPage.jsx`, `MechanicPortalPage.jsx`, and `AdminPortalPage.jsx` implement role workflows.
- Shared components include `AuthPanel`, `ProtectedPortalGuard`, `PaginationBar`, `ChatModal`, `StatusBadge`, `PasswordField`, `Navbar`, and `AdminCharts`.

### Application/API layer

- `server.js` configures Express, Helmet, JSON parsing, CORS, sanitization, rate limits, static assets, API routes, health checks, Swagger, and global error handling.
- Route modules divide public, user, mechanic, administrator, and event-stream operations.
- Controllers perform the business operations and MongoDB queries.
- Shared services support geographic matching, email/OTP delivery, real-time events, and background jobs.

### Persistence and runtime

- Mongoose models represent accounts, mechanics, categories, requests, messages, attachments, payment records, feedback, refresh-token metadata, and job logs.
- `migrate.js` creates collections, synchronizes indexes, and backfills request expiry.
- `seed.js` creates local demo users/mechanics and sample workflow data; it refuses to run in production.
- `runtime.js` validates required environment variables, exact origins, MongoDB hostname/IP safety, and production DNS/SRV targets.

### External components

The live Render service and Atlas-backed connection responded successfully to health checks during this audit. SMTP, Cloudinary, and Stripe variables appear in `.env.example`; their presence is not evidence that these services are connected. Uploads currently use local disk.

### Source-file map: where the work lives

| Concern | Main files | What they do |
|---|---|---|
| App startup and HTTP server | `server.js`, `client/src/main.jsx`, `client/src/App.jsx` | Creates the Express/Socket.IO server; mounts the React app and routes for the landing page, three portals, and split workspace. |
| Client sessions and access | `client/src/context/RoleSessionContext.jsx`, `client/src/components/ProtectedPortalGuard.jsx`, `src/middleware/auth.js` | Stores role-specific session state, sends bearer tokens, refreshes access, protects client views, and enforces API identity/role checks. Backend authorization is the security boundary; hiding a page alone is not authorization. |
| Owner workflow | `client/src/pages/UserPortalPage.jsx`, `src/routes/userRoutes.js`, `src/controllers/userController.js` | Searches mechanics, creates direct/broadcast requests, displays history, and supports the owner-side lifecycle. |
| Mechanic workflow | `client/src/pages/MechanicPortalPage.jsx`, `src/routes/mechanicRoutes.js`, `src/controllers/mechanicController.js` | Handles mechanic profile/availability, request feeds and acceptance, assigned-job status, and invoice actions. |
| Administrator workflow | `client/src/pages/AdminPortalPage.jsx`, `client/src/components/AdminCharts.jsx`, `src/routes/adminRoutes.js`, `src/controllers/adminController.js` | Provides approval/blocking, category and record management, filters, and summary analytics. |
| Shared interface | `client/src/components/`, `client/src/styles/app.css` | Reuses authentication, navigation, chat, pagination, status, password, and chart components; responsive breakpoints are defined in the stylesheet. |
| API composition and protection | `src/routes/publicRoutes.js`, `userRoutes.js`, `mechanicRoutes.js`, `adminRoutes.js`, `eventRoutes.js`; `src/middleware/security.js`, `errorHandler.js`, `upload.js` | Separates endpoint groups and applies request validation/security, uploads, not-found handling, and centralized errors. |
| Business services | `src/services/geo.js`, `realtime.js`, `jobQueue.js`, `mailer.js`, `helpers.js`; `src/controllers/chatPaymentController.js` | Matches available mechanics, emits live events, expires stale broadcasts, sends email where configured, and handles chat/payment-state operations. |
| Data and initialization | `src/models/*.js`, `src/config/db.js`, `src/config/runtime.js`, `src/db/migrate.js`, `src/db/seed.js` | Defines Mongoose documents/constraints/indexes, validates runtime settings, connects to MongoDB, syncs indexes, and seeds disposable demo data. |
| Contract, tests, and delivery | `src/docs/openapi.json`, `tests/app.test.js`, `tests/config.test.js`, `tests/openapi.test.js`, `.github/workflows/ci-cd.yml`, `render.yaml`, `Dockerfile`, `.env.example` | Inventories all versioned routes and health/documentation paths; request/response field schemas remain partial. Tests cover application behavior, configuration, and route-contract presence. |

### How the implementation was assembled

The deliverable is best explained as a trace from domain problem to executable workflow: owners need a breakdown request; the API validates and persists it; a direct request identifies a mechanic while a broadcast is matched to available providers; mechanics receive and accept work; the database protects the one-winner transition; the parties continue through status/chat/invoice records; the owner can record a payment state and feedback. Administration supports mechanic approval and operational oversight. The architecture and activity/sequence figures show that same trace rather than a hypothetical system.

The code separates presentation, routing, request handling, services, and persistence. The client calls the versioned Express API for ordinary operations and uses authenticated realtime channels for live messages/notifications. Controllers apply authorization and workflow rules while Mongoose schemas and indexes constrain stored data. Tests exercise representative HTTP and event flows against MongoDB, but the MongoDB-backed tests were not run successfully in this local environment. External payment settlement, reliable email delivery, and cloud media storage are not verified.

`ORVBA_Engineering_Lifecycle.drawio` is a retrospective mapping of repository evidence to the engineering phases taught in the supplied materials. It should not be read as a record that the team used a particular agile framework, held particular meetings, or completed stakeholder validation; those records were not supplied.

## 4. Data model and relationships

![ORVBA MongoDB entity relationships](diagrams/exports/ORVBA_ERD.png)

**Figure 3.** Request-domain ObjectId references and cardinalities. Only declared Mongoose references are connected; these are not SQL foreign keys.

![Payment model references](diagrams/exports/ORVBA_Billing_References.png)

**Figure 4.** Required payment references to a request, user, and mechanic, including the unique request index and the absence of a payment processor.

![ORVBA supporting records](diagrams/exports/ORVBA_Supporting_Records.png)

**Figure 5.** Supporting records and which ones have no declared account relationship. `Admin`, `Feedback`, `RefreshToken`, and `JobLog` are separate collections; role/subject IDs are not represented as enforced references.

| Collection/model | Purpose and constraints visible in model |
|---|---|
| `Admin` | Unique username, password hash, display name. |
| `User` | Name, unique lowercase email and unique phone, password hash, vehicle details, password-reset fields. |
| `Mechanic` | Unique email/phone, service categories, location/coordinates, availability and `Pending`/`Allowed`/`Blocked` status. Indexed by status/availability and category. |
| `ServiceCategory` | Unique name/slug, description, base estimate, active flag. |
| `Request` | User, optional mechanic/category, broadcast/direct type, urgency, location/coordinates, status, estimated cost, attachments and expiry. Compound indexes support dispatch and request lists. |
| `Message` | Request, sender ID/role/name, message body capped at 1,000 characters, read timestamp. |
| `Attachment` | Request and uploader metadata, MIME/name/size/URL; upload layer caps files at 5 MiB and accepts selected image MIME types. |
| `Payment` | Unique request ID, user/mechanic IDs, amount, currency, method, status, reference and paid timestamp. |
| `Feedback` | Sender ID/role/name, category and message. Sender is role-scoped but not declared as a Mongoose `ref`. |
| `RefreshToken` | Unique token ID/hash, role/subject, expiry/revocation/replacement metadata; TTL index on expiry. |
| `JobLog` | Background job type/status, processed count, summary/payload and run time; indexed by type and creation time. |

`database/schema-reference.json` contains collection names and purposes only. No account-record export is included. The application uses MongoDB document references rather than relational foreign keys; referential integrity is enforced in controller logic where needed.

## 5. Authentication, API, and event mechanisms

### HTTP API

- JSON REST operations are grouped under `/api/v1/user`, `/api/v1/mechanic`, `/api/v1/admin`, `/api/v1/events`, and public endpoints.
- Swagger UI is served at `/api/v1/docs`; the JSON specification is at `/api/v1/openapi.json`.
- The OpenAPI contract inventories all 60 versioned route registrations and the health/documentation paths. Field-level request/response schemas and error examples remain incomplete; do not treat it as a complete client contract.
- `parsePagination` clamps requested page and limit; controller results return `page`, `limit`, `total`, and `totalPages`.
- The API applies JSON request-size limits, input sanitization, rate limiting, and role middleware. Mongoose constraints and controller-level checks provide additional validation.

### Authentication lifecycle

1. User/mechanic registration hashes passwords with bcryptjs. Mechanic accounts begin in `Pending` state until an administrator allows them.
2. Login returns a short-lived signed access JWT and a random refresh token.
3. The server stores only a SHA-256 hash of each refresh token. Refresh rotates the token, revokes the previous record, and revokes remaining active tokens for a subject if a revoked token is reused.
4. The client sends access tokens in the `Authorization: Bearer` header and refreshes after a 401 when it has a refresh token. A “remember” option persists tokens in browser local storage; otherwise session storage is used.
5. Role middleware validates the JWT and restricts user/mechanic/admin endpoints. Socket.IO authenticates its handshake token and joins role/subject rooms.

## 6. User workflows and operational rules

![ORVBA request and administration workflows](diagrams/exports/ORVBA_Workflow.png)

**Figure 6.** UML activity flow for request creation and first acceptance. The diagram uses action nodes, decision diamonds, guard labels, and directional arrows; it does not claim a third-party payment flow.

![ORVBA role use cases](diagrams/exports/ORVBA_Use_Cases.png)

**Figure 7.** Role goals within the application boundary. Association lines connect actors to implemented use cases; authorization is enforced separately by API middleware.

![ORVBA acceptance sequence](diagrams/exports/ORVBA_Acceptance_Sequence.png)

**Figure 8.** Time-ordered request/accept messages and the competing-accept alternative. The two outcomes are a successful assignment or HTTP 409; the database update is the concurrency boundary.

### Real-time paths

Socket.IO transports request and mechanic notifications/chat. Authenticated event routes also support Server-Sent Events for user, mechanic, and admin streams. Broadcast acceptance is handled by a conditional MongoDB update; competing mechanics receive a conflict instead of duplicating assignment.

### A. Broadcast roadside request

1. An authenticated owner enters location, issue, category, urgency, radius and optional coordinates/photo.
2. The server queries allowed and available mechanics and matches by coordinate distance (Haversine) or overlapping location text. If no nearby match exists, the matching helper falls back to all available online mechanics.
3. The API stores a pending broadcast and emits it to eligible mechanics.
4. A mechanic acceptance uses an atomic conditional update. Only one mechanic can claim the pending request; a competing accept gets HTTP 409 and the winning job is removed from other feeds.
5. The parties can chat, update status, invoice, record payment state and provide feedback. A background worker periodically expires stale pending broadcasts.

### B. Direct request

An owner searches/filters the mechanic list, chooses a provider, and submits a request directly. The mechanic then manages the assignment and remaining request lifecycle.

### C. Mechanic approval and administration

New mechanics default to `Pending`; login/availability is constrained by approval status. An administrator can allow or block a mechanic, manage categories, inspect paginated records, moderate feedback, and view request/urgency analytics. Admin job operations can generate analytics snapshots or expire stale broadcasts.

### D. Invoice and payment-state handling

The mechanic can create/update an invoice record, and an owner can set an eligible pending payment record to `Paid`. The handler updates application state and stores a method/reference; no payment gateway, card tokenization, settlement, refund workflow, or processor webhook was evidenced. This is a demo payment-state workflow, not live financial processing.

## 7. Development tools and how they were used

| Tool/application | Role in the project | What a developer uses it for |
|---|---|---|
| Visual Studio Code | Source editor; `E:\web project\ORVBA.code-workspace` opens only the `orvba` source folder and hides generated/private folders in Explorer. | Edit client/server JavaScript, JSON, CSS, tests, and Markdown; run terminal commands from the repository. |
| Node.js 22 + npm | Runtime and package scripts (versions aligned with CI/Docker configuration). | Install dependencies with `npm ci`; build with `npm run build`; run migration, seed, server, and tests. |
| MongoDB 7 or MongoDB Atlas | Local/managed persistence option. | Provide a private `MONGO_URI`; run migrations and optional development seed. Live health checks reported MongoDB connected; direct Atlas inventory access was not available. |
| React + Vite | Client component framework and build/dev server. | Build a production bundle or run the client hot-reload server alongside Express. |
| Express + Mongoose | REST backend and document persistence layer. | Expose route groups, validate/access data, define schemas/indexes, and enforce workflow constraints. |
| Socket.IO + SSE | Live transport implemented by the application. | Deliver authenticated request notifications/chat or event streams; this is not a separate user-installed service. |
| GitHub Actions | Continuous integration configuration. | Build the frontend, run migrations, and test against a CI MongoDB service; current uncommitted changes are not covered by the last passing run. |
| Render blueprint | Docker-hosted deployment configuration. | `render.yaml` names the service, Dockerfile, private environment values, HTTPS origin, port, and health path; live health is verified, but Render dashboard settings were not inspected. |
| Swagger UI / OpenAPI | API exploration and route inventory. | Open `/api/v1/docs`; all versioned routes are listed, while some field-level schemas remain partial. |
| diagrams.net (Draw.io) | Editable diagram authoring format. | Open the `.drawio` sources under `docs/diagrams/`, edit layout/labels, then export updated PNGs for the report. |
| Browser | Local/manual interface and acceptance checks. | Use `http://localhost:3000` after a local build/start, or `http://localhost:5173` with Vite development mode. |

The project is written in JavaScript (CommonJS on the server and JSX/ES modules in the client), with HTML-compatible JSX, CSS, JSON configuration/OpenAPI, and MongoDB documents. It is not a C/Linux systems-programming project; the C file-descriptor, process/IPC, POSIX socket, `epoll`, and pthread examples in the attached Systems Programming lecture/tutorials are outside the implementation scope.

## 8. Interface, responsiveness, and accessibility

The React application exposes a public landing page and three role portals; `/workspace` presents a split view. Existing report screenshots are retained under `docs/report_assets/` and illustrate interface states; they are not a substitute for live user-workflow testing.

![Landing page and role portals](report_assets/screenshot-landing.png)

![Owner request, search, chat, and history](report_assets/screenshot-owner-request.png)

![Mechanic workspace and admin analytics](report_assets/screenshot-mechanic-admin.png)

The app uses React components rather than a single monolithic page. CSS has responsive breakpoints at 1100, 768, and 420 pixels; page content uses Bootstrap layout utilities, and Chart.js is configured to resize. Source contains semantic navigation/sections, `aria-label`s for controls/dialogs, a visible-focus style, and a skip-link focus style.

These are source-level accessibility affordances only. There is no recorded WCAG conformance audit, automated accessibility test, keyboard-only acceptance test, screen-reader test, or cross-device visual test result. Complete those checks before making an accessibility compliance claim.

## 9. Security, privacy, and known risks

### Implemented controls

- bcryptjs password hashing; strong required `JWT_SECRET`; hashed, expiring, rotating refresh-token records.
- Backend role checks and request-participant checks.
- Helmet security headers, exact CORS allowlist, API/auth rate limiters, body size limit and removal of Mongo-style `$`/`.` keys.
- Production MongoDB hostname and DNS/SRV checks reject local/private/reserved destinations.
- Upload filter allows JPEG/PNG/WEBP/GIF MIME types with a 5 MiB limit and generated filenames.
- `.env`, private DB export folder, dependencies, build output and runtime upload files are excluded from Git/workspace view.

### Risks and boundaries

- This report is not a penetration test. No independent OWASP review, dependency audit, threat model, backup/restore test or production monitoring evidence was supplied.
- The middleware disables Helmet CSP (`contentSecurityPolicy: false`). This is an outstanding security-hardening item for the live service; add a policy compatible with the app and test it before claiming complete OWASP hardening.
- Upload filtering trusts the declared MIME type; content-signature inspection and durable storage are not implemented. Render Free filesystem uploads may disappear on restart/redeploy.
- The source now suppresses reset OTPs in production and returns a generic 503 when mail delivery fails; it clears the pending reset token. Development/test mode retains the demo OTP response for local testing. This correction is uncommitted and must be deployed before it protects the live service.
- Reset OTPs are stored as SHA-256 hashes and expire after 15 minutes. A dedicated rate-limiting policy exists on reset routes; production SMTP delivery still needs configuration and end-to-end verification.
- User registration/password reset accepts a lower minimum password length than the 12-character threshold recommended for deployment/admin/demo secrets. Define a consistent password policy and validate it server-side.
- LocalStorage persistence is available for remembered sessions; stored browser tokens increase impact if script injection occurs. Consider secure, HttpOnly cookie sessions and CSP review for a public deployment.
- The Codespaces CORS exception allows only the exact `http://localhost:3000` origin when `CODESPACES=true`; this worktree change is uncommitted and its production deployment status is not confirmed.

## 10. Verification, tests, and CI

### Test inventory

`tests/app.test.js` defines 20 MongoDB-backed integration scenarios covering health/OpenAPI/SPA routes, categories, account and refresh flows, NoSQL input, role isolation, mechanic approval, uploads, Socket.IO, atomic dispatch, chat, invoice/payment state, lifecycle/ratings, filters, jobs, admin aggregation/pagination, OTP/feedback, and account controls.

`tests/config.test.js` defines 7 runtime/security cases in the current working tree, covering mandatory secrets/admin credentials, origin parsing, Codespaces forwarded-origin handling, public MongoDB addressing, JWT fallback rejection, and production seed refusal. `tests/security.test.js` adds 2 cases proving reset OTPs are not returned or retained when production mail is unavailable and are stored as hashes.

`tests/openapi.test.js` adds 2 contract checks: all 60 versioned Express route registrations have matching OpenAPI operations, and production/local servers plus health/documentation endpoints are present. OpenAPI request/response payload schemas are not complete, so route coverage alone is not full API-contract compliance.

### Recorded verification status at report time

| Check | Result | Scope/caveat |
|---|---|---|
| React production build | Pass | `npm run build` in the current worktree |
| Focused configuration tests | Pass, 7/7 | `node --test tests/config.test.js` |
| Full local suite | Partial | 11 non-database tests pass; `npm test` cannot complete its 20 integration scenarios because connection to `127.0.0.1:27017` is refused |
| GitHub Actions | Not verified for this worktree | GitHub CLI REST calls returned 404 for this private repository; the current local changes are uncommitted |
| `git diff --check` | Pass | Current local patch |
| Live deployment / HTTPS health | Pass at check time | `https://orvba-web.onrender.com/api/health` and `/api/v1/health` returned HTTP 200 and `database: connected` on 2026-12-05 |

The CI workflow runs Node.js 22, MongoDB 7, React build, migrations and test suite. Render deployment is optional and only triggered if its deploy-hook secret is configured.

## 11. Development setup and demo accounts

### Prerequisites

- Node.js 22 and npm (Node 22 is specified in CI and the Docker base image).
- MongoDB 7 locally, or another reachable MongoDB instance.
- A modern browser. VS Code is optional; from the outer web folder, open `ORVBA.code-workspace` to view only the `orvba` source repo and hide generated/private folders.

### Local run

1. Open a terminal in the `orvba` repository and install dependencies with `npm ci`.
2. Copy `.env.example` to `.env`. Set `MONGO_URI` privately, along with a random JWT secret of at least 32 characters, nonempty `ADMIN_USERNAME`, `ADMIN_PASSWORD` of at least 12 characters, demo user/mechanic passwords of at least 12 characters, and exact local CORS origins.
3. Start local MongoDB using the private connection settings in `.env`.
4. Run `npm run migrate`, then `npm run seed` to populate local demo data.
5. Run `npm run build`, then `npm start`; open `http://localhost:3000`.
6. For Vite hot reload, keep the backend running with `npm start` and start `npm run dev:client` in another terminal; open `http://localhost:5173`.
7. Run config, API contract, and security tests with `node --test tests/config.test.js tests/openapi.test.js tests/security.test.js`. `npm test` defines 31 cases; its 20 integration scenarios require MongoDB to be available.

Demo seeding is forbidden when `NODE_ENV=production`. Existing demo accounts are upserted; to recreate all sample data locally, use `node src/db/seed.js --reset` only against a disposable local database.

### Seeded demo account inventory

| Identifier | Role | Credential handling |
|---|---|---|
| `user1@orvba.com`, `user2@orvba.com`, `user3@orvba.com` | Vehicle owner | Password redacted; set `DEMO_USER_PASSWORD` privately in local `.env` before first seed. |
| `mech1@orvba.com`, `mech2@orvba.com`, `mech3@orvba.com`, `mech4@orvba.com` | Mechanic | Password redacted; set `DEMO_MECHANIC_PASSWORD` privately before first seed. One seeded mechanic begins pending approval; the others are allowed. |
| `admin` (reported deployment username) | Administrator | Password redacted. Keep `ADMIN_USERNAME`/`ADMIN_PASSWORD` private; bootstrap occurs only when the Admin collection is empty. |

No plaintext passwords, hashes, tokens, secrets, or database URIs are included in this report. Password hashes are not recoverable. Set new unique values and reset any demo credentials that may have been exposed elsewhere. For an existing seeded user/mechanic, `$setOnInsert` does not replace an existing password; use the application password-reset flow or recreate only a disposable local DB.

## 12. Cloud deployment and MongoDB Atlas

### Render blueprint and current live verification

`render.yaml` defines the reported `orvba-web` Docker web service on the Free plan:

- Image build: `Dockerfile` (`npm ci` and `npm run build`)
- Container entrypoint: `npm run migrate && node server.js`
- Health path: `/api/health`
- `NODE_ENV=production`
- `PORT=3000` and exact `CORS_ORIGINS=https://orvba-web.onrender.com`
- Private dashboard values: `MONGO_URI`, `ADMIN_USERNAME`, `ADMIN_PASSWORD`, and `CORS_ORIGINS`
- `JWT_SECRET` is a private dashboard value and is not stored in repository files

The runtime requires `MONGO_URI`, `JWT_SECRET`, `ADMIN_USERNAME`, `ADMIN_PASSWORD`, and `CORS_ORIGINS`; production validation also requires `NODE_ENV=production`. The health endpoints returned HTTP 200 with `database: connected` during this report update. A health response does not verify account access, collection/index totals, backup policy, or all user workflows. Keep all values in hosting settings and never in repository files or reports.

### Atlas database and access

The configured application connects to a single MongoDB database named by the database path in `MONGO_URI`; roles are represented by collections (for example `users`, `mechanics`, and `admins`), not separate databases. The repository has 11 Mongoose models and 23 declared schema indexes; with one automatic `_id` index per collection, 34 is the expected index total for the 11 collections. The public health endpoint does not expose deployed inventory, so verify actual counts in authorized Atlas access. Use separate database names/users for independent projects sharing a cluster, least-privilege credentials, and a restricted network allowlist.

### Deployment status and constraints

The public HTTPS site and MongoDB connectivity were verified through read-only health requests. We did not inspect Render secret values, query production account data, or validate live user workflows with credentials.

Free Render filesystems are ephemeral. Current uploads are saved under local `uploads/`, so production uploads may be lost on redeploy/restart. Configure durable object storage or accept this limitation before using real user uploads. There is no payment provider or durable production email configuration confirmed.

## 13. Limitations, pending work, and defense checklist

### Highest-priority pending items

1. Obtain the official semester rubric PDF and verify criterion wording/point values against the matrix in this report.
2. Supply verified individual team contributions; do not infer them from code ownership.
3. Perform an authenticated end-to-end smoke test for all three roles without exposing demo credentials; verify account lifecycle and approval states.
4. Deploy and verify the production OTP safety correction; configure SMTP delivery and secure token storage.
5. Decide on a real payment processor or clearly present payment as a simulated status record.
6. Choose persistent upload/object storage and test upload retrieval after service restart.
7. Complete OpenAPI request/response schemas and error/status examples; route coverage now matches the 60 registrations but payload documentation remains partial. Obtain stakeholder/teaching-team approval for the SRS and low-fidelity wireframes.
8. Run all MongoDB integration tests in CI for the final committed revision; the local machine used for this report has no MongoDB service.
9. Perform accessibility, security, dependency, backup/restore and deployment smoke tests; record actual results.
10. Review the Render free-plan suitability and use durable object storage for production uploads.

### Defense preparation

- Start with a clean disposable database, run migrations and local demo seed.
- Verify user registration/login, broadcast and direct request, mechanic approval/acceptance, chat, status transitions, invoice/payment-state update, feedback, and administrator filters/charts.
- Explain the atomic first-accept-wins update and show the competing request conflict test.
- State clearly that payment is simulated, media is local-disk, and the health check verifies service/database connectivity but not complete production readiness.
- Keep credentials private; do not display `.env`, secrets, stored hashes, or user tokens during the defense.
- Confirm each participant’s actual contribution and rehearse individual technical questions.

## Source references

Evidence cited in this report is in the current web repository:

- Application entry and routes: `server.js`, `src/routes/`
- Runtime, database and security: `src/config/`, `src/middleware/`
- Business logic: `src/controllers/`, `src/services/`
- Models and lifecycle scripts: `src/models/`, `src/db/`
- Frontend: `client/src/App.jsx`, `client/src/context/`, `client/src/pages/`, `client/src/components/`
- API contract: `src/docs/openapi.json`
- Automated tests: `tests/app.test.js`, `tests/config.test.js`
- CI/deploy/setup: `.github/workflows/ci-cd.yml`, `render.yaml`, `Dockerfile`, `.env.example`, `README.md`
- Diagram sources and exports: `docs/diagrams/`
- Safe schema overview: `database/schema-reference.json`
