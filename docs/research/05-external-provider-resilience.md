# R&D 05 — External API resilience and service-policy compliance

## Executive finding

The application depends on Nominatim, OSRM and OpenWeather. These providers have different availability, usage policies, data freshness and licensing conditions. A public demo endpoint must not be treated as an unlimited production service.

The current Nominatim limiter is process-local and applies to forward geocoding; it does not coordinate multiple workers and does not protect reverse geocoding. A generic User-Agent is present, but a production identity and attribution strategy are still needed. Weather caching is process-local, so each worker can independently call the provider.

## Provider abstraction

Define a provider contract for each capability:

- `geocode(query)`
- `reverse_geocode(latitude, longitude)`
- `route(origin, destination, options)`
- `weather(latitude, longitude)`

Each adapter should return normalized data plus provider name, request timestamp, source timestamp if available, attribution, cache state and confidence. The application service layer should not depend on provider-specific response fields.

## Resilience controls

- Set explicit connect and read timeouts.
- Retry only transient failures (timeouts, selected 5xx and rate limits) with exponential backoff and jitter.
- Respect `Retry-After` where supplied.
- Do not retry invalid requests or authentication failures blindly.
- Add circuit breakers and bounded concurrency for providers.
- Cache successful geocoding responses by normalized query and locale.
- Cache route responses by coordinates and routing options with a policy-appropriate TTL.
- Cache weather by rounded coordinates and provider observation time.
- Keep stale cache entries available only with a clear stale marker.
- Do not cache a failure as a valid empty response.
- Add provider-level metrics: request count, latency, status, timeout, rate-limit and cache-hit rate.

## Nominatim requirements

The public Nominatim service policy specifies an absolute maximum of one request per second, a valid identifying User-Agent or Referer, attribution, and the ability to switch services. It also recommends caching and warns against heavy or distributed use.

The current in-process sleep is not a shared application-wide rate limiter. A production deployment with multiple workers needs a shared limiter or a provider with an appropriate service agreement. Add contact details to the application identity and expose provider configuration so service migration does not require a code release.

## OSRM requirements

Treat the public OSRM demo server as a demonstration/testing dependency unless a suitable service agreement or self-hosted deployment is arranged. Put the base URL, profile and timeout in configuration. Support an alternate routing provider and document attribution and usage constraints. Distinguish road-network routing duration from live traffic.

## Weather requirements

Load the API key at runtime from environment configuration, not a module-import snapshot where settings changes require process restart. Treat missing key, quota exhaustion, timeout and malformed response as separate provider states. Weather should be an additive signal with a bounded impact and must not imply road closure or safety status.

## Failure semantics

| Provider state | Expected behavior |
|---|---|
| Success | Return normalized result with freshness metadata |
| Timeout/5xx | Retry within bounded budget, then use cache/fallback |
| Rate limited | Respect retry guidance; serve cache if safe |
| Invalid request | Return actionable validation error; no retry |
| Credential/quota failure | Mark provider unavailable; alert operator |
| No cached data | Use a clearly labelled local fallback or return unavailable |

## Acceptance criteria

- Provider URLs and credentials are configurable.
- Rate limits are enforced across all application workers.
- Provider errors are observable and do not masquerade as zero-valued data.
- Cache freshness and stale fallback are visible in responses.
- A provider can be replaced without rewriting business logic.
- Attribution is visible in the UI and documentation.

## Sources

- [Nominatim usage policy](https://operations.osmfoundation.org/policies/nominatim/)
- [OSRM HTTP API](https://project-osrm.org/docs/v5.24.0/api/)
- [OpenWeather API documentation](https://openweathermap.org/api)
