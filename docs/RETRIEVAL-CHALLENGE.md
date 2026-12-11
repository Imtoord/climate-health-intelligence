# V0.24.2 retrieval challenge
V0.24.1 final CI 48597825997 passed all seven jobs. The original 28-case editorial BM25 benchmark (11 records) reported recall@3 1.0, MRR@3 1.0, precision@3 0.2619047619 and zero candidate returns on six easy negative cases. These are not independent quality measurements.
## New experiment
An 18-record operator-only corpus adds four original source summaries to the previous 14-record corpus. The public browser corpus and original evaluation remain unchanged. New 28-case editorial challenge: 14 Arabic, 14 English, 14 positive cases and 14 negative cases. Negatives are intentionally in-domain, with missing local measurements, unsupported precision/forecast or underspecified location/time. Categories and relevance labels concern sufficiency of the curated corpus, not whether information exists elsewhere. Candidate returns on unsupported questions are NOT evidence that an LLM produced a false answer. Do not optimize on this small set or treat it as independent test data.
Run:
```sh
python -m unittest discover -s test -p 'test_retrieval_challenge.py'
python -m research.retrieval_challenge
```
Optional explicit local E5 directory and threshold can be supplied as in the earlier benchmark. Real dense and hybrid results require running that model; no network retrieval, model download or live generation here.
Metrics: precision@k divides by k (including empty slots); recall, MRR and top-one relevance use positive cases; returned precision averages hit fraction only over cases returning candidates; candidate return rate over all cases; no-match false-positive rate is the fraction of negative cases returning any candidate. Report per category/language and corpus/benchmark fingerprints. No confidence or scientific-validation claim.
## Research basis
- https://aclanthology.org/2025.acl-long.415/ — unanswerable queries need dedicated evaluation.
- https://aclanthology.org/2026.findings-acl.503/ — multi-turn, underspecified and unanswerable challenges.
- https://project-miracl.github.io/index.html — multilingual relevance benchmark; not a climate-health validation set.
- https://www.who.int/publications/m/item/indicators-of-climate-resilience-and-ghg-emissions-in-health-systems
- https://www.usgs.gov/landsat-missions/landsat-collection-2-surface-temperature-data-gaps-due-missing-aster-ged
- https://climate.copernicus.eu/climate-reanalysis
- https://www.worldpop.org/methods/populations/
## Data acquisition decisions for the next stage
- Landsat surface temperature is distinct from air temperature. Missing emissivity and cloud artifacts must be retained as limitations, not interpolated silently. AWS USGS Landsat bucket is requester-pays: do not download automatically or assume free egress (https://registry.opendata.aws/usgs-landsat/).
- Copernicus Data Space has quotas; check actual account and product terms before downloads (https://documentation.dataspace.copernicus.eu/Quotas.html).
- WorldPop product choice and population uncertainty matter; match version, year, geographic support and cell units before aggregate exposure. Never use grid estimates as individual tracking or census replacements.
- ERA5 reanalysis is historical modeled data, not a future forecast or local street observation.
## Questions for independent experts (not yet contacted)
1. Which query labels and source limitations would a bilingual climate/health specialist change?
2. Which scientific indicators are appropriate for regional planning, and which claims should the software refuse to infer?
3. What representative geography, time window, missingness and licensing scenarios should be used to evaluate ingestion?
4. What are acceptable retrieval recall, abstention and latency targets for each research workflow?
Next: independently label a larger corpus, compare real dense/hybrid models on a separate development set, validate offline model provenance and measure hardware usage, and validate provider contracts before live scientific workflows. No production release, official warning or clinical assessment.

## Verified implementation results (CI 48618331096)
All seven CI jobs passed for commit 12f60e47ffdbaf0f7df088e8054db7714bd0416c. BM25 on the new 28-case challenge: Recall@3 1.0, MRR@3 1.0, top-one relevance 1.0 for 14 positive cases; precision@3 0.1666666667 overall; returned precision 0.2738095238; 14/14 unsupported queries returned at least one candidate (false-positive candidate return rate 1.0). Arabic and English each returned candidates on all seven negative cases. Results are measured on editorial fixtures, not generalization estimates. This exposes the insufficiency of using retrieval success alone to authorize generation. Maintain the distinction between related source retrieval and answer sufficiency. Do not enable free-form factual generation on this evidence. Next evaluation must freeze an independent held-out set before selecting and tuning an answerability policy; document the coverage/abstention tradeoff and human adjudication.
