# Disaster Safety App

A disaster intelligence, safe-location assessment, evacuation routing, and offline mesh communication platform combining a **FastAPI + PostgreSQL/PostGIS** backend with a **React 19 + TypeScript + Vite + MapLibre GL JS** web frontend and a **Capacitor 8 Android** mobile app featuring **BLE + Wi-Fi Direct** offline mesh chat.

> **Safety Notice:** This application is a decision-support tool that supplements official emergency guidance. Always prioritize live directives from the National Disaster Management Authority (NDMA), State Disaster Management Authorities (SDMA), and local emergency services.

---

## Technology Stack

- **Backend:** Python 3.13, FastAPI, SQLAlchemy 2.0, GeoAlchemy2, Shapely, Alembic, Pydantic Settings, Gunicorn / Uvicorn
- **Database:** PostgreSQL 15+/16 + PostGIS 3.x
- **Frontend Web:** React 19, TypeScript, Vite 6, MapLibre GL JS 5
- **Mobile (Android):** Capacitor 8 (`@capacitor/core`, `@capacitor/android`) with native Kotlin/Java plugins for BLE & Wi-Fi Direct mesh networking
- **Deployment:** Docker / Docker Compose (`Dockerfile`, `docker-compose.yml`) for the combined web app and API; Vercel (`pyproject.toml` -> `backend/app/main.py` for API; `frontend/` for Vite static build)

---

## Project Structure

```text
disaster-safety-app/
├── backend/
│   ├── alembic/                  # Database migrations
│   ├── app/
│   │   ├── api/v1/               # FastAPI route modules
│   │   ├── database/             # SQLAlchemy engine, session, PostGIS helpers
│   │   ├── models/               # ORM models and enums
│   │   ├── schemas/              # Pydantic request/response schemas
│   │   ├── services/             # Disaster ingestion, hazard assessment, routing, alerts
│   │   │   └── hybrid_safe_location/  # Satellite + OSM safe-location pipeline
│   │   ├── config.py             # Centralized Pydantic Settings
│   │   ├── logging_config.py     # Structured logging
│   │   ├── main.py               # FastAPI application entrypoint
│   │   └── middleware.py         # Security headers & rate limiting
│   ├── tests/                    # Backend pytest suite
│   ├── .env.example              # Local development env template
│   ├── .env.production.example   # Production env template
│   ├── alembic.ini
│   ├── gunicorn_conf.py
│   └── requirements.txt
├── frontend/
│   ├── android/                  # Capacitor Android project + native BLE/Wi-Fi Direct mesh
│   ├── src/
│   │   ├── api/                  # Typed HTTP clients for backend API
│   │   ├── components/map/       # Map panels and modals
│   │   ├── config/               # MapLibre style/attribution config
│   │   ├── data/                 # Bundled fallback safe-location datasets
│   │   ├── hooks/                # React hooks (useMeshChat)
│   │   ├── screens/              # MapScreen, LocationScreen, ChatScreen, MobileChatScreen
│   │   ├── services/             # BLE chat bridge, browser geolocation, notifications
│   │   ├── utils/                # Formatting & flood-flow helpers
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── .env.example              # Vite local env template
│   ├── .env.production.example   # Vite production env template
│   ├── capacitor.config.ts
│   ├── package.json
│   └── vite.config.ts
├── docs/                         # Architecture, database, API, and mesh chat docs
├── Dockerfile                    # Combined frontend + API container image
├── .dockerignore
├── docker-compose.yml            # Local/production PostGIS + FastAPI stack
└── pyproject.toml                # Python metadata & Vercel entrypoint config
```

---

## Installation & Environment Setup

### 1. Backend Setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Update `backend/.env` with your PostgreSQL/PostGIS credentials (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`). Ensure the `postgis` extension is enabled on the target database:

```sql
CREATE EXTENSION IF NOT EXISTS postgis;
```

Run database migrations:

```powershell
cd backend
python -m alembic upgrade head
```

### 2. Frontend Setup

```powershell
cd frontend
npm install
Copy-Item .env.example .env
```

---

## Development Commands

### Run Backend (FastAPI)

```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Run Frontend (Vite Dev Server)

`vite.config.ts` proxies `/api` and `/health` to `http://127.0.0.1:8000` during local development.

```powershell
cd frontend
npm run dev
```

### Run Backend Tests

```powershell
cd backend
python -m pytest tests -q
```

### Build Frontend & Sync Android (Capacitor)

```powershell
cd frontend
npm run build
npx cap sync android
```

### Run with Docker Compose

Set `DB_PASSWORD` in a root `.env` file before starting the services. Compose uses it for both PostgreSQL and the API; it is required to avoid running with a default password.

```powershell
docker compose up -d --build
```

The combined image serves the web app and API on port `8000`. To build it separately:

```powershell
docker build -t disaster-safety-app .
```

---

## Documentation

- [Architecture Overview](docs/architecture.md)
- [Database Schema & Relationships](docs/database.md)
- [API Reference](docs/api.md)
- [Offline Mesh Chat](docs/offline-mesh-chat.md)
