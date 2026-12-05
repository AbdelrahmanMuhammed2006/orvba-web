# ORVBA Technical Report

The full, evidence-based technical report is maintained in:

- Editable Markdown: [`ORVBA_Project_Report.md`](ORVBA_Project_Report.md)
- PDF report: [`ORVBA_Project_Report.pdf`](ORVBA_Project_Report.pdf)
- Editable Draw.io diagrams and PNG exports: [`diagrams/`](diagrams/)

## Verified snapshot — 2026-12-05

- Production URL: [https://orvba-web.onrender.com](https://orvba-web.onrender.com).
- `/api/health` and `/api/v1/health` returned HTTP 200 and reported `database: connected`. The checks establish connectivity at that time, not complete role-flow acceptance or database inventory.
- A current read-only recheck again returned HTTP 200 from both health endpoints and the OpenAPI endpoint; the live OpenAPI document still advertises `/api/v1` as its server base.
- The source contains 11 Mongoose models, 60 versioned Express route registrations, 23 declared schema indexes, and an OpenAPI inventory covering the routes plus health/documentation paths. Eleven default `_id` indexes make 34 total indexes the schema-level expectation for 11 collections; live Atlas counts were not directly queried.
- OpenAPI field-level request/response schemas and error examples remain partial. The corrected production/local server list in the checked-in source is not deployed; a release is required to change the live `/api/v1/openapi.json`.
- `npm run build` passes. The 7 runtime/config, 2 OpenAPI contract, and 2 security tests pass locally. The 20 MongoDB-backed integration scenarios cannot run on this machine because MongoDB is unavailable at `127.0.0.1:27017`.
- Targeted upgrades to Nodemailer and React Router plus a patched `ws` override reduced `npm audit` findings to zero across production and development dependencies.
- GitHub Actions status for the current uncommitted changes could not be verified using the available GitHub CLI access.
- The local Render blueprint now describes a Docker service and private runtime secrets. Dashboard settings were not inspected; the blueprint change is not deployed.

## Scope and known gaps

The application has user, mechanic, and administrator portals, REST endpoints, realtime messaging/events, broadcast dispatch, uploads, invoice/payment-state records, and background jobs. Passwords are hashed; account password values, MongoDB URIs, and JWT secrets are deliberately excluded from tracked files and documentation.

No independent WCAG audit, security penetration test, production workflow test with accounts, live database inventory query, durable upload-store validation, SMTP verification, or payment processor integration was performed. The screenshots are static interface evidence, not proof of responsive or accessible acceptance. The API route list is complete, but some request/response schemas remain generic. See the full report's requirements matrix for unresolved compliance work.

Rebuild the PDF after editing its Markdown source:

```powershell
python .\docs\build_report.py
```

The builder creates `docs/ORVBA_Project_Report.pdf` and copies the same bytes to the project root as `ORVBA_Project_Report.pdf`.
