# API Reference

All API routes are defined in `backend/app/api/v1/` and mounted on the FastAPI app in `backend/app/main.py`.

## Health & Diagnostics (`health.py`)
- `GET /health`: Lightweight liveness probe (no database queries).
- `GET /health/ready`: Readiness probe verifying PostgreSQL + PostGIS connectivity.
- `GET /health/database`: Database and PostGIS version diagnostics.
- `GET /health/detailed`: Comprehensive check covering DB, sync logs, OSRM, and notifications.

## Location (`location.py`)
- `POST /api/v1/location/validate`: Validates and normalizes user coordinates into GeoJSON Point format.

## Disasters & Ingestion (`disasters.py`, `ingestion.py`)
- `GET /api/v1/disasters/nearby`: Queries active disasters near a coordinate within a radius.
- `GET /api/v1/disasters/active`: Lists currently active disasters.
- `GET /api/v1/disasters/all`: Lists stored disaster records with filtering.
- `GET /api/v1/disasters/sync-status`: Returns freshness and sync status per disaster feed.
- `POST /api/v1/ingestion/earthquakes/sync`: Triggers NCS earthquake ingestion.
- `POST /api/v1/ingestion/floods/sync`: Triggers CWC, IMD, and SACHET flood ingestion.
- `POST /api/v1/ingestion/cyclones/sync`: Triggers IMD, INCOIS, and SACHET cyclone ingestion.

## Hazard Assessments (`earthquake_assessment.py`, `flood_assessment.py`, `cyclone_assessment.py`)
- `GET /api/v1/earthquake/assessment`: Earthquake hazard assessment for a location.
- `GET /api/v1/flood/assessment`: Flood hazard assessment for a location (including terrain/DEM factors when available).
- `GET /api/v1/cyclone/assessment`: Cyclone hazard assessment and coastline proximity analysis.

## Safe Locations & Recommendations (`safe_locations.py`, `hybrid_safe_locations.py`, `recommendations.py`)
- `GET /api/v1/safe-locations/nearby`: Finds nearby shelters, hospitals, and safe zones.
- `GET /api/v1/safe-locations/all`: Lists safe locations.
- `GET /api/v1/safe-locations/{location_id}`: Retrieves details for a specific safe location.
- `POST /api/v1/safe-locations/sync`: Syncs safe locations from OSM and NCRMP sources.
- `GET /api/v1/safe-locations/discover` / `POST /api/v1/safe-locations/discover`: Hybrid satellite + OSM safe-location discovery.
- `POST /api/v1/recommendations/assess`: Evaluates safe-location suitability for a given crisis.
- `POST /api/v1/recommendations/unified`: Generates unified disaster recommendations and safety guidance.

## Evacuation Routing (`routes.py`)
- `POST /api/v1/routes/calculate`: Computes OSRM driving routes to candidate safe locations and scores route hazard exposure.

## Alerts & Notifications (`alerts.py`, `notifications.py`)
- `GET /api/v1/alerts/nearby`: Returns active alerts near a location.
- `POST /api/v1/alerts/sync`: Synchronizes alerts across disaster feeds and dispatches notifications.
- `POST /api/v1/notifications/devices/register`: Registers a device alert profile.
- `DELETE /api/v1/notifications/devices/{device_id}`: Unregisters a device.
- `GET /api/v1/notifications/preferences` / `PUT /api/v1/notifications/preferences`: Reads or updates device alert preferences.
- `GET /api/v1/notifications/history`: Lists notification history for a device.
- `PATCH /api/v1/notifications/history/{notification_id}/read`: Marks a notification as read.
