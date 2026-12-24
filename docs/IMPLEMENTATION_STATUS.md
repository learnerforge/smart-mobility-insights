# Implementation status

Last updated: 2026-12-24

This file records what has actually been implemented on the current development branch. It is not a claim that the prototype is production-ready.

## Delivered in this development cycle

### Product and data truth
- Added `docs/DATA_PROVENANCE.md` with dataset-by-dataset source classification and minimum future ingestion metadata.
- Corrected README claims that previously described bundled/generated sample records as live or verified government extracts.
- Added visible sample-data disclosure to the route planner and the mobility intelligence dashboard.
- Made synthetic FASTag fixture generation reproducible across Python processes using a stable SHA-256 seed.

### Routing and user-submitted data
- Added finite-number and geographic-range validation for route coordinates.
- Added vehicle-type allowlist validation and structured invalid-JSON handling.
- Rejects successful-looking route responses when the provider returns no usable route.
- Persists the route selected by the route-comparison recommendation instead of always persisting the first provider alternative.
- Removed route-search writes to `CongestionLog`; a user asking for a route is not a traffic observation.
- Uses only recent congestion observations for route estimates and incorporates the recorded severity level rather than treating every row as an equal count.
- Validates road-condition report coordinates, types, severity, road name and description length before persistence.
- Validates trip-history pagination and radius-filter parameters; spatial search radius is consistently interpreted in kilometres.
- Sanitizes external geocoder errors returned to clients.
- Applies one-request-per-second Nominatim pacing within a single application process for both forward and reverse geocoding.

### Runtime configuration
- Reads the optional OpenWeather key through Django configuration so a project `.env` file is respected.
- Fails fast when `DEBUG=False` and the known insecure fallback Django secret is still configured.
- Creates the configured log directory before Django initializes its file logger.
- Uses the configured Asia/Kolkata timezone for peak-hour calculations.

### Analytics and verification
- Added authenticated `/insights/` dashboard with six chart panels, year/state filters and responsive layouts.
- Reuses existing API endpoints; no new analytics dependency or database migration was introduced.
- Added Django CI for system checks, migration-drift checks and the test suite.
- Added regression tests for route validation, recommended-route persistence, no synthetic congestion writes, failed FASTag refresh preservation, deterministic fixtures, dashboard authentication/rendering, road-condition payload validation, spatial radius units, pagination bounds and FASTag fiscal-year filtering.

## Remaining engineering gates

These items are intentionally not marked complete:

1. **Verified source ingestion:** connect exact official OGD/MoRTH/NPCI/MoSPI resource IDs, retain raw files and hashes, and validate licensing, units and publication periods. Current sample datasets must not be used for policy, financial or operational claims.
2. **Dataset registry:** persist source URL, publisher, licence, source period, retrieval time, schema/parser version, content hash, accepted/rejected counts and import run status.
3. **Route-corridor matching:** replace endpoint/midpoint proximity heuristics with route chainage, lateral distance and direction-aware matching for toll plazas and road conditions.
4. **Official toll tariffs:** add vehicle class, plaza, effective date and source-backed tariff schedules. Historical averages are not legal tariff quotes.
5. **Live traffic:** integrate a licensed timestamped traffic provider or clearly remain in heuristic mode. Seeded observations expire and route searches are not observations.
6. **Provider resilience:** shared cross-process Nominatim rate limiting, retry/backoff policy, cache freshness states, circuit breakers and a supported routing-provider deployment plan.
7. **Production deployment:** move from SQLite to a production database, configure trusted proxy/security headers, secret rotation, backup/restore, monitoring and deployment-specific static asset hosting.
8. **End-to-end verification:** run browser tests against supported desktop/mobile sizes and test external-provider failures with controlled fixtures.

## Verification boundary

GitHub Actions is configured to run Django system checks, migration drift checks and automated tests on the branch and pull request. Passing those checks does not validate external source truth, live-provider availability, visual browser behavior, or production deployment configuration.
