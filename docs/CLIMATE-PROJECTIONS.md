# V0.26.5 — matched climate projection research foundation

The sensitivity workspace CI 48695960754 passed. This offline engine accepts operator-attested regional monthly CMIP6-style tas (Amon, K) aggregates, not NetCDF files or live downloads. Input chi.climate-projection-input.v1 includes mode, experiment, target, variable, table, units, region{id,spatialSupport,aggregationMethod}, members[1..10]. Member fields: sourceId, variantLabel, gridLabel, calendar, historicalExperiment, scenarioExperiment, parentSourceId, parentVariantLabel, historicalGridLabel, historicalCalendar, spatialSupport, aggregationMethod, historicalVersion, scenarioVersion, historicalDataset, scenarioDataset, historicalLicense, scenarioLicense, historical and scenario arrays [{month,valueK}]. Each source appears once. Historical and scenario must declare matching lineage/grid/calendar/support/aggregation. The engine checks declarations only, not physical equivalence, source identity or actual branching. Synthetic data use fictional source identifiers and experiment fictional-scenario; no SSP label is allowed for synthetic data.

Reference 1995–2014; target near 2021–2040, mid 2041–2060, long 2081–2100. Full period means weighted by model calendar days, no imputation. Supported calendars: 360_day, noleap/365_day, standard/gregorian/proleptic_gregorian (Gregorian month lengths in these modern periods). Other calendars rejected. Changes in K equal changes in degrees Celsius. No bias correction or observational baseline. Descriptive min/max/median/equal-model mean only if every selected model has complete paired periods and at least two models are available. Selection and shared model genealogy may bias results; the range is not a probability or confidence interval. This is not IPCC assessed warming, a regional forecast, or a health model.

## Run
```sh
node research/climate_projection.mjs input.json new-output.json
node --test test/climate-projection.test.mjs
npm test
```
Six smoke cases executed against function bodies before commit. Full Node and hosted CI for this head pending. CLI refuses overwrite and input above 1 MiB.

## Provider and release boundary
Before real use, independently inspect NetCDF CF coordinates, units, cell_methods, calendar/time bounds, masks, area weights, historical/ScenarioMIP linkage, per-model licenses, versioned source identifiers and SHA-256 hashes. Compare an actual licensed matched subset against independent Xarray/cftime calculations. Do not acquire credentials, accept provider terms on behalf of the user, download unbounded data, or claim validated coverage. Add a bilingual local workspace only after regression gate. No public deployment or main merge.

References:
- https://www.ipcc.ch/report/ar6/wg1/chapter/chapter-4/
- https://www.ipcc.ch/report/ar6/wg1/chapter/atlas/
- https://cfconventions.org/Data/cf-conventions/cf-conventions-1.12/cf-conventions.html
- https://cds.climate.copernicus.eu/datasets/projections-cmip6?tab=overview
- https://cds.climate.copernicus.eu/licences/cmip6-wps
