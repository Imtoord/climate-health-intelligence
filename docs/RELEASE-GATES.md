# Release gates / شروط الإطلاق
Status: engineering candidate, not a production-certified public-health service.

## Evidence required before public release
- All CI jobs green, including container builds, database initialization, idempotent seed and actual HTTP checks.
- Verify the newly implemented separate migration, ingestion and reader roles; encrypted secret store, TLS, reverse proxy, rate limits and load testing.
- Backup/restore exercise, monitored availability, incident response, retention and deletion procedures.
- Dependency/image review, locked digests, SBOM and vulnerability scan; no unresolved critical vulnerabilities.
- Provider terms and permitted production usage reviewed. Open-Meteo free hosted API is for non-commercial use; commercial use needs appropriate terms or a licensed alternative. Live ingestion is disabled by default.
- Verify real provider responses, time zones, units, latency, source coverage and outages on representative global locations.
- Independent climate/public-health expert review; validate each scientific metric against reference data and document uncertainty. No clinical diagnoses or real public alerts.
- Real satellite and population ingestion with licenses, spatial alignment, no artificial resolution enhancement. Research primitives alone are not GIS risk layers.
- Institutional access control and privacy review before multi-tenant or patient-related features.
- AI explanations must cite reviewed material and remain clearly distinguished from medical advice; no generative AI service currently configured.

## Local candidate
Copy .env.example to .env; set three distinct strong local passwords. Run docker compose up -d --build, then docker compose --profile worker run --rm ingestion. This loads synthetic data only. The browser has an optional stored-observations panel connected through a fixed same-origin read-only gateway. Provider-backed forecasts remain separate. The data platform is accessible on localhost port 8090; web on localhost port 8080.

Check /health/ready and /v1/observations/latest?location=synthetic-example&mode=synthetic. Never treat demo data as real. No cloud deployment is performed. Role bootstrap runs only on a fresh database volume; for existing databases use a reviewed migration and backup rather than deleting the volume.

## Sources
- https://open-meteo.com/en/terms
- https://open-meteo.com/en/docs
- https://open-meteo.com/en/docs/air-quality-api
- https://github.com/postgis/docker-postgis
- https://www.usgs.gov/landsat-missions/landsat-normalized-difference-vegetation-index
