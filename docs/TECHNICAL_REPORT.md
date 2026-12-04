# ORVBA Technical Specification & Capstone Report

## 1. Software Requirements Specification (SRS)
- **Domain**: Real-Time On Road Vehicle Breakdown Assistance (ORVBA) multi-role dispatch platform.
- **Roles**:
  - **Vehicle Owner (`user`)**: Register/login, broadcast roadside emergencies to all nearby mechanics (with GPS coordinates, radius, service category, and breakdown photo upload), optionally search & select a specific mechanic, chat live via WebSockets, pay invoices, and rate completed repairs.
  - **Mechanic (`mechanic`)**: Register with workshop location & service categories, undergo Admin verification, toggle Online/Offline availability, receive real-time nearby broadcast jobs (atomic first-accept-wins), chat live with drivers, progress job lifecycle, and issue invoices.
  - **Administrator (`admin`)**: View KPI metrics and interactive Chart.js analytics, approve/block mechanics, manage service categories, inspect paginated requests/users/payments, moderate feedback, trigger background jobs, and rotate admin credentials.

## 2. Backend & Database Architecture
- **API Versioning**: All endpoints served under `/api/v1/...`, documented via OpenAPI 3.0 at `/api/v1/docs`.
- **Database Schema (11 Collections)**:
  1. `Admin`
  2. `User`
  3. `Mechanic` (M:N with `ServiceCategory`)
  4. `ServiceCategory`
  5. `Request` (1:N from `User`, `Mechanic`, `ServiceCategory`; M:N `targetMechanicIds` & `declinedBy`)
  6. `Message` (1:N from `Request`)
  7. `Attachment` (1:N from `Request`)
  8. `Payment` (1:1 per `Request`)
  9. `Feedback`
  10. `RefreshToken` (TTL-indexed rotating refresh tokens)
  11. `JobLog` (background worker execution audit)
- **Atomic First-Accept-Wins Concurrency Control**:
  `Request.findOneAndUpdate({ _id, requestType: 'broadcast', status: 'Pending', mechanicId: null }, ...)` prevents double-assignment under simultaneous mechanic accepts; losing requests return HTTP `409 Conflict` while Socket.IO removes the job from all other mechanics' screens.

## 3. OWASP Top 10 & Security Controls
- **Password Security**: `bcryptjs` salted hashing.
- **JWT & Refresh Token Rotation**: Short-lived access JWTs paired with SHA-256 hashed rotating `RefreshToken` records; reuse of a revoked token invalidates the subject's token family.
- **Injection & XSS Protection**: Recursive `$`/`.` operator sanitization middleware (`sanitizeInput`), Mongoose strict schema validation, and Helmet security headers.
- **CORS & Rate Limiting**: Configurable `CORS_ORIGINS` allowlist and `express-rate-limit` protecting `/api` and `/auth/*` endpoints.

## 4. Automated Testing & CI/CD
- Executed via `npm test` (`tests/app.test.js`) covering 18+ integration, concurrency, RBAC, pagination, upload, chat, payment, security, and built-SPA routing scenarios.
- Automated GitHub Actions workflow (`.github/workflows/ci-cd.yml`) validates build, migrations, and tests on every push and pull request.
