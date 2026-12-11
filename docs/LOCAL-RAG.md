# V0.24 — Local evidence retrieval and constrained model selection
Baseline V0.23 final CI 48572582396 passed all seven jobs. The existing browser knowledge library remains unchanged.
## Run
From the repository root with Python 3.12 and SQLite FTS5 available:
```sh
python -m research.local_rag --topic heat --query "heat index"
python -m research.local_rag --topic air --query "جودة الهواء" --language ar
python -m research.local_rag --topic heat --query "heat index" --model qwen3:4b
python -m unittest discover -s test -p 'test_local_rag.py'
```
The third command explicitly opts into an already installed local model served at 127.0.0.1:11434; no automatic model download, external API, or service startup. Use only a trusted offline Ollama instance with cloud features disabled and locally installed weights. No credentials or private information in queries. The CLI accepts optional --output for a new JSON file. Queries passed on the command line can appear in shell history/process listings; the report does not include the query itself.
## Design
Validated versioned curated public corpus, bounded topic/query, Arabic normalization, in-memory FTS5 BM25 weighted by titles/keywords/body, max five candidates. Exact topic match; no semantic embeddings yet. Optional model generates only a structured list of candidate source IDs. Reject unknown, duplicate, malformed or extra fields, incomplete output and tool calls. On unavailable/invalid model, abstain rather than silently substitute a different method. A valid empty selection also abstains. No free generated claims, no automatic decisions, no tool access, no public endpoint. Returned summaries and limitations come directly from the curated index; corpus fingerprint is not authentication. Model relevance decisions may still be wrong; syntactic validation does not establish entailment. This is an experimental RAG source-selection component, not unrestricted generative Q&A.
## Research and decisions
Ollama structured outputs: https://docs.ollama.com/capabilities/structured-outputs
Ollama chat: https://docs.ollama.com/api/chat
SQLite BM25: https://www.sqlite.org/fts5.html
Candidate generation model: https://huggingface.co/Qwen/Qwen3-4B
Candidate lightweight embeddings: https://huggingface.co/intfloat/multilingual-e5-small
Candidate larger embeddings: https://huggingface.co/BAAI/bge-m3
RAG security: https://cheatsheetseries.owasp.org/cheatsheets/RAG_Security_Cheat_Sheet.html
Community experience (anecdotal, not independently validated): https://www.reddit.com/r/LocalLLaMA/comments/1psy0ag/local_rag_with_small_models_with_hallucination/ ; https://news.ycombinator.com/item?id=42299349
Compare BM25 to multilingual embeddings and hybrid RRF on a larger independently labeled Arabic/English corpus; use recall@k, precision, MRR, abstention and human relevance reviews. Benchmark actual RAM, CPU latency and model version/digest before selecting a deployed model. No model inference or embedding benchmark has been run here. The tests use injected synthetic model responses. No paid dependencies or deployment. Institutional API verification still open.
