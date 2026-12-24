# R&D 01 — Data governance, provenance and reproducibility

## Executive finding

The application combines government-derived records, local seed data, user reports and external API responses. These data classes have different authority, update cadence and permissible uses. A single table or dashboard should not imply that they are equally current or equally authoritative.

The README describes eleven integrated datasets and seeded record counts. Those counts are repository/demo-state claims, not evidence that upstream sources are currently synchronized. The NETC parser module also contains sample records, so sample fixtures must not be represented as fresh NPCI observations without a verifiable source and retrieval timestamp.

## Required data contract

Every imported dataset should have a registry entry with:

| Field | Meaning |
|---|---|
| `dataset_key` | Stable internal identifier |
| `publisher` | Responsible ministry, agency or platform |
| `source_url` | Canonical source or resource URL |
| `source_resource_id` | OGD resource/API identifier where applicable |
| `license` | Explicit license or terms; unknown must remain unknown |
| `geography` | India, state, district, toll plaza or route segment |
| `time_granularity` | Daily, monthly, fiscal-year, annual or static |
| `observed_period` | Period represented by the data |
| `retrieved_at` | UTC timestamp of successful retrieval |
| `published_at` | Publisher's publication/update timestamp, if available |
| `content_hash` | SHA-256 of the downloaded source payload |
| `parser_version` | Version/revision of the transformation |
| `row_count` | Rows accepted, rejected and deduplicated |
| `quality_status` | Validated, partial, stale, failed or quarantined |

Keep source period separate from retrieval time. A 2023-24 fiscal-year record retrieved today is still historical data.

## Ingestion lifecycle

1. Discover the resource and inspect its metadata before downloading.
2. Persist the raw response unchanged in an immutable staging area.
3. Record source URL, retrieval time, response status, content hash and license.
4. Parse into typed records; reject invalid coordinates, dates, units and impossible values.
5. Produce a validation report with accepted, rejected, duplicate and missing counts.
6. Load validated records in a database transaction or idempotent upsert.
7. Publish a dataset freshness state and the source period to the UI/API.
8. Retain the previous successful snapshot if a new import fails.

Never silently convert a failed fetch into a successful empty dataset. An empty result can mean a valid zero-row response, a schema change, a network failure or an upstream outage; these states must remain distinguishable.

## Quality controls

- Validate latitude in [-90, 90] and longitude in [-180, 180].
- Validate non-negative counts and amounts, while allowing documented exceptions.
- Validate percentage fields in [0, 100].
- Require explicit units and currency for numeric amounts.
- Check uniqueness using source identifiers plus the relevant period.
- Detect unexpected row-count changes and schema drift.
- Compare period coverage with the publisher's stated frequency.
- Preserve missing values as missing; do not coerce unknown values to zero.
- Store the original field names and a documented transformation map.

## Provenance and licensing

The OGD Platform's guidance emphasizes machine-readable formats and meaningful metadata, including source, methodology, frequency and granularity. The Government Open Data License requires attribution to the provider and source, including a URL/URI/DOI. Each dataset should therefore carry a citation and license record through ingestion and display.

Do not assume that every government dataset, third-party API response, map tile or geocoding result shares the same license. Record the actual terms for each source.

## Acceptance criteria

- A dataset page or API response exposes publisher, source link, period, last retrieval and quality state.
- Re-running an import with an unchanged source payload creates no duplicate records.
- A failed import leaves the previous valid snapshot available and marks the latest attempt failed.
- Every imported row can be traced to a source resource and parser revision.
- Tests cover missing columns, renamed columns, malformed values, duplicate records and empty-but-valid responses.

## Sources

- [OGD Platform India — Help](https://data.gov.in/help)
- [OGD Platform India — FAQs](https://data.gov.in/faqs)
- [Government Open Data License - India](https://data.gov.in/Godl)
- [NPCI — NETC product statistics](https://www.npci.org.in/product/netc/product-statistics)
