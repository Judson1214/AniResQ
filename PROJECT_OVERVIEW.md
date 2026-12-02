# AniResQ - Project Overview & Architecture

## 1. Introduction
AniResQ is a full-stack, community-driven animal welfare platform designed to streamline emergency rescue operations, coordinate veterinary consultations, facilitate pet adoptions, and manage lost-and-found pet reports. By bridging the gap between citizens, NGOs, volunteers, shelters, veterinarians, and system administrators, AniResQ provides a unified, end-to-end ecosystem for animal rescue, treatment, and care.

---

## 2. Core Modules & Workflows

### 2.1 Rescue Operations (SOS)
- **Reporting**: Citizens can report animals in distress with real-time GPS geolocation reverse geocoding, severity classifications (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`), and photo uploads.
- **Interactive Map**: Responders view emergency requests on an interactive Leaflet live map with color-coded severity markers. Public endpoints obfuscate coordinates (~1.1 km precision) to preserve privacy.
- **Geofenced Dispatch**: Shelters, NGOs, and administrators assign responders and volunteers to active rescues, while a PostgreSQL Haversine RPC (`get_nearby_responders`) automatically alerts active responders within range.
- **Timeline Tracking**: Every status transition (`PENDING`, `DISPATCHED`, `IN_PROGRESS`, `RESOLVED`, `CANCELLED`) creates an immutable, chronological timeline event attributing the action to the authenticated user.
- **Integrity Enforcement**: Database triggers (`protect_rescue_update`) block non-staff reporters from altering assigned responders or forcing arbitrary statuses.

### 2.2 Veterinary Booking Engine & Clinical Consultation Center
- **Veterinarian Directory (`/vets`)**: Publicly searchable directory of accredited `VET` practitioners sorted by Haversine geodesic distance when GPS coordinates are provided.
- **Collision-Guarded Scheduling**: Citizens and rescuers book consultations (`ROUTINE_CHECKUP`, `RESCUE_EMERGENCY`, `VACCINATION`, `SURGERY`, `FOLLOW_UP`). Database partial unique index `uq_vet_active_slot` prevents double-booking active slots (`409 Conflict`).
- **Clinician Dashboard (`VetDashboard.jsx`)**: Vets manage pending and confirmed consultations, record clinical diagnoses and prescriptions, and complete visits—automatically updating linked animal profiles (`health_status = 'RECOVERING'`).

### 2.3 Adoption Center & Surrender Pipeline
- **Listings Directory**: Verified shelters and NGOs post animals available for adoption, including species, breed, medical history, vaccination records, neuter status, and special needs.
- **Citizen Surrender Pipeline**: Citizens can surrender animals into the platform; records start in `NOT_READY` status pending shelter intake review and atomic claim (`POST /api/animals/{id}/claim`).
- **Application Process & Screening**: Prospective pet parents submit multi-step adoption applications. Shelter staff and admins screen applications (`SUBMITTED`, `UNDER_REVIEW`, `APPROVED`, `REJECTED`); approvals automatically update the animal status to `ADOPTED`.

### 2.4 Lost & Found Network
- **Community Board**: Users report lost pets or found animals with last-seen locations, physical descriptions, and masked contact info (redacted from unauthenticated visitors).
- **Interactive Threads & Gamification**: Community members post sighting replies, and citizens receive milestone achievements when cases are resolved.

### 2.5 Role Clearance, Operator Registry & Real-Time Notifications
- **Clearance Requests (`/profile`, `POST /api/users/request-clearance`)**: Citizens requesting `SHELTER`, `VOLUNTEER`, `NGO`, or `VET` access submit ID type, last-4 digits, and private document verification (`id-verification` bucket). Schema-resilient fallbacks ensure compatibility even if `id_card_last4` is pending migration on remote databases.
- **Admin Notification Bar (`NotificationBell` & `NotificationPanel`)**: Immediately notifies all `ADMIN` users (`ROLE_REQUEST`) across mobile and desktop headers. Clicking a role-request notification marks it read and navigates directly to `/dashboard/users?pending=true`.
- **Operator Registry (`/dashboard/users`)**: Auto-polling admin console highlighting pending clearance requests with 1-click approve (`PATCH /api/users/{uid}/role`) and decline (`POST /api/users/{uid}/role-request/decline`) actions, automatic ID document purge, audit logging, and user notification (`ROLE_UPDATE`).

### 2.6 Governance, Moderation & System Settings
- **Append-Only Audit Logs (`/admin/audit-logs`)**: Tracks security-critical mutations (`ROLE_CHANGE`, `ROLE_REQUEST_DECLINED`, `CLEARANCE_REQUESTED`, account enable/disable).
- **Content Moderation (`/admin/reports`) & Dynamic Settings (`/dashboard/settings`)**: Community content flagging and hot-reconfigurable operational limits.

---

## 3. Architecture & Monorepo Structure

AniResQ is organized as a Turborepo monorepo with pnpm workspaces:

```text
AniResQ/
├── apps/
│   ├── api/                       # FastAPI REST backend service (Python 3.10+)
│   │   ├── routers/               # rescues, users, animals, adoptions, lostfound, appointments, notifications, audit, settings, reports
│   │   ├── tests/                 # Automated pytest security, contract & regression suite
│   │   ├── auth.py                # Local JWT/JWKS authentication & RBAC dependencies
│   │   ├── main.py                # FastAPI app initialization, CORS, security headers & middleware
│   │   ├── rate_limiter.py        # Sliding-window rate limiter (Redis Lua + memory fallback)
│   │   ├── seed_users.py          # Secure Supabase Auth & user profile seeder
│   │   └── supabase_config.py     # Supabase client initialization (service-role)
│   │
│   └── web/                       # React 18 single-page application (Vite)
│       ├── src/
│       │   ├── components/        # Reusable UI, dashboards, notifications & layout components
│       │   ├── hooks/             # useAuth, useGeolocation, useImageUpload, useNotifications, polling
│       │   ├── pages/             # Route views (Home, Rescue, Animals, Vets, LostFound, OperatorRegistry, etc.)
│       │   ├── services/          # API abstraction layer
│       │   └── store/             # Zustand client-side application state
│       └── vite.config.js
│
├── packages/
│   ├── shared-types/              # Shared TypeScript definitions, OpenAPI spec & enums
│   └── validation/                # Centralized Zod schemas for forms and API contracts
│
└── supabase/
    └── migrations/                # Versioned PostgreSQL migrations (including 20261130183000_create_veterinary_appointments.sql)
```

---

## 4. Technology Stack

- **Frontend (`apps/web`)**: React 18, Vite, Tailwind CSS, Radix UI, TanStack React Query v5, Zustand, React Hook Form + Zod, Leaflet / React-Leaflet, Lucide React.
- **Backend (`apps/api`)**: FastAPI (Python 3.10+), Pydantic v2, Supabase Python SDK, Uvicorn ASGI, Redis (optional distributed rate limiting), Pytest + HTTPX.
- **Database, Auth & Storage (`Supabase`)**: PostgreSQL 15 with native ENUMs, triggers, RLS policies, GoTrue JWT/JWKS authentication, and scoped Storage buckets (`uploads` and private `id-verification`).

---

## 5. Development & Verification Commands

```bash
# Export OpenAPI & regenerate TypeScript types
pnpm run generate:openapi

# Run backend pytest suite
$env:PYTHONPATH="apps/api"; apps\api\venv\Scripts\pytest apps/api/tests/

# Run backend linter
apps\api\venv\Scripts\ruff check apps/api --config apps/api/ruff.toml

# Run frontend tests, linting, typecheck & build
pnpm --filter @aniresq/web test
pnpm --filter @aniresq/web lint
pnpm --filter @aniresq/web exec tsc --noEmit
pnpm --filter @aniresq/web build
```
