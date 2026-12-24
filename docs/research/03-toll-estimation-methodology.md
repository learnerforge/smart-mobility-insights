# R&D 03 — Toll estimation and FASTag semantics

## Executive finding

The current FASTag calculation aggregates historical `amount_collected / vehicle_count` by plaza and applies a proximity weight and vehicle multiplier. This is a historical revenue-per-vehicle proxy. It is not necessarily the current tariff for a specific vehicle class, direction, journey, concession or date.

The README should describe this result as an indicative historical estimate, not an official toll quote.

## Separate the concepts

The future model should expose three distinct values:

1. **Official tariff:** published rate for the relevant plaza, vehicle class, direction and effective date, when a verifiable source exists.
2. **Historical FASTag average:** aggregate amount divided by transaction count for a defined period and population.
3. **Fallback estimate:** an explicitly configured approximation used when neither of the above is available.

Never silently substitute one value for another. The response should include `pricing_basis`, `source_period`, `vehicle_class_match`, `confidence` and `is_official_quote`.

## Methodology risks to resolve

- Aggregated collection divided by vehicle count can be affected by vehicle mix, exemptions, return journeys, passes, discounts and reporting definitions.
- A generic vehicle multiplier does not prove alignment with actual National Highways Authority of India tariff classes.
- A proximity match within a corridor can include a plaza on a nearby parallel road or the opposite carriageway.
- A fixed search radius can miss plazas on complex interchanges or include plazas not traversed by the route.
- Weighting a tariff proxy by distance reduces the amount rather than representing a physical toll rule.
- Sorting plazas by distance to the route is not the same as sorting by route chainage.
- De-duplication by geographic proximity can merge distinct plazas at adjacent carriageways or interchanges.

## Recommended route-plaza association

For each plaza candidate:

1. Project plaza coordinates onto the route polyline.
2. Compute lateral offset and route chainage (distance from route start).
3. Require a configurable corridor threshold and verify direction/side where data permits.
4. Group only records sharing a stable plaza identifier or strong identity evidence.
5. Order matched plazas by chainage.
6. Calculate the tariff only when an authoritative rate and matching vehicle class are available.
7. Otherwise show the historical average as a separate indicative figure.

The result should include matched plaza IDs, route chainage, lateral offset, tariff source and period. The UI must make uncertainty visible.

## Calibration and reconciliation

Compare model output with a manually curated set of published toll schedules and real trip receipts, ensuring the comparison uses matching vehicle classes and travel dates. Report:

- exact match rate where official rates exist;
- absolute and percentage error;
- false-positive plaza match rate;
- missed-plaza rate;
- error by vehicle class and route length.

Do not tune proximity weights merely to reduce aggregate error if that hides systematic plaza-matching mistakes.

## Acceptance criteria

- The API never labels a historical FASTag average as an official current toll.
- Vehicle class and effective date are part of the tariff lookup key.
- Plaza results are ordered by route chainage.
- Tests cover parallel roads, opposite carriageways, clustered plazas, no data and stale data.
- Fallback estimates are clearly identified and their assumptions are visible.

## Sources

- [NPCI — NETC product statistics](https://www.npci.org.in/product/netc/product-statistics)
- [OGD Platform India — FAQs](https://data.gov.in/faqs)
