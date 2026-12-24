# R&D 02 — Traffic intelligence and ETA reliability

## Executive finding

The current traffic calculation is a heuristic, not a live traffic feed. The inspected implementation combines a time-of-day multiplier, a count of congestion records near the origin-destination midpoint and an optional weather adjustment. It does not consume observed vehicle speeds or traffic conditions along each route segment.

The OSRM public routing request supplies a road-network route and baseline duration. That baseline must not be labelled a live-traffic ETA. The product should distinguish route duration, modelled delay and observed live traffic.

## Proposed ETA model

`ETA_estimate = baseline_route_time + segment_delay + incident_delay + weather_delay`

This additive form is preferable to stacking opaque multipliers because each delay can be explained and calibrated. If a multiplier model is retained, document the calibration dataset and avoid double-counting correlated effects.

### Evidence hierarchy

1. **Observed live speed:** trusted traffic provider with timestamp, coverage and confidence.
2. **Recent crowd observations:** time-stamped reports with verification and decay.
3. **Historical speed profile:** weekday/time-of-day speeds learned from sufficient observations.
4. **Fallback heuristic:** existing time-of-day factor, explicitly labelled as an estimate.
5. **No evidence:** return baseline route duration and state that traffic data is unavailable.

Never manufacture live status from a seeded congestion log.

## Route-aware matching

A midpoint radius is not a route corridor. A long or curved route can pass through multiple congestion zones while its midpoint is far from them. The next implementation should:

- sample or segment the route geometry at bounded distance intervals;
- match observations to the nearest route segment, not only the route midpoint;
- include a corridor width and a maximum observation age;
- weight observations by distance, recency, source reliability and confidence;
- cap the contribution of a single reporter or duplicate event;
- expose matched observation count and freshness to the estimator.

A route-level summary should be derived from segment-level estimates so that a closure or severe incident can be localized and explained.

## Freshness and confidence

Suggested initial states (tune using observed traffic coverage):

| State | Suggested age | UI meaning |
|---|---:|---|
| Fresh | <= 10 min | Recent observation available |
| Aging | 10–30 min | Use cautiously |
| Stale | > 30 min | Do not present as current |
| Unavailable | No usable observation | Fall back to baseline/model |

These are product defaults, not universal traffic standards. Provider contracts and local validation should determine final thresholds.

Return structured metadata with every ETA: `estimate_type`, `baseline_seconds`, `added_delay_seconds`, `traffic_source`, `observed_at`, `confidence` and `limitations`.

## Validation plan

Build a historical replay set with origin/destination, departure time, route, observed travel duration and data provenance. Compare predictions against actual duration using:

- mean absolute error (MAE);
- median absolute percentage error, with safeguards for near-zero values;
- error by city, road class, time band and weather condition;
- calibration plots for confidence bands;
- coverage: proportion of routes for which fresh observations exist.

Do not claim improved ETA accuracy until a held-out time period and multiple cities show measurable improvement over the OSRM baseline.

## Acceptance criteria

- API and UI distinguish baseline, heuristic and live-observation estimates.
- Seed data never receives a live badge.
- Stale or missing traffic data triggers an explicit fallback.
- A route with an incident away from its midpoint still receives a segment-level impact.
- A replay benchmark reports baseline and candidate error with dataset dates and sample size.

## Sources

- [OSRM HTTP API](https://project-osrm.org/docs/v5.24.0/api/)
- [Nominatim usage policy](https://operations.osmfoundation.org/policies/nominatim/)
