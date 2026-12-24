# Research and engineering dossier

This documentation-only workstream audits the Smart Mobility Insights prototype and defines an evidence-based path toward a dependable mobility decision-support system.

## Scope and evidence rules

- Audited repository: [learnerforge/smart-mobility-insights](https://github.com/learnerforge/smart-mobility-insights), branch `main`.
- Application stack observed: Django 5.2, SQLite, Leaflet, Chart.js, OSRM, Nominatim, OpenWeather and data.gov.in-related ingestion.
- This change set modifies Markdown files only. It does not change application code, dependencies, database schema, data files or runtime behavior.
- Existing seeded/demo records and historical aggregates are not to be described as live observations.
- Recommendations are design proposals until implemented and verified by tests.

## Research tracks

| Track | Research | Principal output |
|---|---|---|
| 01 | [Data governance and provenance](research/01-data-governance-and-provenance.md) | Dataset registry, freshness, validation and lineage contract |
| 02 | [Traffic and ETA reliability](research/02-traffic-and-eta-reliability.md) | Honest ETA semantics, time-dependent model and calibration plan |
| 03 | [Toll estimation](research/03-toll-estimation-methodology.md) | Separation of official tariffs from historical FASTag averages |
| 04 | [Geospatial correctness and scale](research/04-geospatial-correctness-and-scale.md) | Route corridor matching, spatial indexing and geometry handling |
| 05 | [Provider resilience](research/05-external-provider-resilience.md) | API policy compliance, caching, retries and provider abstraction |
| 06 | [Production security and operations](research/06-production-security-and-operations.md) | Deployment controls, privacy, backups and observability |

## Review and delivery

- [Code review](CODE_REVIEW.md): findings grounded in the inspected implementation.
- [Roadmap](ROADMAP.md): staged implementation sequence and acceptance gates.
- [Security policy](../SECURITY.md): vulnerability reporting and supported-version policy.

## Recommended engineering loop

1. Confirm a finding against the current source and a reproducible test case.
2. Convert it into a small issue with impact, expected behavior and acceptance criteria.
3. Implement the smallest safe change in a focused pull request.
4. Run unit, integration, data-contract and deployment checks.
5. Record evidence, limitations and rollback behavior in documentation.
6. Reassess the finding after deployment using telemetry and real-world validation.

## Source references

- [Open Government Data Platform India: help and data quality guidance](https://data.gov.in/help)
- [Government Open Data License - India](https://data.gov.in/Godl)
- [OGD Platform FAQs and metadata guidance](https://data.gov.in/faqs)
- [NPCI NETC product statistics](https://www.npci.org.in/product/netc/product-statistics)
- [Nominatim usage policy](https://operations.osmfoundation.org/policies/nominatim/)
- [Django 5.2 deployment checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/)
