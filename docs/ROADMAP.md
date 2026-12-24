# Engineering roadmap

This roadmap converts the six research tracks into a staged implementation cycle. It is deliberately ordered by correctness and trust before additional features.

## Stage 0 — Product truth and contracts

- [ ] Label current route duration as baseline routing duration.
- [ ] Label traffic as heuristic unless a timestamped observation source is attached.
- [ ] Label FASTag-derived values as historical indicative averages.
- [ ] Add data-source, period and freshness descriptions to the relevant screens.
- [ ] Remove unsupported "real-time" wording where it implies live traffic.

**Exit gate:** A user can tell what is observed, historical, estimated, seeded or unavailable.

## Stage 1 — Data reliability

- [ ] Define a dataset registry and provenance schema.
- [ ] Add raw-response staging and content hashes.
- [ ] Make imports idempotent and transactional.
- [ ] Add schema and domain validation reports.
- [ ] Distinguish valid empty results from network, parsing and schema failures.
- [ ] Add source-period and retrieval-time metadata.

**Exit gate:** Every imported record set is traceable and a failed refresh cannot erase the last valid snapshot.

## Stage 2 — Route and toll correctness

- [ ] Add route-segment corridor matching.
- [ ] Calculate route chainage and lateral offsets.
- [ ] Match traffic/road-condition observations by route segment.
- [ ] Separate official tariff data from historical FASTag averages.
- [ ] Add vehicle-class and effective-date tariff lookup.
- [ ] Expose estimate basis and uncertainty in API responses.

**Exit gate:** Tests cover parallel roads, opposite carriageways, stale observations, missing tariffs and route ordering.

## Stage 3 — Provider reliability

- [ ] Introduce provider adapters and configurable base URLs.
- [ ] Add shared Nominatim rate limiting and attribution.
- [ ] Add bounded retries, jitter, circuit breakers and timeouts.
- [ ] Add shared cache with explicit stale states.
- [ ] Define an operational policy for public OSRM usage or deploy a managed/self-hosted routing service.

**Exit gate:** Provider outages degrade gracefully without being presented as valid zero-data responses.

## Stage 4 — Performance and production operations

- [ ] Benchmark representative route and map-overlay requests.
- [ ] Add spatial prefilters/indexing based on measured bottlenecks.
- [ ] Add viewport-based highway queries or tiled delivery.
- [ ] Add structured logs, metrics and alerts.
- [ ] Add backup automation and a tested restore procedure.
- [ ] Complete Django deployment checks and security review.

**Exit gate:** Published latency, error-rate, freshness and recovery objectives are met in a repeatable deployment.

## Stage 5 — Evidence-based intelligence

- [ ] Build a historical route replay dataset with provenance.
- [ ] Benchmark baseline ETA against actual trip durations.
- [ ] Calibrate traffic estimates on held-out periods and cities.
- [ ] Evaluate toll estimates against official tariff schedules and matched receipts.
- [ ] Publish coverage, error, confidence and known limitations.

**Exit gate:** No accuracy claim is published without a reproducible benchmark and a clear evaluation period.

## Pull-request discipline

- One coherent concern per PR.
- Include tests and before/after evidence for behavior changes.
- Do not combine schema migrations, provider swaps and frontend redesign in one change.
- Require review of data semantics and privacy impact for location-related changes.
- Update the relevant research document when implementation decisions diverge from the proposal.
