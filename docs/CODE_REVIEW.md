# Documentation-led code review

**Repository:** `learnerforge/smart-mobility-insights`  
**Reviewed ref:** `main` at `bd3f586792cdf81807695ec2790fed772437df8d`  
**Review type:** Static source inspection; no application code changed and no test suite executed in this documentation-only pass.

## Summary

The project has a useful prototype foundation: a Django application, route-planning service modules, data import commands, tests, and a map-oriented frontend. The principal risk is semantic overstatement: the UI and README can lead readers to interpret heuristic or historical estimates as current operational truth.

## Findings

### P1 — Traffic estimate can be mistaken for live traffic

**Evidence:** `insights/traffic.py` derives a time factor from the current clock and counts congestion logs around the origin-destination midpoint. It does not ingest observed speed measurements or match incidents to each route segment. The routing adapter calls OSRM for route geometry and duration.

**Impact:** An ETA may look live or route-aware despite being based on coarse heuristics and seeded records. Midpoint matching can miss incidents along long routes.

**Recommendation:** Return estimate type, data freshness and confidence; distinguish baseline route duration from observed traffic; match observations to route segments. See [R&D 02](research/02-traffic-and-eta-reliability.md).

### P1 — FASTag average is not an official tariff

**Evidence:** `insights/toll_calc.py` aggregates historical collection amount divided by vehicle count, applies a distance weight and a configured vehicle multiplier.

**Impact:** Revenue per vehicle can differ from the applicable tariff because of vehicle mix, exemptions, discounts, passes and period-specific effects. The proximity weight further changes the estimate without representing a published toll rule.

**Recommendation:** Separate official tariffs, historical averages and fallback estimates in both API semantics and UI. See [R&D 03](research/03-toll-estimation-methodology.md).

### P1 — External-provider limits are not application-wide

**Evidence:** `insights/routing.py` keeps a process-local Nominatim timestamp and throttles forward geocoding only. Reverse geocoding is not covered by that limiter. `insights/weather.py` uses a process-local cache.

**Impact:** Multiple workers can exceed shared provider limits; provider outages and rate limits can degrade route planning.

**Recommendation:** Shared rate limiting, configurable providers, bounded retries, circuit breakers and cache metadata. See [R&D 05](research/05-external-provider-resilience.md).

### P2 — Plaza matching and ordering are approximate

**Evidence:** `insights/toll_calc.py` samples route vertices by list index, searches plazas by minimum distance to sampled points, de-duplicates by geographic proximity and sorts the output by lateral distance rather than route chainage.

**Impact:** Parallel carriageways and nearby plazas can be misclassified; returned plaza order may not represent traversal order.

**Recommendation:** Project plaza coordinates onto route segments, calculate lateral offset and chainage, then order by chainage. See [R&D 04](research/04-geospatial-correctness-and-scale.md).

### P2 — Dataset freshness and provenance are not first-class

**Evidence:** Dataset modules and seed commands exist, but the inspected model/README do not establish a common dataset registry carrying source resource ID, retrieval time, source period, content hash and validation state. NETC parser code includes sample data.

**Impact:** Users may confuse historical/sample content with current publisher data, and failed ingestion may be difficult to distinguish from valid empty results.

**Recommendation:** Add a dataset registry, immutable staging, idempotent ingestion and explicit freshness metadata. See [R&D 01](research/01-data-governance-and-provenance.md).

### P1 — Security policy is still a template

**Evidence:** `SECURITY.md` lists unrelated supported versions (5.1.x, 5.0.x, 4.0.x) and generic placeholder vulnerability-reporting instructions.

**Impact:** Reporters have no actionable disclosure route or response expectations.

**Recommendation:** Replace the template with an accurate support policy and private reporting instructions. See [R&D 06](research/06-production-security-and-operations.md).

### P2 — Production secret fallback is unsafe as a deployment default

**Evidence:** `mobility/settings.py` contains a development placeholder default for `DJANGO_SECRET_KEY`. Secure settings are conditionally enabled when DEBUG is false, but the application does not fail fast when the placeholder remains configured.

**Impact:** An operator could deploy with a known insecure secret if environment configuration is incomplete.

**Recommendation:** Validate production secrets at startup and add deployment-check coverage. See [R&D 06](research/06-production-security-and-operations.md).

## Review limitations

- This is a static review of the accessible source snapshot.
- Runtime behavior, current production deployment, provider quotas, database contents and real-world accuracy were not independently verified.
- No existing pull request was available in this fork at review time; therefore no GitHub pull-request review event can truthfully be reported.
- Findings should be converted into implementation PRs only after maintainers confirm intended product behavior.
