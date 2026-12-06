# ORVBA — On Road Vehicle Breakdown Assistance Platform

## 2 Table of Contents

[[TOC]]

## 3 Table of Figures

[[FIGURES]]

## 4 Introduction

### Project overview

Vehicle breakdowns can leave drivers stranded without a reliable way to find nearby assistance, compare service providers, or coordinate an arrival. ORVBA is a browser-based roadside assistance platform that connects vehicle owners, roadside mechanics, and system administrators through role-specific portals.

The application is implemented as a React 18 single-page client with a Node.js/Express REST API, Socket.IO real-time communication, and MongoDB persistence through Mongoose. Its request lifecycle supports location and urgency details, an optional image attachment, mechanic search, broadcast dispatch or direct booking, first-accept-wins assignment, job status updates, request chat, invoice/payment-state records, and feedback. Administrators can review mechanics, manage service categories, inspect operational records, and view dashboard summaries.

### Scope and operating boundary

The source provides three backend-enforced roles (`user`, `mechanic`, and `admin`) and versioned API routes under `/api/v1`. Live Render and MongoDB Atlas connectivity was checked on 6 December 2026: both health endpoints reported a connected database, and role-specific production logins plus authenticated reads returned HTTP 200. This is point-in-time evidence, not proof of every workflow, Atlas collection/index totals, payment settlement, or durable file storage.

The current payment flow records invoice and payment state; it is not evidence of a connected card processor. Location matching uses application coordinates and distance calculations rather than turn-by-turn navigation. Upload metadata is persisted, but the code uses local disk storage and does not establish durable cloud object storage. Those limits are stated rather than represented as completed integrations.

## 5 Objectives

### Primary objective

Provide a coherent, secure web workflow for requesting roadside help, assigning a qualified mechanic, communicating status, and recording service completion and feedback.

### Technical and functional objectives

1. Support broadcast requests and direct mechanic booking with a conditional first-accept-wins state transition.
2. Isolate owner, mechanic, and administrator actions with backend role checks and authenticated access-token/refresh-token handling.
3. Give users and mechanics live request notifications and request-scoped chat through Socket.IO.
4. Capture issue details, location, urgency, vehicle information, and optional image metadata; provide request tracking, invoice-state records, and feedback.
5. Give administrators mechanic review, category and operational record management, paginated/filterable lists, and summary charts.
6. Validate request data, centralize API errors, protect HTTP headers and origins, rate-limit sensitive routes, and restrict file uploads.
7. Keep deployment and database secrets in environment configuration, provide migration/seed/test scripts, and document a reproducible local run.
8. Maintain automated coverage for API workflows, role boundaries, runtime configuration, and OpenAPI route inventory; report environment-blocked tests distinctly from passing tests.

## 6 Motivation

Drivers facing a breakdown need to make quick decisions while potentially exposed to traffic, weather, or unfamiliar locations. Phone-based coordination can make provider availability, expected arrival, service progress, and estimated costs difficult to track. A single workflow can reduce repeated calls by collecting issue and location data once, offering nearby mechanics a dispatch request, and keeping both parties aligned as the work progresses.

ORVBA uses a web client so that owners and mechanics can access the service without installing a native application. The API validates role-specific operations, MongoDB stores the request and its related records, and Socket.IO delivers live updates. Direct booking provides choice when an owner has selected a mechanic; broadcast dispatch can reach eligible available mechanics and atomically assign the request to one successful acceptor. Administrative review provides a control point for mechanic onboarding and service operations.

These are design motivations and intended benefits, not measured outcomes. The repository does not include a field study, latency benchmark, usability evaluation, or production incident dataset from which to quantify reduced response times.

## 7 Contribution

The existing project report identifies Team 39 and the following roster. Repository history attributes commits to one GitHub account; it does not provide verified person-by-person task allocation. The matrix therefore records the shared project scope without inventing individual ownership.

[[CONTRIBUTIONS]]

The team deliverables represented in the repository cover system analysis and documentation; ERD, architecture, and workflow diagrams; React portals and responsive styling; Express routes and role-based authorization; Socket.IO events; MongoDB models, migration, and seeding; Render/GitHub Actions configuration; automated tests; and final project documentation. Individual authorship statements were not supplied.

## 8 Methodology, including the Tools & Technologies Used

### Development method

The implementation is described as four iterative milestones based on the artifacts present; this is a project summary, not an independently verified sprint log.

1. **Architecture and prototyping:** define user roles, route structure, initial UI, and the core MongoDB entities.
2. **Core API and database:** implement Mongoose models, validation, authentication, role-protected endpoints, migrations, and local demo seeding.
3. **Full-stack and real-time integration:** connect role-specific React portals to the REST API and Socket.IO; implement broadcast/direct requests, chat, status transitions, uploads, invoices, and feedback.
4. **Hardening and delivery:** add runtime configuration checks, security middleware, automated tests, OpenAPI inventory, Docker/Render configuration, CI, report assets, and local setup instructions.

### System architecture

![ORVBA system architecture](diagrams/exports/ORVBA_Architecture.png)

**Figure 1.** Implemented client/API/service/data boundaries and the real-time event path. Production database connectivity was health-checked; optional external services are not implied by this diagram.

The React client communicates with the Express API using JSON over HTTPS in production and local HTTP in development. Socket.IO supports authenticated request updates and chat. Express routes and controllers apply the role-specific operations, shared services handle dispatch, real-time events, file metadata, and background tasks, and Mongoose models persist domain records. Uploaded files currently use local disk storage.

### Tools and technology choices

| Area | Technologies found in the repository | Purpose and evidence boundary |
|---|---|---|
| Frontend | React 18, Vite, React Router, Context API, Chart.js, responsive CSS | Component-based portals, route navigation, session state, and admin charts. |
| Backend | Node.js, Express, Socket.IO, JWT, bcryptjs, Helmet, CORS, express-rate-limit, Multer, Swagger UI/OpenAPI | REST endpoints, authentication, real-time events, security middleware, uploads, and API exploration. |
| Database | MongoDB, Mongoose | Document persistence, model validation, references, unique constraints, and indexes defined in schemas. |
| Delivery | Git, GitHub Actions, Docker, Render configuration | Source control, build/test workflow, container packaging, health checks, and hosting configuration. |
| Verification and documents | Node.js built-in test runner, Supertest, Draw.io, Python/ReportLab | Automated tests, editable diagrams, and PDF generation. |

The checked-in OpenAPI document inventories versioned routes, but several operation schemas remain generic. Runtime configuration and CI files are evidence of deployment readiness; they do not prove that every external provider is configured or that a deployment has completed.

## 9 Database Design

### Entity-relationship diagram

![ORVBA MongoDB entity-relationship diagram](diagrams/exports/ORVBA_ERD.png)

**Figure 2.** ORVBA collections and declared ObjectId references across the core, payment, and supporting-record sheets. Multiplicities describe the application data model; MongoDB does not enforce SQL foreign-key constraints.

![Payment model references in Figure 2](diagrams/exports/ORVBA_Billing_References.png)

![Supporting collections in Figure 2](diagrams/exports/ORVBA_Supporting_Records.png)

The project defines 11 Mongoose models. Fields marked as `ref` provide the explicit associations below. `Message.senderId`, `Attachment.uploadedById`, and `Feedback.senderId` are role-scoped ObjectIds without a Mongoose `ref`; they are not shown as enforced foreign-key relationships. `RefreshToken.subjectId` is also role-scoped. The schema reference and sample dataset are in `database/`.

### Collection dictionary

| Collection | Principal fields and validation | Relationships and indexes |
|---|---|---|
| `admins` | `username` required/unique; `password` required; `name` defaulted; timestamps. | Username unique index. |
| `users` | `name`, `email`, `phone`, and `password` required; email lowercased/unique; phone unique; optional vehicle and password-reset metadata. | Account identity; timestamps. |
| `mechanics` | Required name, email, phone, password, and location; coordinates; specialty; approval status enum; availability and rating/job counters. | `categories[]` references `ServiceCategory`; indexes on status/availability and categories; email/phone unique. |
| `servicecategories` | Required unique name and slug; description, non-negative base estimate, icon, active flag. | Referenced by mechanics and requests; name/slug unique. |
| `requests` | Owner, description, and location required; request type and status enums; urgency enum; non-negative estimate; rating range 0–5; target/declined mechanics, coordinates, expiry, and lifecycle dates. | References `User`, `Mechanic`, `ServiceCategory`, and `Attachment`; compound indexes support status/dispatch and role history. |
| `messages` | Request, sender ID/role/name, and body required; role enum; body maximum 1,000 characters; read timestamp. | Request reference; index by request and creation time. |
| `attachments` | Uploader ID/role, original and stored names, MIME type, non-negative byte size, and URL required. | Optional request reference; index by request and creation time. |
| `payments` | Request, owner, mechanic, amount >= 1, currency/method/status enums, transaction reference, notes, paid timestamp. | Request/user/mechanic references; unique request ID; role history indexes. This represents payment state, not processor settlement. |
| `feedbacks` | Sender ID/role/name and message required; category enum. | Sender role is represented without a declared `ref`. |
| `refreshtokens` | Unique token ID and token hash; subject ID, role enum, expiry, revocation, and replacement metadata. | Role-scoped subject ID; subject/role compound index and TTL index on expiry. |
| `joblogs` | Job type/status enums, processed count, summary, flexible payload, and run time. | Compound index by job type and creation time. |

The schema indexes are declared in Mongoose model definitions and synchronized by `npm run migrate`. An exact live collection/index inventory requires read-only access to the deployed database; it is not inferred from a health response. `database/orvba_web_database.json` is a synthetic local sample, not a production dump.

## 10 Flowchart Showing How the Project Works

![ORVBA request and first-acceptance flow](diagrams/exports/ORVBA_Workflow.png)

**Figure 3.** Request-mode decision, broadcast acceptance, atomic claim, and the competing-accept outcome.

### End-to-end lifecycle

1. A visitor registers or signs in; the API issues role-scoped tokens and the client routes the session to its role portal.
2. A vehicle owner enters the issue, location, urgency, vehicle details, and optional image. The owner chooses broadcast dispatch or selects a mechanic for direct booking.
3. The server validates and stores the request. For broadcast dispatch it selects eligible mechanics and emits request notifications. For a direct request it associates the selected mechanic.
4. A mechanic accepts an offered request. The server conditionally changes the request only while it is still pending. The successful update assigns one mechanic; a competing accept receives a conflict result because the request is already claimed.
5. The owner and mechanic exchange request-scoped messages and status updates through the application and its real-time events. The mechanic progresses the job through the supported states and records an invoice/payment state.
6. The owner can review the completed request and submit feedback. Administrators review mechanic accounts and monitor operational summaries.

The acceptance rule prevents multiple mechanics from winning the same broadcast request. The sequence is backed by a conditional database update and automated integration scenarios; those database-backed scenarios require a running MongoDB service to execute locally.

## 11 Screenshots of the Website's Interfaces and Main Functions

The landing page, owner login, Swagger UI, and health response below were freshly captured from the live production site on 6 December 2026 at a 1440x1000 browser viewport. The remaining workflow images are earlier project captures without retained capture timestamps or viewport metadata; they are illustrative and do not certify current live state, responsive acceptance at every requested width, or end-to-end account workflows.

### Production demo-account verification

The production demo passwords authenticate live accounts and are therefore kept out of this report and the public submission archive. Obtain passwords through a private channel and rotate them before a public defense. On 6 December 2026, the role-specific login routes and authenticated read endpoints returned HTTP 200; test refresh tokens were logged out after use.

| Role / portal | Account identifiers | Live verification |
|---|---|---|
| Administrator (`/admin`) | `admin` | Login and `/api/v1/admin/overview` succeeded. The overview reported 3 users, 4 mechanics, 6 requests, and 2 feedback records. |
| Vehicle owner (`/user`) | `user1@orvba.com`, `user2@orvba.com`, `user3@orvba.com` | `user1` login and `/api/v1/user/requests` succeeded; 2 requests were returned. The other accounts were not individually login-tested. |
| Mechanic (`/mechanic`) | `mech1@orvba.com`, `mech2@orvba.com`, `mech3@orvba.com`, `mech4@orvba.com` | `mech1` login and `/api/v1/mechanic/requests` succeeded; 2 requests were returned. Admin records showed `mech1`, `mech2`, and `mech4` as `Allowed`, and `mech3` as `Pending`. |

The API uses separate login routes: `/api/v1/admin/auth/login`, `/api/v1/user/auth/login`, and `/api/v1/mechanic/auth/login`; there is no shared `/api/v1/auth/login` route.

![ORVBA landing page and role navigation](report_assets/screenshot-landing.png)

**Figure 4.** Landing page with entry points for the vehicle-owner, mechanic, administrator, split workspace, and API documentation.

![Vehicle owner request creation and tracking](report_assets/screenshot-owner-request.png)

**Figure 5.** Owner portal with request details, broadcast dispatch inputs, active request status, and invoice/feedback controls.

![Mechanic broadcast and assigned jobs](report_assets/screenshot-mechanic-admin.png)

**Figure 6.** Mechanic dispatch view showing nearby broadcast work, availability, assigned jobs, and status actions.

![Administrator analytics dashboard](report_assets/screenshot-admin-analytics.png)

**Figure 7.** Administrator KPIs, status and urgency charts, mechanic approval controls, and operational lists.

![Request live chat](report_assets/screenshot-live-chat.png)

**Figure 8.** Request-scoped chat dialog showing messages between the owner and assigned mechanic.

![Direct mechanic search](report_assets/screenshot-mechanic-search.png)

**Figure 9.** Owner mechanic search with category/sort filters and direct booking actions.

![Multi-role workspace](report_assets/screenshot-split-workspace.png)

**Figure 10.** Split workspace showing owner, mechanic, and administrator portal panels together.

![OpenAPI documentation](report_assets/screenshot-openapi.png)

**Figure 11.** Live Swagger UI route inventory and production server selection.

![Current vehicle-owner authentication portal](report_assets/screenshot-auth-login.png)

**Figure 12.** Live vehicle-owner login screen with registration and password-reset entry points.

![Current production health response](report_assets/screenshot-health.png)

**Figure 13.** Live `/api/health` response showing service status and database connectivity at capture time.

## 12 Conclusion & Future Work

ORVBA brings roadside assistance requests, mechanic dispatch, role-specific operations, chat, status tracking, invoice/payment-state records, feedback, and administration into one full-stack web application. Its architecture and repository include React, Express, Socket.IO, MongoDB/Mongoose, protected APIs, security middleware, tests, deployment configuration, and editable project documentation. Current evidence includes live role-login and authenticated-read checks, while the report explicitly separates those facts from complete live workflow acceptance, real payment settlement, durable upload storage, accessibility certification, and a live database inventory.

Future work should prioritize durable object storage and verified upload retrieval; a payment provider with signed webhooks and auditable settlement; automated browser-based role workflows and responsive/accessibility checks; a complete typed OpenAPI request/response contract; live map routing and mechanic GPS tracking with user consent; push notifications; native mobile clients; and an evaluated vehicle-fault triage assistant.
