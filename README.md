# AI Smart Home Assistant

Production-oriented smart-home prototype with a React frontend and FastAPI backend. Phase 2 adds PostgreSQL-ready SQLAlchemy entities, Alembic migrations, and idempotent simulator seed data.

## Tech stack

- Frontend: React, Vite, TypeScript, Tailwind CSS, React Router, Axios, Lucide
- Backend: Python, FastAPI, Pydantic Settings, SQLAlchemy, PostgreSQL-ready configuration

## Prerequisites

- Node.js 20.19+ (or 22.12+)
- Python 3.11+
- PostgreSQL 16+ (required from Phase 2)

## Setup

1. Copy `.env.example` to `.env` and set non-placeholder secrets.
2. In one terminal, prepare and start the backend:

   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   uvicorn app.main:app --reload --port 8000
   ```

3. In another terminal, prepare and start the frontend:

   ```powershell
   cd frontend
   npm install
   npm run dev
   ```

Open `http://localhost:5173`. The shell calls `GET http://localhost:8000/api/v1/health` through its configured development proxy.

For temporary local demos, set `TEMPORARY_STORAGE=true` in the root `.env`. The backend then uses an in-memory SQLite store and automatically seeds the sample home on startup; all changes reset when the backend stops. Set it to `false` to use `DATABASE_URL` (PostgreSQL or file-backed SQLite).

## Database setup (Phase 2)

Create a local PostgreSQL database that matches `DATABASE_URL` in `.env`, then run the migration and seed commands from `backend`:

```powershell
alembic upgrade head
python -m app.scripts.seed
```

The seed command is idempotent. It creates one development home with Living Room, Bedroom, Kitchen, and Bathroom plus virtual lights, fans, an AC, sensors, and a smart plug. Its placeholder account cannot be used for authentication; secure registration and password hashing are introduced with the authentication phase.

## Available now

- `GET /api/v1/health` returns the API health and configured device provider.
- The frontend shell displays the live API connection state and has route placeholders for the product areas.
- Alembic migration `20260811_0001` creates `users`, `rooms`, `devices`, `device_states`, and `activity_logs`.

## Device provider architecture

`DeviceService` is the single application boundary for device state. It calls the configured `DeviceProvider`, persists only provider-confirmed snapshots, and records activity. Phase 3 supplies `SimulatorDeviceProvider`; the frontend, future AI tools, routes, and core service do not need to know whether the active provider is a simulator, MQTT, or Matter.

The selected provider comes from `DEVICE_PROVIDER` (currently `simulator`). MQTT and Matter intentionally fail closed until their adapters are implemented.

## Planned architecture

The backend will keep route handlers thin. Future device actions flow through `routes → services → repositories → providers`; AI requests will use a dedicated, allow-listed tool registry and will never receive database, filesystem, OS, or provider access.

Phase 2 adds PostgreSQL models and Alembic migrations. See the Phase 0 architectural plan supplied in the project discussion for the staged implementation roadmap.
