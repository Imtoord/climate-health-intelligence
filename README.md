# ClimateHealth Intelligence (CHI)

Global bilingual environmental intelligence | منصة عالمية للصحة المناخية

An experimental, non-commercial prototype. Search for any supported city, inspect modeled weather and air quality, switch between English and Arabic (RTL), and explore an explicitly labeled offline demonstration. No city is selected by default. Coverage and precision vary by provider; this is not an official warning system, clinical tool, or personal risk calculator.

## Run locally
Requires Node.js 22 or newer. No package installation or API key.
```sh
npm test
npm start
```
Open http://localhost:8080. Live lookup sends the selected city and coordinates to Open-Meteo; the demo needs no upstream connection.

## العربية
شغّل الأمر npm start وافتح http://localhost:8080. ابحث عن مدينة في أي دولة، وبدّل اللغة أو وحدة الحرارة. البيانات توقعات نموذجية وليست قياسات محلية مؤكدة. المثال التجريبي منفصل بوضوح. لا يتم تخزين سجلات صحية أو تحديد موقعك تلقائياً.

## Data and limitations
See [sources](docs/DATA-SOURCES.md), [architecture](docs/ARCHITECTURE.md), [roadmap](ROADMAP.md), and [agent instructions](AGENTS.md). Free provider endpoints are for non-commercial evaluation; obtain appropriate terms before commercial use. No verified health outcomes, AI model, official public alerts, GIS heatmap, or production deployment yet.

## V0.3 prototype additions
Opt-in OpenStreetMap selected-location view, 30-day ERA5 historical reanalysis, coverage-aware historical summaries, and JSON environmental report with SI units and explicit synthetic/model provenance. Map markers do not measure exposure; 30 days do not establish climate trends. Historical and map services are unavailable in the synthetic demo. Browser tests use fixtures, not live provider verification.

## V0.4 engineering candidate
Optional Docker Compose data platform: PostgreSQL/PostGIS, private database network, isolated reader and writer credentials, operator-only ingestion (synthetic by default), read-only JSON API and health endpoints. No automatic location collection. The browser includes a separate stored-observations panel using a bounded same-origin read-only gateway when Compose is enabled. Direct provider lookup remains available. Scientific research functions for NDVI, population exposure and forecast metrics use supplied inputs only.

Copy `.env.example` to `.env`, set three distinct strong local passwords, then:
```sh
docker compose up -d --build
docker compose --profile worker run --rm ingestion
```
Open http://localhost:8080, select Synthetic examples under Stored environmental observations, and list sites. Inspect http://localhost:8090/health/ready. The stored sites are operator-selected, not automatic global coverage. See [release gates](docs/RELEASE-GATES.md). Do not publish the local services directly to the internet.

Python scientific tests: `python -m unittest discover -s test -p 'test_scientific_core.py'`.

### العربية
أضيفت بنية بيانات اختيارية باستخدام PostgreSQL وPostGIS، مع فصل صلاحيات القراءة والكتابة وتشغيل تجريبي افتراضي. وظائف حساب الغطاء النباتي والتعرض السكاني ودقة التوقعات أدوات بحثية تعتمد على المدخلات المتاحة؛ ليست خريطة مخاطر فعلية أو تشخيصاً. لا يوجد نشر عام أو اعتماد صحي حتى الآن.

## V0.5 design and climate data
Locally hosted uPlot charts, responsive Arabic/English navigation, reduced-motion support, opt-in NASA POWER daily historical climate data and report export. See [graphics](docs/GRAPHICS.md) and [NASA POWER](docs/NASA-POWER.md). Live validation, satellite imagery processing and independent scientific validation remain open.

## V0.6 geospatial discovery
Opt-in Sentinel-2/Landsat scene catalogue and WorldPop country estimates via a bounded same-origin gateway. See [source contracts](docs/GEO-SOURCES.md). No account or key is needed for these baseline catalogue endpoints. These are metadata and country-level estimates; live raster acquisition and validated local exposure mapping remain separate.

## V0.8 world overview
Local Natural Earth 1:110m land map, zoom/pan, temperature/AQI point selection, source metadata and optional MapLibre renderer. No external map tiles or API keys. To install optional renderer: `node scripts/install-maplibre.mjs`. See [map documentation](docs/GLOBAL-MAP.md). Real hazard raster overlays remain unimplemented.

## V0.9 scientific research lab
Offline UTCI/WBGT via pythermalcomfort, Landsat 8/9 C2 L2 raw-DN NDVI with conservative QA, and native-grid GeoJSON export. See [scientific and raster lab](docs/SCIENTIFIC-RASTER-LAB.md). Real scene downloads and web raster overlays remain separate.

## V0.10 research workspace
Open local thermal JSON or NDVI GeoJSON in the Scientific research workspace. No upload or API key; imported reports are independently displayed and explicitly unverified. See [research workspace](docs/RESEARCH-WORKSPACE.md).

## V0.12 statistical calibration
Offline frozen mean-bias correction and linear regression, chronological holdout and shared-cohort metrics. See [calibration](docs/CALIBRATION.md) and [backtesting](docs/BACKTESTING.md). Eight Python tests passed locally against verified Git blobs. No live training data or deployment.

## V0.12 calibration report preview
Use research.calibration to produce local JSON, then open it in Scientific research workspace to compare raw and corrected held-out results. See [calibration](docs/CALIBRATION.md). No live model deployment.

## V0.13 scientific evidence library
Load the curated bilingual evidence index in the dashboard, search locally by terms or topic, and open official references. No API key or generative AI required. See [evidence library](docs/EVIDENCE-LIBRARY.md).

## V0.14 evidence-grounded research brief
Select a specific evidence topic and prepare a source-bound bilingual brief. The deterministic retrieve/assemble/verify workflow exports a human-review-required JSON artifact without the free-text query. See [research pipeline](docs/RESEARCH-PIPELINE.md). No LLM or paid service required.

## V0.15 decision intelligence workspace
Prepare local human-review-required environmental planning worksheets with dashboard context, missing-data inventory, references and proposed review tasks. No approval workflow or official alerts. See [decision drafts](docs/DECISION-DRAFTS.md).

## V0.16 institutional security foundation
Separate experimental PostgreSQL migration and SQL isolation test for organizations, membership roles, draft metadata and audit events. Not installed by default; no login or institutional endpoint. See [security foundations](docs/INSTITUTIONAL-SECURITY.md) before running in a disposable database.
