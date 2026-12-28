# Architecture Overview

## System Components

```text
+-----------------------------------+        HTTPS / JSON        +-----------------------------------+
|      Frontend Web / Android       | -------------------------> |         FastAPI Backend           |
|  React 19 + Vite + MapLibre GL JS |                            |  app.main:app (Uvicorn/Gunicorn)  |
|  Capacitor 8 (Android WebView)    |                            |  SecurityHeaders + RateLimiter    |
+-----------------+-----------------+                            +--------+---------------+----------+
                  |                                                       |               |
                  | Capacitor Bridge                                      | SQLAlchemy    | HTTP/OSRM/
                  v                                                       v               | Overpass
+-----------------------------------+                            +----------------+       v
|   Android Native Mesh Layer       |                            | PostgreSQL 16  |   External Feeds
|  BLE GATT + Wi-Fi Direct + E2EE   |                            | + PostGIS 3.x  |   (NCS, IMD, CWC,
+-----------------------------------+                            +----------------+    INCOIS, SACHET)
```

## Backend Responsibilities (`backend/app/`)

- **Entrypoint & Middleware (`main.py`, `middleware.py`, `config.py`):**
  - Initializes structured logging, CORS, `SecurityHeadersMiddleware`, and `RateLimitMiddleware`.
  - Manages FastAPI `lifespan` startup/shutdown for background alert monitoring and real-time disaster synchronization.
  - Adds `backend/` to `sys.path` in `main.py` so root-level runners (such as Vercel via `pyproject.toml`) can import `backend/app/main.py` cleanly.
- **API Routers (`api/v1/`):** Thin HTTP layer handling validation, dependency injection (`get_db`), and delegating to services.
- **Disaster Ingestion & Sync (`services/*_ingestion.py`, `disaster_realtime_sync.py`):**
  - **Earthquakes:** NCS feed ingestion (`earthquake_ingestion.py`).
  - **Floods:** CWC, IMD, and NDMA SACHET ingestion (`flood_cwc.py`, `flood_imd.py`, `flood_sachet.py`, `flood_ingestion.py`).
  - **Cyclones:** IMD, INCOIS, and NDMA SACHET ingestion (`cyclone_imd.py`, `cyclone_incois.py`, `cyclone_sachet.py`, `cyclone_ingestion.py`).
  - **Freshness-aware sync:** `disaster_realtime_sync.py` coordinates background polling intervals and avoids redundant fetches.
- **Hazard & Safe-Location Assessment (`services/`):**
  - Hazard assessments: `earthquake_assessment.py`, `flood_assessment.py`, `cyclone_assessment.py`, `terrain_analysis.py`, `dem_elevation.py`.
  - Safe locations & hospitals: `safe_location.py`, `safe_location_osm.py`, `safe_location_ncrmp.py`, `recommendation_engine.py`, `unified_recommendation.py`, and `hybrid_safe_location/` (optional ML segmentation + OSM cross-validation).
- **Routing & Alerts (`services/evacuation_routing.py`, `services/alert_service.py`):**
  - OSRM driving route calculation with hazard intersection scoring.
  - Alert classification, device profile preferences, and Expo push notification dispatch.

## Frontend Responsibilities (`frontend/src/`)

- **App Shell (`App.tsx`):** Detects web vs. Capacitor native (`Capacitor.isNativePlatform()`), monitors `/health`, and switches between `MapScreen`, `LocationScreen`, and `ChatScreen` / `MobileChatScreen`.
- **API Layer (`api/`):** Typed `fetch` wrappers (`client.ts` reading `VITE_API_BASE_URL`) for disasters, safe locations, recommendations, routes, alerts, and location validation.
- **Map & Safety UI (`screens/MapScreen.tsx`, `components/map/`):** Interactive MapLibre map displaying active disasters, safe locations/hospitals, evacuation routes, unified recommendations, and alert center modals.
- **Offline Mesh Chat (`hooks/useMeshChat.ts`, `services/bleChatService.ts`, `screens/ChatScreen.tsx`, `screens/MobileChatScreen.tsx`):** Unified hook managing BLE/Wi-Fi Direct peer discovery, encrypted direct messaging, SOS broadcasts, and delivery state.
