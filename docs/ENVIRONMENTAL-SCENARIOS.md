# V0.26.4 environmental sensitivity foundation

Baseline trend workspace CI 48683198073 passed. This module is arithmetic what-if analysis, not an Earth system model or a future projection.

## Input contract
`chi.environmental-sensitivity-input.v1`: mode synthetic or research-input; site{id,spatialSupport}; baselineYear (1900–2100); valid ISO asOf after the baseline December; sources{temperature,pm25}, each with variable, units, timeSupport=UTC-calendar-month-mean, spatialSupport matching site, dataset, version, license, type (synthetic/station/reanalysis/modeled). Temperature is 2m air temperature in degC and PM2.5 mass concentration in ug/m3. Synthetic mode requires synthetic sources, research-input forbids them. Matching declared spatial support is not evidence of real spatial alignment. Rows contain unique baseline month YYYY-MM, temperature and pm25 numbers or explicit null; missing rows are null for both. One to five cases with unique bounded IDs, label, temperatureDeltaC in [-10,10] and pm25ChangePercent in [-100,100]. Inputs and perturbed values must remain within product guards: temperature [-100,80] and PM2.5 [0,10000]. These guards are not likelihood estimates or safety thresholds.

## Method
T_case = T_baseline + delta; PM_case = PM_baseline * (1 + percentage/100). No interactions between variables; no assumption that reducing emissions produces a proportional reduction in concentrations. Annual means use baseline calendar day weights (leap years included), require all 12 months independently for each variable, and expose completeness and absolute difference. No imputation, clipping, future year, extrapolation, confidence or risk score. Output schema chi.environmental-sensitivity.v1 is explicitly distinct from historical trend and real projections.

## Research boundary
IPCC AR6 WGI chapters 1 and 4 explain conditional model-based scenarios and separate uncertainty sources; this module is not SSP/CMIP6 and must not adopt their labels or numbers as local projections. Real CMIP6 integration requires source/model/member/experiment, historical and scenario periods, calendars, units, grid and downscaling method, ensemble handling and license verification. WHO air-quality guidelines are population/public policy references, not a conversion from this arithmetic case to clinical outcome, safety or avoided deaths. No guideline compliance classification is emitted. Independent review required.

- https://www.ipcc.ch/report/ar6/wg1/chapter/chapter-1/
- https://www.ipcc.ch/report/ar6/wg1/chapter/chapter-4/
- https://www.who.int/news-room/questions-and-answers/item/who-global-air-quality-guidelines

## Run
```sh
node research/environmental_scenario.mjs input.json new-output.json
node --test test/environmental-scenario.test.mjs
npm test
```
CLI limits local input to 1 MiB and does not overwrite outputs. Seven smoke cases executed in a JS runtime against the same function bodies before commit. Full Node suite and hosted CI for this head remain to verify. Next: bilingual interactive local workspace, clearly separated unit-specific charts, export and browser/offline tests. No live provider calls, new dependencies, purchases, deployment or main merge.
