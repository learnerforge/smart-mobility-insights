# R&D 04 — Geospatial correctness, route matching and scale

## Executive finding

The project stores geometries in JSON fields and performs proximity checks with Python haversine calculations. This is a reasonable prototype choice, but repeated full-table scans and point-to-point approximations will become expensive and can produce incorrect route associations as data volume grows.

## Coordinate and geometry contract

- Store coordinates in GeoJSON order: `[longitude, latitude]`.
- Use WGS84 longitude/latitude for GeoJSON interchange.
- Validate coordinate ranges and reject non-finite values.
- Keep distance units explicit: metres for local proximity and kilometres for route summaries.
- Preserve the source geometry and record any simplification algorithm/tolerance.
- Never simplify the only canonical geometry used for distance calculations.

## Route corridor matching

A robust route match should calculate the shortest distance from a point to each relevant route segment, then retain the segment chainage. A midpoint-only check is not sufficient for long routes. Sampling should be based on route distance, not only array index, because GeoJSON vertex density varies.

For each candidate, retain:

- source feature ID;
- nearest route segment;
- lateral offset in metres;
- chainage from route origin;
- route direction/side if inferable;
- matching algorithm version.

A match should be rejected or flagged when its lateral offset exceeds the configured corridor threshold.

## Spatial indexing options

| Option | Advantages | Trade-offs |
|---|---|---|
| Bounding-box prefilter + haversine | Minimal migration; suitable for small datasets | Approximate; still scans candidate records |
| SQLite R-Tree | Efficient bounding-box candidate search | Requires careful synchronization and query implementation |
| PostGIS | Mature spatial indexes and geometry operations | Operational complexity and migration cost |
| External geospatial service | Offloads some processing | Provider dependency, limits and data governance |

Recommended evolution: first add a bounding-box prefilter and route-distance sampling; benchmark; then consider SQLite R-Tree or PostGIS based on measured query volume and latency. Do not migrate databases solely for architectural fashion.

## Geometry simplification and map delivery

Use separate geometry representations:
- canonical geometry for calculations;
- simplified display geometry for map rendering;
- optional tile/vector-tile delivery for large national datasets.

Simplification tolerance should be zoom-aware. API responses should support highway filtering and pagination or viewport bounding boxes rather than sending every feature to every browser. Cache immutable national highway geometry with a dataset version/hash.

## Numerical and edge-case tests

- identical points and antimeridian-adjacent points;
- high latitudes and long route segments;
- empty, malformed and multi-line geometries;
- points close to a segment but far from its vertices;
- two carriageways running in parallel;
- route crossing a plaza cluster;
- route geometry with sparse versus dense vertices.

## Performance acceptance criteria

Set explicit budgets before optimization, for example p95 response latency and maximum candidate count on a representative seeded database. Benchmark the same query before and after indexing. Avoid claiming scalability without published dataset size, hardware, query mix and measured results.

## Sources

- [GeoJSON specification — RFC 7946](https://www.rfc-editor.org/rfc/rfc7946)
- [OSRM HTTP API](https://project-osrm.org/docs/v5.24.0/api/)
