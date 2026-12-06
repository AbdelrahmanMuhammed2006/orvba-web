# ORVBA — On Road Vehicle Breakdown Assistance Platform

**University:** Faculty of Computers & Information Systems — Egyptian Chinese University  
**Course:** Level 3 Web Programming Capstone Project (`2026 / 2027`)  
**Team ID:** `39`  
**Supervised By:** Dr. Sherif & Dr. Asmaa  
**Defense Date:** 7 December 2026  

- **Live Web Application:** https://orvba-web.onrender.com
- **Interactive API Docs (Swagger UI):** https://orvba-web.onrender.com/api/v1/docs
- **GitHub Repository:** https://github.com/AbdelrahmanMuhammed2006/orvba-web

---

## Team 39 Roster & Contributions

| Full Name | Student ID | Assigned Role & Key Deliverables |
| :--- | :--- | :--- |
| **Abdelrahman Mohamed** | `692400609` | **Team Lead, System Architect & Back-End / Real-Time API Engineer** — Full-stack architecture, versioned REST APIs (`/api/v1`), JWT + refresh token rotation, RBAC middleware, Socket.IO real-time dispatch & live chat, atomic first-accept-wins claiming, and Render/MongoDB Atlas deployment. |
| **Yasmeen Ismail** | `692400072` | **Database Designer, Back-End Services & API Documentation Engineer** — Chen ERD & 11 MongoDB/Mongoose collections, schema validation, 23 compound/unique/TTL indexes, migration & seeding scripts, OpenAPI/Swagger specification, and automated test suites. |
| **Youssef Mahmoud Kamal** | `692400642` | **Front-End Lead & User / Mechanic Portals Developer** — React 18 SPA, protected client routing, isolated multi-role session state (`RoleSessionContext`), Vehicle Owner Portal, Mechanic Dispatch Portal, and responsive UI styling. |
| **Mohamed Ahmed Ali** | `692400656` | **Admin Dashboard, System Analysis & Technical Documentation Engineer** — Administrator Control Center (Chart.js visualizations, KPI telemetry, mechanic approval workflow, service category management), Master System Flowchart, UI/UX verification, and technical report compilation. |

---

## Demo Accounts & Login Credentials

Use the following pre-seeded accounts to test all three role-isolated portals on the live deployment or local instance:

| Portal / Role | Portal Route | Login Identifier | Password | Account Status / Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Administrator** | `/admin` | `admin` | `Admin@12345678` | Full admin analytics, mechanic vetting & system oversight |
| **Vehicle Owner** | `/user` | `user1@orvba.com` | `User@123456789` | Also `user2@orvba.com`, `user3@orvba.com` |
| **Mechanic (Approved)** | `/mechanic` | `mech1@orvba.com` | `Mech@123456789` | Also `mech2@orvba.com`, `mech4@orvba.com` |
| **Mechanic (Pending)** | `/mechanic` | `mech3@orvba.com` | `Mech@123456789` | Demonstrates Admin `Pending -> Allowed` approval workflow |

---

## Local Setup & Execution

1. **Install dependencies:**
   ```bash
   npm install