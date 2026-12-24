# Data provenance, quality and limitations

Last reviewed: 2026-12-24

This repository is a prototype. A dataset being stored in a Django model does not establish that it was retrieved from, validated by, or endorsed by the organisation named in an earlier project description.

## Current data inventory

| Dataset | Current implementation | Trust classification | Work required before analytical use |
|---|---|---|---|
| FASTag transactions | `insights/datasets/fastag.py` generates monthly rows from a hard-coded plaza list using deterministic-looking arithmetic based on Python's process-randomized `hash()`. | Synthetic demonstration data. Not observed transaction data. | Replace generator with a documented official extract; preserve source URL, publication date, retrieval timestamp, licence, raw-file hash, unit and schema version. |
| Toll plaza locations | Hard-coded list in `fastag.py`; seed command creates plaza rows from it. | Unverified reference data. | Reconcile identifiers, coordinates, direction, operating status and plaza ownership with an authoritative source. |
| National highways | `nh_geospatial.py` downloads a third-party GitHub release GeoJSON. | Third-party mirror; source provenance and update date are not verified by this application. | Record upstream commit/release, file hash, licence and official cross-check; validate geometry and CRS. |
| Road accident, road-user and collision records | Bundled sample arrays in `road_accidents.py`. | Sample/demo data. | Connect to exact MoRTH source resources and retain original tables and definitions. |
| Road statistics | Bundled values in `road_statistics.py`. | Sample/demo data. | Connect to the exact MoRTH publication/table; validate years, categories, units and totals. |
| NETC processing, uptime and disputes | Bundled sample arrays in `netc_performance.py`. | Sample/demo data. | Obtain traceable NPCI/OGD resources and confirm definitions, coverage and publication period. |
| Economic Survey | Bundled sample records in `economic_survey.py`. | Sample/demo data until individually reconciled. | Link each value to the exact Economic Survey table, fiscal year, unit and page. |
| Congestion and road conditions | Seed/demo rows plus user-submitted reports. | Mixed provenance; user reports are not official incident feeds. | Preserve source type, observation time, verification state, reporter confidence and expiry policy. |
| Route geometry and baseline duration | Public OSRM service response. | External routing-provider output, subject to provider coverage and terms. | Record provider, retrieval time, profile and route response metadata. |
| Weather | Optional OpenWeather current-weather endpoint. | External observation when configured; unavailable otherwise. | Record observation timestamp, coordinates, provider response status and cache age. |

## Important calculation boundary

The route planner currently uses locally seeded transaction rows to compute a per-plaza average amount per vehicle. Those rows are synthetic demonstration values. Therefore a returned `fastag` pricing model is **not a FASTag-derived official price** and must not be used for payment, reimbursement, financial reporting or real journey budgeting. The UI now states this limitation.

The current plaza matching logic is a proximity heuristic. It does not yet prove that a plaza lies on the route, distinguish carriageway/direction, or establish a legally payable tariff. The result must be treated as illustrative only.

Traffic is also not a live feed. Time-of-day and seeded congestion inputs are heuristic adjustments. User route requests are not traffic observations and must not be inserted into the congestion dataset.

## Required ingestion contract

Every future production dataset import should persist:

1. Dataset identifier and human-readable title.
2. Publisher, source URL and exact resource identifier.
3. Licence and attribution requirements.
4. Source publication/effective period and retrieval timestamp (UTC).
5. Raw file SHA-256, byte size, media type and schema version.
6. Parser version, row counts (received, accepted, rejected) and validation errors.
7. Import status and immutable run identifier.

Imports should stage and validate data before replacing the last known-good snapshot. A failed request, parse error, schema drift or empty response must never be interpreted as a successful empty dataset or erase previously valid records.

## Source references

- Open Government Data Platform India: https://www.data.gov.in/
- Ministry of Road Transport and Highways: https://morth.nic.in/
- National Payments Corporation of India: https://www.npci.org.in/
- Ministry of Statistics and Programme Implementation: https://www.mospi.gov.in/
- OpenStreetMap Nominatim usage policy: https://operations.osmfoundation.org/policies/nominatim/
- OSRM project: https://project-osrm.org/

These links identify publisher/project portals, not proof that the current bundled rows were sourced from them.
