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
