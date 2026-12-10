# CHI master engineering plan V2 — 2026-12-10
## Mission
Global Climate & Public Health Decision Intelligence Platform, Arabic/English parity, evidence-linked environmental analysis. No clinical diagnoses, individual medical risk scores, or official public alerts without independent review and approval. Global location search does not imply uniform coverage.
## Verified starting point
V0.6 head d43565be2c22ed5f54f6cfa472c64f9b41de2022, CI run 48490344303: Node, scientific, GIS, browser, Compose/data platform passed. Existing weather/CAMS/ERA5/NASA adapters, uPlot UI, PostGIS, restricted reader/writer roles, offline raster pipeline and catalogue discovery. Live providers, aligned real rasters, clinical validation, deployment, operations and institutional access remain unverified/incomplete.
## Architecture decisions
- Preserve current Node gateway and Python/PostGIS services. Modular boundaries first; no big-bang rewrite. React/TypeScript/Vite only after route and accessibility acceptance criteria. Retain uPlot; add ECharts only for chart types not handled well.
- MapLibre + PMTiles for next geographic UI. Use real licensed layers at native source support. deck.gl only when measured rendering bottlenecks justify it; no faux street-level precision. Public OSM tile infrastructure is not an unlimited production CDN.
- Keep PostgreSQL/PostGIS. PostgreSQL job table with leases/idempotency before Valkey/BullMQ; introduce queue infrastructure only after measuring workload. Valkey preferred if a distributed cache is justified. Python research tasks stay offline or in bounded workers; FastAPI for typed science endpoints when needed.
- Forecast comparison: individual global model series on the same UTC valid timestamps. Missing is null. Model range/coverage is descriptive disagreement, NOT calibrated confidence, probability, or an ensemble prediction interval. Archive issue time and lead time for genuine validation; never train on future leakage.
- Data trust: source, type, variable, units, valid time, retrieval time, spatial support and missingness; unknown initialization or resolution explicitly unknown. No fabricated accuracy or quality score.
- RAG: curated evidence metadata and full-text retrieval first, pgvector if measured retrieval need warrants. Cite original pages; do not copy licensed texts indiscriminately. Optional local embeddings/model after hardware and license review; no mandatory paid LLM or remote AI.
- DevOps: Docker Compose staging, health checks, least privilege, HTTPS via Caddy when domain and deployment approval exist, migrations, backups/restore, structured logging, OpenTelemetry/Prometheus as scale warrants. Pin dependencies/images, SBOM, scans, verify releases. No Kubernetes until operational evidence warrants it.
## Ordered implementation and exit gates
A. Data trust + model disagreement: validated provider contract, bounded requests, no synthetic outbound calls, bilingual UI and report, unit/browser tests.
B. Geospatial visualization: license-aware MapLibre base map and source grid metadata, operator-approved COG retrieval and aligned real raster pilot. Verify CRS, masks, scaling, time alignment and coverage.
C. Scientific validation: pythermalcomfort UTCI/WBGT only with required physical inputs and reference tests; compare station/model values, source uncertainty, independent expert signoff. Use archived issue-time forecasts, chronological splits, MAE/RMSE and baseline comparisons; no invented performance.
D. Evidence/decision support: bilingual curated references, explain limitations, draft organization action plans mapped to WHO HHAP guidance. Human review gates for health content, no autonomous public alerts.
E. Institutional application: managed/self-hosted identity evaluated against threat model, tenant isolation, RBAC tests, audit and deletion, no patient records. Notifications opt-in and disabled until verified.
F. UX migration: route-based information architecture, keyboard, RTL, reduced motion, accessibility audit, mobile budget, browser regression parity. Do not sacrifice existing working features.
G. Release engineering: provider license and live coverage review, secret rotation, TLS, rate limits, image pinning/scans, load tests against explicit SLOs, backup restoration, incident drills, independent climate/public-health review, staging acceptance. Only then assess launch. No deployment or main merge without explicit approval.
## Cost policy
Local synthetic workflow requires no paid API. Open-Meteo hosted free endpoint is for non-commercial use with limits, no SLA. Source code AGPLv3/data CC BY 4.0 do not waive hosted terms. OpenAQ requires a legitimate API key and per-source license review. Do not create accounts on behalf of users where registration/consent/age terms are unresolved. No purchases or exposed keys. CPU, storage, bandwidth and cloud services can cost money.
## Official research
https://open-meteo.com/en/docs
https://open-meteo.com/en/pricing
https://open-meteo.com/en/docs/ensemble-api
https://open-meteo.com/en/docs/single-runs-api
https://open-meteo.com/en/docs/previous-runs-api
https://docs.openaq.org/using-the-api/api-key
https://docs.openaq.org/resources/licenses
https://maplibre.org/projects/gl-js/
https://operations.osmfoundation.org/policies/tiles/
https://valkey.io/
https://github.com/pgvector/pgvector
https://pythermalcomfort.readthedocs.io/en/stable/documentation/models.html
https://www.who.int/europe/publications/i/item/9789289062930
