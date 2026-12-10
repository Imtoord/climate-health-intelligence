# V0.12 — frozen statistical forecast calibration
Run from repository root:
python -m research.calibration input.json --freeze 2026-01-02T16:00:00Z --output calibration.json
Input uses the V0.11 backtest contract. Choose a cutoff inside the actual dataset before evaluating. Fit mean bias (forecast minus reference) and ordinary least squares (reference = intercept + slope * forecast) per declared model/site/fixed lead. Training labels must already have been available at the freeze. Test initializations must be at or after the freeze; a lead-sized gap prevents overlap. No tuning or automatic winner selection. Compare raw, bias-corrected and linear predictions on identical complete-case held-out samples, report coverage and out-of-domain counts. Constant training predictors have no linear fit. At least 30 training pairs per model and 10 common test pairs are engineering guards only, not a proof of statistical adequacy. Correlation, seasonality, distribution shift, station/grid mismatch and complete-case selection bias remain limitations. This is offline statistical learning, not a trained live global service or a clinical forecast. No external package, key or network needed.
## Verification
Local test command:
python -m unittest discover -s test -p 'test_backtest.py'
python -m unittest discover -s test -p 'test_calibration.py'
Both suites (8 tests total) passed on byte-for-byte verified copies of the following Git blobs: research/scientific_core.py dd40d606cb78643256a3ea309e8844b842598142; research/backtest.py 547fa6b1a86c6a3f0c3c265d2f8bd8034e900ab8; research/calibration.py e876010585b5e81b1bd44c51409ba09044b9b313; test/test_backtest.py e25e9b66a60bd0cdd539068dd30cac45cf806f10; test/test_calibration.py e38590f6379ab686207276f65bf2d77e0104a5c7. V0.11 all six CI groups passed in run 48508815782, but backtesting and calibration are not yet automatically included in the scientific CI job. Previous workflow modification was blocked. Synthetic fixtures intentionally contain known biases/linear relationships; exact corrections do not establish real-world predictive skill.
## Next
Acquire approved archived runs and station reference data; validate original issue and publication metadata; evaluate rolling-origin splits across seasons and sites; compare against simple baselines before considering scikit-learn estimators. No live inference/deployment or real health alerts.
References:
https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html
https://confluence.ecmwf.int/spaces/FUG/pages/673551834/Section+12.A+Statistical+Concepts+-+Deterministic+Data

## Local report preview
Open calibration.json in the existing Scientific research workspace. The browser validates the result schema, chronological bounds, sample counts, model identity, coefficient availability, metric consistency and out-of-domain counts. View raw, bias-corrected and linear results on the same held-out sample, plus fitted coefficients, reference and freeze metadata. Errors are Celsius differences even when dashboard temperature units change. No method is automatically selected; no upload, live inference or independent source authentication. Browser preview exports a separate sanitized research artifact. New JS and browser regression tests are included.
