# Database Schema & Relationships

The backend uses **PostgreSQL with PostGIS** (`postgresql+psycopg`), managed via **SQLAlchemy 2.0**, **GeoAlchemy2**, and **Alembic** migrations in `backend/alembic/versions/`.

## Core Tables

### 1. Data Provenance & Disasters (`backend/app/models/core.py`)
- **`data_sources`**: Registry of verified external data providers (e.g., NCS, IMD, CWC, INCOIS, SACHET, OSM, NCRMP) with sync status and timestamps.
- **`crisis_events`**: Canonical disaster events (`crisis_type`, `status`, `severity`, `title`, PostGIS geometry, timestamps).
- **`crisis_source_reports`**: Raw/normalized reports linked to a `crisis_event` (`crisis_events.id`, `ON DELETE CASCADE`) and `data_sources.id` (`ON DELETE RESTRICT`).
- **`hazard_observations`**: Specific spatial hazard observations optionally linked to `crisis_events.id` (`SET NULL`) and `data_sources.id` (`RESTRICT`).

### 2. Safe Locations, Recommendations & Routing (`backend/app/models/recommendations.py`)
- **`safe_locations`**: Verified shelters, hospitals, and open safe zones with PostGIS geometry, structural/accessibility metadata, and capacity.
- **`safe_location_source_references`**: Links `safe_locations.id` (`CASCADE`) to `data_sources.id` (`RESTRICT`).
- **`recommendation_runs`**: Snapshot of a recommendation evaluation for a user location and optional `crisis_event_id` (`SET NULL`).
- **`location_assessments`**: Per-safe-location suitability scores within a `recommendation_run` (`CASCADE`) referencing `safe_locations.id` (`RESTRICT`).
- **`evacuation_routes`**: Calculated evacuation route geometries and hazard/safety scores linked to `location_assessments.id` (`CASCADE`).

### 3. Alerts & Push Notifications (`backend/app/models/notifications.py`)
- **`device_alert_profiles`**: Registered mobile/web devices, push tokens, last known coordinates, and notification preferences.
- **`alert_notifications`**: Dispatched alert records optionally linked to `crisis_events.id` (`SET NULL`), `crisis_source_reports.id` (`SET NULL`), and `device_alert_profiles`.
- **`alert_sync_logs`**: Audit log of manual and background alert synchronization runs.

## Entity Relationship Summary

```text
data_sources 1---* crisis_source_reports *---1 crisis_events
data_sources 1---* hazard_observations   *---0..1 crisis_events
data_sources 1---* safe_location_source_references *---1 safe_locations

crisis_events 0..1---* recommendation_runs 1---* location_assessments *---1 safe_locations
location_assessments 1---* evacuation_routes

device_alert_profiles 1---* alert_notifications
```
