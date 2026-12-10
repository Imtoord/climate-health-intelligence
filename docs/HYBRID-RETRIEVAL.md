# V0.24.1 hybrid retrieval
Baseline V0.24 CI run 48573981877: all seven jobs passed.
## Run
From repository root:
```sh
python -m research.retrieval_benchmark
python -m research.hybrid_retrieval --topic heat --query "heat index"
python -m research.hybrid_retrieval --corpus research/data/evidence-extended.json --topic satellite --query "surface temperature"
```
The separate operator-only corpus contains 14 records (11 existing plus three WHO/USGS source summaries); public browser index remains 11. The frozen development benchmark has 28 cases against the original version, 14 per language, 22 positive and six negative. It is not independent validation, and source labels are editorial. Report precision@k with denominator k, recall and MRR on positive cases, false-positive rate on negative cases. No automatic tuning on this set; reserve an independently labeled held-out benchmark for later.
## Optional semantic model
Use a trusted, locally installed Sentence Transformers environment and verified local intfloat/multilingual-e5-small safetensors model directory. No automatic dependency or model installation. Operator must review model artifacts and lock dependencies before operational use.
```sh
python -m research.retrieval_benchmark --model-dir /path/to/verified/model --threshold 0.8
```
0.8 is an illustrative experiment setting, NOT a calibrated threshold. E5 query/passage prefixes, separate English/Arabic passages, 384-dimensional vectors, cosine maximum per document, topic-scoped ranking. RRF with constant 60 and deterministic ties combines lexical and semantic ranks without mixing raw scores. Ranking IDs are candidate evidence only, not generated conclusions or proof of relevance. No private queries or cloud services. No real E5 inference or model-performance comparison has been executed; dense tests use deterministic synthetic vectors. No public API/UI change. 
## Sources
https://huggingface.co/intfloat/multilingual-e5-small
https://sbert.net/docs/package_reference/sentence_transformer/model.html
https://research.google/pubs/reciprocal-rank-fusion-outperforms-condorcet-and-individual-rank-learning-methods/
https://www.who.int/news-room/fact-sheets/detail/climate-change-and-health
https://www.who.int/tools/compendium-on-health-and-environment/climate-change
https://www.usgs.gov/landsat-missions/landsat-collection-2-surface-temperature
Remaining gates: actual offline model installation and benchmark, independent labels, larger corpus, confidence/abstention calibration, research UI integration and institutional API test. No deployment or merge.
