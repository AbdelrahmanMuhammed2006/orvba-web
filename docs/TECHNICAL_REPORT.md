# ORVBA Technical Report

The final report's editable source and generated outputs are:

- Editable report: [`ORVBA_Project_Report.md`](ORVBA_Project_Report.md)
- PDF report: [`ORVBA_Project_Report.pdf`](ORVBA_Project_Report.pdf)
- Printable folder cover: [`Folder_Cover_Sheet.pdf`](Folder_Cover_Sheet.pdf)
- Editable diagrams and PNG exports: [`diagrams/`](diagrams/)
- Synthetic, local-only sample dataset: [`../database/orvba_web_database.json`](../database/orvba_web_database.json)

## Verified implementation and deployment snapshot — 6 December 2026

- Production URL: [https://orvba-web.onrender.com](https://orvba-web.onrender.com).
- `/api/health`, `/api/v1/health`, and `/api/v1/openapi.json` returned HTTP 200 on 6 December 2026. Both health responses reported `database: connected`; the OpenAPI server list included production HTTPS and local development URLs.
- The production admin, owner, and mechanic test logins returned HTTP 200 through their role-specific routes. Authenticated admin overview, owner request-list, and mechanic request-list reads also returned HTTP 200. The overview reported 3 users, 4 mechanics, 6 requests, and 2 feedback records; the tested owner and mechanic each had 2 requests. Admin records showed mechanics 1, 2, and 4 as `Allowed` and mechanic 3 as `Pending`. Refresh tokens were logged out after the checks. These are point-in-time, read-only smoke checks, not complete workflow acceptance or uptime guarantees.
- The source contains 11 Mongoose models. `schema.indexes()` reports 23 schema indexes; adding the default `_id` index for each of the 11 collections gives 34 expected indexes if all collections and indexes exist. The production Atlas inventory was not queried.
- The OpenAPI document inventories versioned route registrations and the health/documentation paths; several request/response field schemas remain generic.
- `npm run build` passed in the current workspace.
- The automated suite has 20 MongoDB-backed integration scenarios and 15 passing non-database tests for configuration, API inventory, security, and sample data. The local MongoDB endpoint `127.0.0.1:27017` was unavailable during the check, so the integration scenarios were skipped; their behavior remains unverified here.
- The sample database fixture has synthetic data for all 11 collections, and the sample importer is restricted to the empty local `orvba_web_local` database. It contains no production records or usable login credentials.
- Render/Docker/CI configuration exists in source. Render dashboard values, current CI run status, Atlas live index counts, durable file storage, SMTP, and payment-provider settlement were not independently verified.

## Scope and known gaps

The application implements owner, mechanic, and administrator portals; versioned REST endpoints; refresh-token rotation; real-time events/chat; broadcast and direct requests; request status transitions; local-disk uploads; invoice/payment-state records; background jobs; and admin reporting. Password hashes, MongoDB URIs, JWT secrets, and production passwords are excluded from tracked documentation and the submission archive.

No independent WCAG audit, security penetration test, mutation-based production workflow test, live database inventory query, durable upload-store validation, SMTP delivery test, or payment-processor integration test was performed. Fresh 1440x1000 captures of the live landing page, owner login, Swagger UI, and health response are included. The remaining earlier workflow images have no preserved capture timestamps or viewport metadata and are illustrative rather than proof of current production behavior. The API route list is complete, but some request/response schemas remain generic.

## Rebuild and package

From the repository root, regenerate the PDF and printable cover with:

```powershell
python -m pip install -r .\docs\requirements-report.txt
python .\docs\build_report.py
```

The build script uses the single `TEAM_ID` and `STUDENTS` configuration block at its top for report and folder-cover identities. From the repository root, prepare the ZIP with:

```powershell
python .\docs\package_submission.py
```

The package builder validates the report/cover files, includes the synthetic data fixture, and excludes `.env`, `.git`, dependencies, build output, private database exports, and uploaded files.
