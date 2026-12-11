# CHI production exit checklist (engineering candidate)

Baseline: V0.26.4 workspace commit 52e7f3fd6ad69fcec20ca509869d8e40f7bf4f00; hosted CI 48695960754 succeeded. Passing fixture-based CI does not authorize a public-health release. Status below is evidence-limited; do not mark complete without actual results and reviewer sign-off.

| Gate | Status | Required evidence |
|---|---|---|
| Regression CI | Prior head passed | All jobs on exact release SHA, include outstanding dedicated Python tests and verify no exclusions |
| Live data | OPEN | Licensed real weather, air quality, historical and GIS fixtures; coverage/units/time/latency/error checks |
| Projection pipeline | OPEN | Matched actual CMIP6 subset, CF metadata/lineage, independent numerical reference |
| Science and public health | OPEN | Independent expert review of metrics, uncertainty, claims and user-facing limitations |
| Institution identity | OPEN | Real OIDC integration, authenticated HTTP endpoints, tenant isolation, authorization and session review |
| Security and privacy | OPEN | Threat model, SBOM, dependency/image scans, secrets, data retention, HTTPS and abuse limits |
| Reliability | OPEN | Measured load against stated SLOs, backups restored, monitoring, incident response and rollback |
| UX and accessibility | OPEN | Actual device/browser inspection, bilingual and keyboard accessibility review |
| Staging and hosting | OPEN | Approved domain, infrastructure, region, budget and deployment target, isolated staging |
| Production authorization | OPEN | Explicit reviewed go/no-go; no public alerts or clinical claims |

Order: verify current CI; close missing test coverage and identity/data gates; validate scientific inputs independently; stage with approved infrastructure; measure and review; only then publish a reviewed release. No deployment or merge performed by this change. No secret collection, purchases, or paid accounts.
