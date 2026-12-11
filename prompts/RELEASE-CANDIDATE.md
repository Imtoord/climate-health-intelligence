# Release candidate execution contract
Work from passing v0.3. Keep global scope and Arabic/English parity. Deliver a containerized optional data platform, PostgreSQL/PostGIS migration, source-specific ingestion, read-only API, reproducible scientific primitives, fixture-based evaluation, operational documentation and CI. Never claim production readiness based on files alone.
## Gates
1. Preserve baseline browser tests; document provider contract and licensing.
2. Add database schema with source provenance, WGS84 coordinates, constraints and uniqueness; separate simulated from modeled records. Use parameters, no user-supplied URLs or public writes.
3. Ingest bounded operator-selected locations with timeout and validated response; synthetic mode defaults; explicit non-commercial opt-in for live provider.
4. Expose bounded read-only data API with liveness and readiness; no credentials in responses. Containerize with non-root runtime and private database network. Test migrations and actual ingestion against PostGIS.
5. Add validated numerical primitives for NDVI, population exposure and forecast evaluation. They operate on explicitly aligned, non-overlapping input cells, not fabricated real-world datasets.
6. Provide evidence catalog and bilingual explanation without unsupported health advice. Document future AI/RAG, satellite pipeline, institutional RBAC and alert gates, never simulate them as finished products.
7. Run CI, verify Docker integration, security/privacy and deployment checklist. No actual public release, payment, alert or main merge without explicit approval. Independent scientific validation and commercial provider terms remain human gates.
