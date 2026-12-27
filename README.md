# AniResQ

A full-stack, community-driven animal rescue, veterinary consultation, pet adoption, and lost-and-found coordination platform.

[![React](https://img.shields.io/badge/React-18.3-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-5.4-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vitejs.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-Ready-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL%20%26%20Auth-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white)](https://supabase.com/)
[![TailwindCSS](https://img.shields.io/badge/TailwindCSS-3.4-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

---

## Architecture & Monorepo Structure

AniResQ is engineered as a **Turborepo monorepo** using **pnpm workspaces**, maintaining clean boundaries between presentation, API business logic, shared domain contracts, and PostgreSQL persistence:

```text
AniResQ/
├── apps/
│   ├── api/                           # FastAPI REST backend service (Python 3.10+ / Uvicorn ASGI)
│   │   ├── data/                      # Curated Virudhunagar sample clinics & first-aid stabilization guides
│   │   ├── routers/                   # Modular REST route handlers
│   │   │   ├── adoptions.py           # Adoption applications & shelter screening workflow
│   │   │   ├── animals.py             # Adoptable directory, citizen surrender & vet medical updates
│   │   │   ├── appointments.py        # Veterinary clinic directory & appointment booking engine
│   │   │   ├── audit.py               # Append-only security & administrative audit logging
│   │   │   ├── lostfound.py           # Lost & found pet board and threaded sighting replies
│   │   │   ├── notifications.py       # Targeted & bulk in-app notification inbox
│   │   │   ├── reports.py             # Community content moderation & abuse flagging
│   │   │   ├── rescues.py             # SOS emergency reporting, dispatch & immutable timelines
│   │   │   ├── settings.py            # Hot-reconfigurable system settings
│   │   │   └── users.py               # Profiles, role clearance requests, RBAC & admin registry
│   │   ├── tests/                     # Automated pytest security, contract & regression suite
│   │   ├── auth.py                    # Local JWT/JWKS verification & TTL profile cache
│   │   ├── config_validator.py        # Fail-closed production environment validator
│   │   ├── errors.py                  # Structured error mapping & HTTP exceptions
│   │   ├── logging_config.py          # Request-ID correlated JSON logging
│   │   ├── main.py                    # FastAPI initialization, CORS, security headers & middleware
│   │   ├── metrics.py                 # Prometheus-style request metrics middleware
│   │   ├── rate_limiter.py            # Tiered sliding-window rate limiter (Redis Lua + memory fallback)
│   │   ├── seed_users.py              # Secure Supabase Auth & initial admin/demo seeder
│   │   ├── sentry.py                  # Optional Sentry error observability integration
│   │   ├── supabase_config.py         # Supabase service-role client initialization
│   │   └── validators.py              # Storage URL & media validation helpers
│   │
│   └── web/                           # React 18 Single-Page Application (Vite)
│       ├── src/
│       │   ├── components/            # Radix UI primitives, Leaflet map, NotificationBell, Dashboards
│       │   ├── config/                # Supabase client initialization
│       │   ├── hooks/                 # useAuth, useGeolocation, useImageUpload, useNotifications, polling
│       │   ├── lib/                   # Axios API client, JWT interceptors, queryClient, utils
│       │   ├── pages/                 # Route views (Home, Rescue, Animals, Vets, LostFound, Admin, etc.)
│       │   ├── services/              # API abstraction layer per domain module
│       │   └── store/                 # Zustand client authentication state
│       └── vite.config.js             # Vite server & /api proxy to http://127.0.0.1:8000
│
├── packages/
│   ├── shared-types/                  # Generated OpenAPI schema, api.d.ts & shared domain enums
│   └── validation/                    # Shared Zod schemas for forms and API contracts
│
├── supabase/
│   ├── migrations/                    # Versioned PostgreSQL migrations (schema, RLS, triggers, RPCs)
│   ├── ci/                            # Disposable-DB migration & RLS verification scripts
│   └── ops/                           # Live database audit queries
│
├── scripts/                           # OpenAPI generation, link checkers & academic PDF generator
├── docs/                              # Pilot plan, privacy notes, deployment & ops runbooks
├── package.json                       # Monorepo root scripts
├── pnpm-workspace.yaml                # Workspace definition
└── turbo.json                         # Turborepo task pipeline
```

---

## Core Modules & Capabilities

### 1. Emergency Rescue Operations (SOS)
- **Distress Reporting (`/report-rescue`)**: Citizens report injured or stray animals with HTML5 GPS reverse geocoding, severity classification (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`), species tags, and photo uploads.
- **Contextual First Aid & Nearest Hospitals (`EmergencyFirstAidPanel` & `GET /api/appointments/first-aid`)**: Displays deterministic, species- and severity-aware stabilization Do's/Don'ts, safety-first guidance, and the nearest emergency veterinary hospitals sorted by pinned GPS distance both during reporting and immediately after SOS dispatch.
- **Interactive Command Map (`/rescue`)**: React-Leaflet live map displaying severity-coded pins and cluster/list views.
- **Privacy-Preserving Public Markers (`GET /api/rescues/public`)**: Obfuscates raw coordinates by rounding to 2 decimal places (~1.1 km precision) and strips reporter PII, street addresses, and photos.
- **Haversine Geofenced Responder Dispatch**: PostgreSQL `SECURITY DEFINER` RPC `get_nearby_responders` computes great-circle distance over Earth's spherical radius ($R = 6371\text{ km}$) to alert active `VOLUNTEER` and `NGO` responders within their configured service radius (5–50 km, capped by `maxBroadcastCeilingKm`).
- **Immutable Rescue Timeline (`rescue_timeline`)**: Every status transition (`PENDING` → `DISPATCHED` → `IN_PROGRESS` → `RESOLVED` / `CANCELLED`) logs a timestamped event attributed strictly to the JWT-verified actor.

### 2. Veterinary Booking Engine & Clinical Consultation Center
- **Accredited Veterinarian & Clinic Directory (`/vets`, `GET /api/appointments/vets`, `GET /api/appointments/clinics`)**: Publicly searchable directory combining verified bookable `VET` practitioners with the Virudhunagar sample hospital/clinic dataset, featuring real-time **Haversine geodesic proximity** sorting, a `24/7 Emergency Only` filter, and one-tap Call / Maps Directions actions.
- **Slot Collision Guard (`uq_vet_active_slot`)**: A PostgreSQL partial unique index on `(vet_id, appointment_date, appointment_time)` for active states (`REQUESTED`, `CONFIRMED`) prevents double-booking the same veterinarian, returning `409 Conflict` on contention.
- **Consultation Categories**: Supports `ROUTINE_CHECKUP`, `RESCUE_EMERGENCY`, `VACCINATION`, `SURGERY`, and `FOLLOW_UP`, optionally linked to an `animal_id` or `rescue_id`.
- **Clinician Workspace (`VetDashboard.jsx`)**: Accredited veterinarians see live KPI metrics (*Total Patients*, *Pending Review*, *Confirmed Slots*, *Treatments Cleared*), confirm or decline slots, and complete examinations with official diagnoses, prescriptions, and clinical notes.
- **Automated Animal Health Cascading**: Completing an appointment linked to an animal automatically updates its profile (`health_status = 'RECOVERING'`) and appends clinical assessment notes.
- **Citizen Appointment Tracking**: Citizens view booked consultations, slot statuses, diagnoses, and prescriptions directly from their dashboard.

### 3. Adoption Center & Citizen Surrender Pipeline
- **Adoption Directory (`/animals`, `/animals/:id`)**: Filterable catalog of animals (`DOG`, `CAT`, `BIRD`, `RABBIT`, `OTHER`) showing age, gender, medical status, vaccinations, neuter status, and special care needs.
- **Citizen Surrender Pipeline (`/surrender`)**: Citizens surrendering animals create records initialized in `NOT_READY` state, sequestered from public browsing until verified and claimed by shelter staff (`POST /api/animals/{id}/claim`).
- **Multi-Step Adoption Screening (`/adoption/:animalId`, `/my-applications`)**: Prospective adopters submit housing environment (`APARTMENT`, `HOUSE`, `FARM`, `OTHER`), yard access, household/children details, work schedule, and prior pet experience.
- **Optimistic Concurrency & Auto-Adoption**: Shelter/NGO reviewers update statuses (`SUBMITTED` → `UNDER_REVIEW` → `APPROVED` / `REJECTED`) using conditional state checks (`409 Conflict` on concurrent edits); `APPROVED` applications automatically transition the animal to `ADOPTED`.

### 4. Lost & Found Network
- **Community Board (`/lost-found`)**: Categorized `LOST` and `FOUND` pet alerts with last-seen coordinates, dates, breed/coat details, and photos.
- **Threaded Sighting Replies**: Authenticated community members post sightings and updates directly on active cases.
- **Anti-Scraping Contact Protection**: Reporter phone numbers and emails are redacted for unauthenticated visitors.
- **Resolution Gamification**: Citizens earn dashboard achievement cards when reported rescues or lost/found cases are resolved.

### 5. Role Clearance Workflow, Operator Registry & Notification Bar
AniResQ enforces a **6-role RBAC hierarchy**: `CITIZEN`, `VOLUNTEER`, `NGO`, `SHELTER`, `VET`, and `ADMIN`.
- **Standard Citizen Signup & Clearance Requests**: All new signups start as `CITIZEN` via the PostgreSQL `handle_new_user()` trigger. To obtain elevated clearance (`SHELTER`, `VOLUNTEER`, `NGO`, `VET`), users submit a verification request from **Profile (`/profile`)** via `POST /api/users/request-clearance` with document type, last 4 ID/license characters, and private ID document upload (`id-verification` bucket).
- **Schema-Resilient ID Minimization**: Full ID numbers are never persisted or returned (`idCardNumber: null` in all responses); only `idCardLast4` is exposed to Administrators, with automatic `42703` fallback compatibility if `id_card_last4` is not yet migrated on remote databases.
- **Admin Notification Bar (`NotificationBell` & `NotificationPanel`)**:
  - Submitting a clearance request immediately dispatches a `ROLE_REQUEST` notification to **all `ADMIN` accounts**.
  - Visible on both desktop and mobile navigation bars, polling every 10 seconds with instant cache invalidation on read actions.
  - Clicking a `ROLE_REQUEST` notification marks it as read and navigates straight to **Operator Registry (`/dashboard/users?pending=true`)**.
- **Operator Registry (`/dashboard/users`, `/admin/operator-registry`)**:
  - Auto-polls every 15 seconds, surfaces a prominent **Pending Role Clearance Requests** alert banner, supports `?pending=true` filtering, and provides 1-click **Approve (`✓`)** and **Decline (`✗`)** actions backed by transactional RPCs (`admin_update_user_role`, `admin_decline_role_request`), automatic private ID document purge upon decision, audit logging, and user notification (`ROLE_UPDATE`).

### 6. Governance, Auditability & Moderation
- **Append-Only Audit Logs (`/admin/audit-logs`, `/api/audit`)**: Immutable audit trail recording role grants/declines, account disable/enable actions, and administrative mutations.
- **Dynamic System Settings (`/dashboard/settings`, `/api/settings`)**: Hot-reconfigurable operational settings (such as `maxBroadcastCeilingKm`).
- **Content Moderation (`/admin/reports`, `/api/reports`)**: Community flagging workflow for spam, fake SOS reports, or abusive content with admin resolution controls.

---

## Visual Showcase

### 1. Interactive Emergency SOS Map & Incident Triage
![Emergency SOS Incident Map Preview](docs/assets/sos-map-preview.svg)

### 2. Shelter Operations & Adoption Screening Queue
![Shelter Operations and Intake Queue Preview](docs/assets/shelter-queue-preview.svg)

---

## Frontend Routes & Backend API Surface

| Area | Frontend Route(s) | Backend API Prefix |
| :--- | :--- | :--- |
| **Public & Landing** | `/`, `/safety`, `/privacy`, `/terms`, `/contact`, `/donate` | `/health`, `/ready`, `/metrics` |
| **Rescue Operations** | `/rescue`, `/rescue/:id`, `/report-rescue` | `/api/rescues` |
| **Veterinary Booking** | `/vets`, `/dashboard` (Vet & Citizen hubs) | `/api/appointments`, `/api/appointments/vets`, `/api/appointments/clinics`, `/api/appointments/first-aid` |
| **Animals & Adoptions** | `/animals`, `/animals/:id`, `/adoption/:animalId`, `/surrender`, `/my-applications` | `/api/animals`, `/api/adoptions` |
| **Lost & Found** | `/lost-found` | `/api/lostfound` |
| **Auth, Profile & Clearance** | `/login`, `/register`, `/profile` | `/api/users`, `/api/users/request-clearance` |
| **Notifications** | Header Bell (`Navbar` & `DashboardLayout`) | `/api/notifications` |
| **Admin Governance** | `/dashboard/users`, `/dashboard/settings`, `/admin/audit-logs`, `/admin/reports` | `/api/users`, `/api/settings`, `/api/audit`, `/api/reports` |

---

## Type Safety & OpenAPI Contract Sync

To keep FastAPI Pydantic v2 schemas synchronized with TypeScript frontend contracts:

```bash
# Export FastAPI OpenAPI spec to packages/shared-types/openapi.json
# and regenerate packages/shared-types/src/api.d.ts
pnpm run generate:openapi
```

CI checks `git diff --exit-code packages/shared-types/openapi.json packages/shared-types/src/api.d.ts` and runs `pnpm --filter @aniresq/web exec tsc --noEmit`.

---

## Prerequisites

- **Node.js**: `18.0.0+` (CI uses Node 22)
- **pnpm**: `9.0.0+`
- **Python**: `3.10+`
- **Database**: **Cloud Supabase** project (`supabase.com`) — *or* **Local Supabase** stack via Docker + Supabase CLI (`supabase start`)

> **Note on Plain PostgreSQL vs. Supabase:** The application communicates with Supabase PostgREST, GoTrue Auth, and Storage HTTP APIs and uses `auth`/`storage` schemas. For local database development, use `supabase start` (Docker) rather than standalone PostgreSQL. Standalone PostgreSQL is used only for CI migration/RLS checks via `supabase/ci/run_db_checks.sh`.

---

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/Judson1214/AniResQ.git
cd AniResQ
```

### 2. Supabase Database & Storage Setup

1. Create a project on [supabase.com](https://supabase.com) (or run `supabase start` locally).
2. In the **Supabase SQL Editor**, apply all migration scripts in chronological order from [`supabase/migrations/`](./supabase/migrations), starting with:
   - `20261031000000_init_aniresq_schema.sql` (base tables, enums, triggers, RLS, `uploads` bucket)
   - Security, RBAC, audit, ID verification, settings, content moderation, and `20261130183000_create_veterinary_appointments.sql` (veterinary booking table, slot collision index, and RLS)
3. Configure the database setting for the avatar validation trigger:
   ```sql
   ALTER DATABASE postgres SET app.settings.supabase_url = 'https://<your-project-id>.supabase.co';
   ```
4. Verify in **Storage** that the `uploads` (public read, 10 MB, image MIME limits) and `id-verification` (private bucket) buckets are provisioned.
5. Copy **Project URL**, **anon public key**, and **service_role secret key** from **Project Settings → API**.

### 3. Environment Configuration

#### Backend (`apps/api/.env`)
```bash
cp apps/api/.env.example apps/api/.env
```
```env
SUPABASE_URL=https://<your-project-id>.supabase.co
SUPABASE_SERVICE_ROLE_KEY=<your-service-role-secret-key>
SUPABASE_JWT_SECRET=<your-jwt-secret>
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
TRUST_PROXY_HEADERS=false
RATE_LIMIT_PER_MINUTE=120
```

> [!CAUTION]
> `SUPABASE_SERVICE_ROLE_KEY` bypasses Row Level Security. Never expose it in client code or commit `.env` files.

#### Frontend (`apps/web/.env`)
```bash
cp apps/web/.env.example apps/web/.env
```
```env
VITE_SUPABASE_URL=https://<your-project-id>.supabase.co
VITE_SUPABASE_ANON_KEY=<your-anon-public-key>
```

### 4. Run Backend (`apps/api`)

```bash
cd apps/api
python -m venv venv

# Activate venv (Windows PowerShell):
venv\Scripts\Activate.ps1
# Or Linux/macOS:
# source venv/bin/activate

pip install -r requirements.txt

# Optional: Seed initial admin & demo accounts
python seed_users.py --admin-password "YourSecureAdminPassword123!"

# Start FastAPI ASGI server
uvicorn main:app --reload --port 8000
```

Interactive Swagger API docs: **`http://127.0.0.1:8000/docs`**

### 5. Run Frontend (`apps/web`)

From the repository root:

```bash
pnpm install
pnpm --filter @aniresq/web dev
```

Application URL: **`http://localhost:5173`** *(Vite proxies `/api/*` requests to `http://127.0.0.1:8000`)*.

### 6. Optional: Share Publicly via ngrok

```bash
ngrok config add-authtoken <YOUR_NGROK_AUTHTOKEN>
ngrok http 5173
```
*(Vite dev server in `apps/web/vite.config.js` is configured with `host: true` and `allowedHosts: true` for LAN and ngrok testing.)*

---

## Running Tests & Quality Checks

### Backend (`pytest` & `ruff`)
```powershell
# Windows PowerShell
$env:PYTHONPATH="apps/api"; apps\api\venv\Scripts\pytest apps/api/tests/

# Linting
apps\api\venv\Scripts\ruff check apps/api --config apps/api/ruff.toml
```

### Frontend (`vitest`, `eslint`, `tsc`, `vite build`)
```bash
pnpm --filter @aniresq/web test
pnpm --filter @aniresq/web lint
pnpm --filter @aniresq/web exec tsc --noEmit
pnpm --filter @aniresq/web build
```

### Disposable Database CI Checks
```bash
DATABASE_URL=postgres://postgres:postgres@localhost:5432/aniresq_ci bash supabase/ci/run_db_checks.sh
```

---

## Rate Limiting & Security Hardening

- **Sliding-Window Rate Limiter (`apps/api/rate_limiter.py`)**: Uses an atomic Redis Sorted Set (`ZSET`) Lua script when `REDIS_URL` is configured, with automatic per-process in-memory sliding-window fallback (fail-closed for sensitive mutations, fail-open for reads).
- **Tiered Limits**:
  - `POST /api/animals/surrender`: `10 req/min`
  - `POST /api/users/request-clearance` & `DELETE /api/users/request-clearance`: `10 req/min` per user
  - `POST /api/rescues` & `POST /api/lostfound`: `15 req/min`
  - General mutations (`POST`, `PATCH`, `DELETE`): `40 req/min`
  - Read queries: `120 req/min` (configurable via `RATE_LIMIT_PER_MINUTE`)
- **Security Controls**: Local JWT/JWKS verification with 10s clock-skew leeway, database triggers (`handle_new_user`, `protect_user_fields_update`, `protect_rescue_update`), RLS across all tables, PII redaction, CORS origin allowlisting, and 10 MB request/upload caps.

---

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE).
