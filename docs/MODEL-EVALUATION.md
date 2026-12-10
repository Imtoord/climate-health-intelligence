# V0.24.4 reproducible local model evaluation
V0.24.3 general CI 48630898906 passed all seven jobs. Its dedicated evidence-scope test remains excluded and unverified; this stage does not retry the previously blocked CI edit.
## Actual verification
The execution environment has PyTorch but not Sentence Transformers, Transformers or a cached E5 model. A public repository download attempt failed due to DNS. No weights were downloaded and no dense-model inference was performed. The four model-snapshot unit tests passed locally using byte-for-byte copies of Git blobs c92c6420034c7b403365ef95d6e642ee2f7c519f (module) and f6b9b75056625c0afdf0ce1bdf2113c3e9498ee9 (test). These tests use synthetic files, not real model weights. The new evaluation CLI itself and evidence-scope test are not yet executed. New tests are not included in CI.
## Run from the project root
```sh
python -m unittest discover -s test -p 'test_model_snapshot.py'
python -m unittest discover -s test -p 'test_evidence_scope.py'
python -m research.model_evaluation --output bm25-evaluation.json
python -m research.model_evaluation --model-dir /path/to/reviewed-e5-snapshot --threshold 0.8 --output e5-evaluation.json
```
The last command requires a separately installed compatible and reviewed local CPU Sentence Transformers environment, and a clean local model directory containing the nine files in research/model_snapshot.py. Use a trusted offline environment with no network and no credentials, no custom module code, no symlinks or pickle files. Do not run untrusted model configurations. Weight hash is pinned to the public repository revision 8d923955b027282ba975c0a4c825486c9ca4c490; local configuration/tokenizer hashes identify the files but are not independently pinned or authenticated by this tool. The operator must review their provenance separately; the snapshot should remain immutable during audit and load. No dependencies or models are automatically downloaded or installed. Model and dependency supply-chain review remains necessary.
## Measurements
The benchmark retains the 18-record operator corpus and 28-case hard-negative editorial challenge. It records corpus/benchmark fingerprints, package versions, OS/architecture and logical CPU count; BM25 baseline, optional dense/hybrid ranking results, candidate-level precision/recall/MRR and unsupported candidate-return rate; snapshot audit, model load, dense-index duration and per-query median/P95/max latency. Hybrid timings include BM25 and dense ranking plus fusion. One process/run is not a reproducible performance distribution across systems. Peak RSS is cumulative process memory on Linux/macOS and is null on unsupported platforms; it is not model-only memory or a VRAM measurement. Baseline mode records no model or semantic result. Threshold 0.8 is illustrative, not calibrated. No clinical, scientific or independent retrieval validation, no actual model-performance comparison completed.
## References
- https://huggingface.co/intfloat/multilingual-e5-small/tree/8d923955b027282ba975c0a4c825486c9ca4c490
- https://huggingface.co/intfloat/multilingual-e5-small/blob/8d923955b027282ba975c0a4c825486c9ca4c490/model.safetensors
- https://huggingface.co/intfloat/multilingual-e5-small/blob/8d923955b027282ba975c0a4c825486c9ca4c490/modules.json
- https://sbert.net/docs/package_reference/sentence_transformer/model.html
Next: actual local inference and independent evaluation, then UI integration of evidence-only discovery. No deployment, purchase or main merge.
