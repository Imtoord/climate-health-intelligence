# Roadmap
- [x] Initial worldwide location selection and bilingual prototype code
- [x] Explicit offline example and provider attribution
- [ ] Verify live provider requests and browser accessibility
- [ ] CI verification and review
- [ ] Scientific validation of heat stress indicators
- [ ] Map layers at source-appropriate resolution, population exposure and historical analysis
- [ ] Institutional pilot with ethics/privacy review
- [ ] Evidence-linked explanation, opt-in alerts after expert validation
- [ ] Production backend, monitoring, data contracts, licensing and deployment review

## V0.4 candidate
- [x] PostGIS schema and source provenance constraints
- [x] Separate reader and ingestion roles in Compose bootstrap
- [x] Operator-only ingestion and read-only API code
- [x] NDVI, population exposure and forecast evaluation primitives with unit tests
- [x] CI jobs for scientific code and database integration
- [ ] Verify latest full CI and local container behavior
- [ ] Real satellite/population pipeline and scientific review
- [ ] Institutional workflow and role-based application access
- [ ] Licensed live provider verification, privacy/security review, load and backup/restore tests
- [ ] Public deployment approval; no production claim until all applicable gates pass

## Master plan V2 (supersedes previous ordering)
See docs/MASTER-ENGINEERING-PLAN-V2.md. V0.6 baseline all five CI groups passed at d43565be2c22ed5f54f6cfa472c64f9b41de2022.
- [x] V0.7 UTC comparison and provenance code, tests and documentation
- [ ] V0.7 verify final CI and live provider response
- [ ] B: real geospatial layers and aligned raster pilot
- [ ] C: validated heat indicators and historical model evaluation
- [ ] D: curated evidence and decision support
- [ ] E: institutional identity/tenant isolation
- [ ] F: route-based UX and accessibility audit
- [ ] G: security/operations, licensed sources, independent validation and staging acceptance

## V0.8 geospatial UI
- [x] V0.7 all five CI groups verified at 7c06cbb43fa8eb623f75308f01944ae518f33408
- [x] Local world map, geographic point indicators and bilingual controls
- [x] Optional MapLibre asset installation and fallback code
- [ ] Verify final CI and optional MapLibre installation/rendering
- [ ] Real aligned raster overlays and validated spatial exposure analysis

## V0.9 scientific and raster lab
- [x] V0.8 all five CI groups passed (48505003995)
- [x] UTCI and WBGT research CLI and reference tests
- [x] Landsat 8/9 raw DN scaling, conservative QA and native-grid GeoJSON export code/tests
- [ ] Verify final CI and optional dependency installation
- [ ] Real scene acquisition, aerosol QA, source verification and validated map overlays
- [ ] Independent scientific validation and public release gates

## V0.10 research workspace
- [x] V0.9 all six CI groups passed (48506779436)
- [x] Local file validation, thermal display and native-cell NDVI preview with bilingual controls and separate export
- [x] Unit and browser regression tests added
- [ ] Verify final CI, real imagery acquisition and independent scientific validation
- [ ] Historical forecast evaluation, curated evidence, institutional controls, production gates

## V0.12 statistical calibration
- [x] V0.11 all six CI groups passed (48508815782)
- [x] Backtest and calibration Python suites executed locally: 8 passed, verified Git blob content
- [x] Frozen mean bias and linear regression, chronological holdout, common test metrics
- [ ] Automatic CI integration for these Python tests (prior workflow edit blocked)
- [ ] Real archived forecast/station data, multi-season validation and independent review
- [ ] Knowledge base, institutional workflows and remaining production gates

- [x] V0.12 local calibration report preview, bilingual metric/coefficients tables and separate export
- [ ] Verify latest CI including calibration preview regression scenarios

## V0.13 evidence retrieval
- [x] V0.12 all six CI groups passed (48511878046)
- [x] Curated 11 official source records, bilingual summaries, lexical search, source links and explicit limitations
- [x] Unit and browser tests added
- [ ] Verify latest CI and independent scientific/editorial review
- [ ] Evidence-grounded decision drafts, institutional controls and production gates

## V0.14 research pipeline
- [x] V0.13 all six CI groups passed (48547434220)
- [x] Deterministic evidence retrieval, source-bound brief assembly and citation consistency check
- [x] Bilingual preview, explicit no-match and local export, unit and browser tests
- [ ] Verify latest CI; broader independent retrieval evaluation and optional semantic/generative RAG
- [ ] Human-reviewed decision support, institutional access, production gates

## V0.15 decision drafts
- [x] V0.14 all six CI jobs passed (48553767824)
- [x] Local bilingual planning worksheets, evidence, data gaps, context invalidation and export
- [x] Unit/browser tests added
- [ ] Verify latest CI; independent review and authorized institutional workflows
- [ ] Authentication, tenant isolation, production operations and scientific gates

## V0.16 institutional foundation
- [x] V0.15 all six CI groups passed (48556890894)
- [x] Separate additive institution migration, row policies, draft metadata and creation audit
- [x] Disposable SQL integration scenarios written
- [ ] Execute SQL migration/isolation tests on PostgreSQL 16 and review trust boundary
- [ ] OIDC identity mapping, sessions, HTTP authorization and institutional dashboard
- [ ] Operations, security and scientific release gates

## V0.17 tenant isolation verification
- [x] V0.16 general CI passed (48558272093)
- [x] Strengthened two-tenant SQL fixtures
- [x] Isolated disposable container runner and direct CI integration
- [ ] Confirm migration and isolation step passes; review trusted context boundary
- [ ] Implement OIDC identity mapping, sessions and institutional HTTP endpoints after verification

## V0.18 trusted institutional access
- [x] V0.17 all six CI jobs including database isolation passed (48559473413)
- [x] Narrow external identity resolver and internal tenant-scoped repository
- [x] Identity SQL and backend integration tests added to disposable CI runner
- [ ] Confirm latest CI and backend integration results
- [ ] OIDC authentication, sessions and institutional HTTP endpoints; no live access yet

## V0.19 token verification foundation
- [x] V0.18 latest CI passed (48563945307)
- [x] Offline RS256 token verifier, public-key rotation fixtures and denial tests
- [x] Authentication and backtest/calibration CI checks passed on implementation commit 8a0690e648c63d0e7b01938461a19a6559a8589d (48565020227)
- [ ] Real Keycloak token compatibility, OIDC login and secure server sessions
- [ ] Institutional HTTP authorization and dashboard

## V0.20 session foundation
- [x] V0.19 latest CI passed (48565222103)
- [x] Single-use login transaction, PKCE S256, signed ID/access token binding, bounded server-side session and CSRF/logout helpers
- [x] Synthetic session tests added to authentication CI
- [ ] Confirm new CI and real Keycloak integration, code exchange and HTTP session lifecycle
- [ ] Institutional API and dashboard

## V0.22 institutional preview
- [x] V0.21 general CI passed (48569095478); new API tests excluded and still unverified
- [x] Bilingual synthetic read-only institutional dashboard with role illustrations and filters
- [x] Node and browser tests added
- [ ] Confirm latest CI; validate institutional API and actual OIDC before real dashboard integration

## V0.23 workspace navigation and optional offline shell
- [x] V0.22 final CI passed (48570616951)
- [x] Bilingual responsive navigation and opt-in public-static-only offline cache
- [x] Manifest/icon and offline browser/Node tests added
- [ ] Verify latest CI, device installation and full accessibility review
- [ ] V0.21 API test, live login and actual institutional dashboard integration remain open

## V0.24 local RAG experiment
- [x] V0.23 all seven CI jobs passed (48572582396)
- [x] Local BM25 bilingual retrieval and optional constrained source selection
- [x] Validation and mocked-model tests added to scientific CI
- [ ] Verify new CI, real local inference, multilingual benchmark and independent scientific review
- [ ] Semantic retrieval, larger corpus, free-form research generation and UI integration remain open

## V0.24.1 hybrid retrieval experiment
- [x] V0.24 final CI passed (48573981877)
- [x] Optional local E5 adapter, cosine ranking, RRF and 28-case bilingual development benchmark
- [x] Separate 14-record operator corpus, unchanged browser corpus
- [x] CI commands for synthetic vector tests and actual BM25 baseline
- [ ] Confirm CI results; real semantic inference and independently labeled evaluation remain open

## V0.25 satellite and population research
- [x] V0.24.1 final CI passed (48597825997); editorial BM25 benchmark recorded
- [x] Landsat L2SP surface temperature with same-scene metadata and QA/uncertainty filtering
- [x] Exact population count block aggregation with explicit missingness and conservation checks
- [x] Provider access and licensing research; synthetic GIS test added to CI
- [ ] Confirm new CI; validate actual scenes and population raster product metadata
- [ ] Live data access, scientifically justified alignment and exposure validation remain open

## V0.24.2 retrieval challenge
- [x] V0.24.1 final CI passed (48597825997)
- [x] 18-record operator corpus and 28-case in-domain bilingual challenge
- [x] Per-language/category metrics, corpus/benchmark hashes and CI commands
- [ ] Verify final CI; independent labels, real dense/hybrid inference and source-provider tests remain open

## V0.24.3 evidence scope boundary
- [x] V0.24.2 final CI passed (48618724761)
- [x] Explicit discovery/reference/data-dependent modes and abstention contract
- [x] Operator CLI, example, documentation and dedicated tests added
- [ ] Run dedicated evidence-scope tests; CI integration not completed
- [ ] Independent answerability labels, real model evaluation and verified data integrations remain open

## V0.24.4 reproducible model evaluation
- [x] V0.24.3 general CI passed (48630898906)
- [x] Fixed E5 weight digest, snapshot audit and evaluation CLI
- [x] Four snapshot fixture tests passed locally with matching Git blob hashes
- [ ] Execute full evaluation CLI and dedicated evidence-scope tests; no new CI integration
- [ ] Actual local model inference, independent labels, model comparison and UI integration

## V0.24.5 scoped research workspace
- [x] V0.24.4 latest general CI passed (48634259453)
- [x] Bilingual local reference discovery and explicit data-dependent abstention UI
- [x] Browser-specific report schema, tests and versioned offline assets
- [ ] Confirm CI; actual local model inference, independent evaluation and real institutional integration remain open

## V0.25.1 GIS research report workspace
- [x] V0.24.5 final CI passed (48638567962)
- [x] LST and population aggregation summary validation and bilingual local preview
- [x] Missingness, population conservation, provenance and unit checks; Node/browser tests added
- [ ] Confirm latest CI; actual provider data, alignment, exposure and scientific validation remain open

## V0.25.2 spatial co-location research
- [x] V0.25.1 final CI passed (48640285280)
- [x] Exact aligned-grid co-location, reference year, provenance and population accounting
- [x] Four synthetic GeoTIFF tests passed locally on matching Git blobs
- [ ] Dedicated CI integration, actual data validation, UI and independent scientific review remain open

## V0.25.3 spatial research preview
- [x] V0.25.2 general CI passed (48646780519)
- [x] Validated local aggregate co-location report, bilingual preview and sanitized export
- [x] Node/browser tests added and offline shell versioned
- [ ] Confirm final CI and actual data validation; dedicated Python CI integration remains open

## V0.26 climate history foundation
- [x] V0.25.3 final CI passed (48650733777)
- [x] Offline monthly 2m air temperature reference/anomaly engine and annual complete-case summaries
- [x] CLI, Node tests and scientific methodology documentation
- [ ] Confirm CI; actual provider series, independent validation and bilingual visualization remain open

## V0.26.1 climate history workspace
- [x] V0.26 implementation CI passed (48654327634); subsequent browser dependency failure recorded
- [x] Local climate input, synthetic demo, year selection, charts, bilingual tables and export
- [x] Node/browser tests and offline cache revision; browser runner pinned to Ubuntu 24.04
- [ ] Confirm new CI and real historical provider validation, multi-site comparison and trend methods

## V0.26.2 multi-site climate comparison
- [x] V0.26.1 final CI passed (48670049924)
- [x] 2–5 compatible site inputs, site-specific normals, common-month cohort and complete annual comparisons
- [x] Bilingual local UI, synthetic demo, export, Node/browser tests and offline cache
- [x] V0.26.2 final CI passed (48670913287)
- [ ] Real provider validation and scenario research remain open

## V0.26.3 descriptive climate trend foundation
- [x] Offline descriptive OLS engine, explicit monthly source contract, coverage gate and CLI
- [x] Six JavaScript smoke cases executed against the function body; Node regression tests added
- [x] V0.26.3 foundation final CI passed (48682059709), all seven groups
- [x] Shared CLI/browser engine, bilingual local trend workspace, chart/table, coverage, export, offline shell and regression tests
- [x] Trend workspace CI passed (48683198073)
- [ ] Independently review rendered visual/accessibility behavior
- [ ] Real provider validation, independent scientific review, autocorrelation-aware uncertainty and scenario research

## V0.26.4 environmental sensitivity foundation
- [x] Separate fixed-baseline temperature/PM2.5 sensitivity contract, provenance and complete-month coverage gates
- [x] Pure engine, local CLI, fictional fixture, seven executed JavaScript smoke cases and Node tests
- [x] V0.26.4 foundation CI passed (48692959939)
- [x] Bilingual local workspace with editable cases, explicit recalculation, independent charts, tables and export; Node/browser/offline regression cases added
- [x] Environmental scenario workspace CI passed (48695960754)
- [ ] Independent visual/accessibility review
- [ ] Real CMIP6/SSP contracts and provider validation, independent scientific review and deployment gates

## V0.26.5 climate projection research
- [x] Offline matched monthly model contract, calendar-aware aggregation and strict complete-cohort descriptive statistics
- [x] Six JavaScript smoke cases executed; Node tests, CLI, fictional fixture, source documentation and production exit checklist added
- [ ] Verify current CI, bilingual workspace and real provider data with independent numerical validation
- [ ] Close production gates in docs/PRODUCTION-EXIT-CHECKLIST.md
