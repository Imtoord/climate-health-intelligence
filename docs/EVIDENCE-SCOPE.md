# V0.24.3 evidence scope and abstention contract
Baseline V0.24.2 final CI 48618724761 passed all seven jobs. Prior hard challenge found candidate returns on all 14 unsupported questions. This stage intentionally does not tune a classifier against that known set.
An operator explicitly selects a structured research mode. Discovery returns source IDs as related candidates only, never a generated answer; curated reference returns one exact versioned bilingual summary and limitation after explicit source ID/topic selection, without accepting a free-text question. Local observation, forecast evaluation, institutional facts and individual/official decision modes always abstain and list the missing evidence or authorized review requirements. User-provided values cannot substitute for verified inputs. There is no automatic intent classifier, semantic entailment model, confidence score, AI answer or access to protected records. No UI/API wiring, no model call or network request. Previous research tools remain unchanged; this is a separate contract, not a system-wide guarantee.
Run from root:
```sh
python -m research.evidence_scope --request research/data/evidence-scope-example.json
python -m unittest discover -s test -p 'test_evidence_scope.py'
```
Tests cover the known challenge in discovery mode, explicit curated references, topic/version mismatch, unexpected fields, all four abstention modes, and additional query cases. These tests check contract behavior, not NLP classification performance. The attempt to add the new test to CI was blocked; do not treat existing CI as verification of this component. The new test is not in the current workflow.
Research: https://aclanthology.org/2025.acl-long.415/ ; https://aclanthology.org/2025.coling-main.627/ . Next: independent held-out relevance/answerability labels, real local model evaluation, data provenance contracts, expert review before any factual generation. No deployment or main merge.
