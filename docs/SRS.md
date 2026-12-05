# ORVBA Software Requirements Specification

**Status:** implementation-derived draft; stakeholder approval and formal rubric sign-off are not recorded.  
**System:** On Road Vehicle Breakdown Assistance (ORVBA)  
**Version:** 1.0 — 2026-12-05

## 1. Purpose and scope

ORVBA coordinates roadside assistance requests between vehicle owners and mechanics, with administrative controls for provider approval and operational review. The system is a React web client backed by a Node.js/Express REST API, MongoDB through Mongoose, and authenticated real-time events.

The specification describes behavior evidenced in the repository. Payment records represent application state only; no payment processor is integrated. Uploads use local disk. The live HTTPS application and MongoDB connectivity responded to health checks during this revision, but full live role workflows have not been independently accepted.

## 2. Stakeholders and actors

| Actor | Goal |
|---|---|
| Vehicle owner | Find a provider or broadcast a breakdown, track service, communicate, review invoice/payment state, and leave feedback. |
| Mechanic | Maintain profile/availability, receive and claim work, update a job, communicate, and create invoice records. |
| Administrator | Approve or block mechanics, manage service categories, review operational records and analytics, and run supported jobs. |
| Operator | Configure database and secrets, deploy the service, and monitor health. |

## 3. Functional requirements

| ID | Requirement | Evidence / acceptance condition |
|---|---|---|
| FR-01 | The system shall authenticate owner, mechanic, and administrator roles separately. | Successful login returns role-scoped auth; backend role middleware rejects cross-role access. |
| FR-02 | The system shall register owners and mechanics and allow credential recovery/change flows. | User/mechanic auth route groups implement registration, login, refresh, logout, reset, and password-change operations. |
| FR-03 | The system shall allow owners to search/filter mechanics and create direct or broadcast requests. | User portal and `/api/v1/user` request/mechanic endpoints. |
| FR-04 | The system shall allow eligible mechanics to review broadcast offers and accept or dismiss them. | Mechanic broadcast feed; pending-only database update ensures one winner and conflicts return HTTP 409. |
| FR-05 | The system shall support request status changes and request history for participants. | User/mechanic request endpoints and role/participant authorization. |
| FR-06 | The system shall provide request-scoped chat and live notifications. | Authenticated Socket.IO and Server-Sent Events, plus request message endpoints. |
| FR-07 | The system shall accept supported image attachments for assistance workflows. | Authenticated multipart upload endpoint with configured size/MIME checks; storage is local disk. |
| FR-08 | The system shall support mechanic invoice records and owner payment-state updates. | Invoice/payment controllers and MongoDB records; this is not card processing or settlement. |
| FR-09 | The system shall support feedback submission and administrative moderation. | User/mechanic feedback endpoints and administrator list/delete operations. |
| FR-10 | The system shall allow administrators to approve/block mechanics, manage categories, and review users, requests, feedback, payments, jobs, and analytics. | Protected admin endpoints and dashboard components. |
| FR-11 | The system shall process supported background jobs, including stale broadcast expiry and analytics snapshots. | `src/services/jobQueue.js`, job records, and manual admin job endpoint. |
| FR-12 | The system shall expose liveness/database status and API documentation endpoints. | `/api/health`, `/api/v1/health`, `/api/v1/docs`, and `/api/v1/openapi.json`. |

## 4. Data and interface requirements

The application defines 11 Mongoose models/collections: Admin, User, Mechanic, ServiceCategory, Request, Message, Attachment, Payment, Feedback, RefreshToken, and JobLog. The code defines 23 schema indexes; each collection also receives MongoDB's default `_id` index, giving an expected total of 34 if all models are deployed. Live collection/index counts must be confirmed in authorized Atlas access; the public health endpoint does not expose them.

The versioned API exposes 60 route registrations. `src/docs/openapi.json` inventories these operations and health/documentation paths. Several payload schemas and detailed error examples remain generic and require further contract work.

## 5. Quality and operational requirements

- **Security:** hash passwords and reset OTPs; require a strong JWT secret; rotate/revoke refresh tokens; enforce server-side roles and participant checks; use exact CORS origins, Helmet, rate limits, request sanitization, and bounded upload/body sizes.
- **Availability/operations:** use `/api/health` for service health; the observed production health response reported the database connected on 2026-12-05. Monitoring, backup/restore, and recovery objectives are not documented.
- **Compatibility:** serve a React single-page application from the same origin as the API in production; client API calls use relative `/api/v1/...` paths.
- **Usability/accessibility:** CSS defines responsive breakpoints and visible focus styles. Responsive behavior at 1440/768/375 px and WCAG conformance require dedicated acceptance tests; neither is claimed by this SRS.
- **Data durability:** production uploads currently use local disk and may be lost on service restart/redeploy. Durable object storage is pending.
- **Privacy:** never commit credentials, MongoDB URIs, tokens, password hashes, or user exports. Production passwords belong in private account/deployment settings and should be rotated if exposed.

## 6. Constraints and unresolved acceptance

The system requires Node.js 22, MongoDB, and private runtime configuration. Seed data is development-only and is disabled in production. SMTP delivery and a real payment gateway are not verified. The full database-backed integration suite has 20 scenarios but could not run on the report workstation because MongoDB was unavailable at `127.0.0.1:27017`; local build and non-database tests pass. Formal stakeholder acceptance, usability testing, security testing, and review against the official capstone rubric remain outstanding.

## 7. Traceability sources

Implementation references include `README.md`, `src/routes/`, `src/controllers/`, `src/models/`, `src/middleware/`, `src/services/`, `client/src/`, `tests/`, `render.yaml`, and the detailed [technical project report](ORVBA_Project_Report.md).
