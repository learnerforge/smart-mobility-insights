# R&D 06 — Production security, privacy and operations

## Executive finding

The Django settings include several useful controls, including secure cookies and HTTPS/HSTS behavior when debug mode is disabled. However, the current settings also contain a development fallback secret key, file logging to a path that may not exist, and a SQLite-only database configuration. The security policy is an unmodified template and lists unrelated version numbers.

This document defines the operational requirements; it does not claim that the application currently satisfies them.

## Security baseline

- Require a high-entropy secret key from deployment secrets; fail startup if the production key is missing or equals a known placeholder.
- Keep DEBUG disabled in production and define explicit ALLOWED_HOSTS and CSRF_TRUSTED_ORIGINS.
- Run `python manage.py check --deploy` against the actual deployment configuration.
- Configure trusted proxy headers only when the proxy is controlled and correctly sanitizes forwarded headers.
- Review session and CSRF cookie settings, HSTS rollout and TLS termination.
- Keep Django and dependencies on supported patch releases; pin and audit dependencies.
- Use least-privilege database and deployment credentials.
- Protect admin accounts with strong authentication and restricted access.
- Avoid logging passwords, session identifiers, API keys, precise user locations or raw personal data.
- Add rate limits to authentication, geocoding and report-submission endpoints.
- Review CSRF protection, authorization checks and ownership checks for every state-changing endpoint.

## Location and user-report privacy

Origin/destination coordinates, trip history and road-condition reports can reveal sensitive movement patterns. Define retention periods, purpose limitation, deletion behavior and access controls before collecting real user data. Aggregate analytics should avoid exposing individual trip histories. User-submitted reports should be validated and moderated; auto-verification based only on report count is vulnerable to coordinated or duplicate submissions.

## Database and backup operations

SQLite is suitable for a small single-instance prototype. Before multi-worker or write-heavy production use, benchmark write contention and backup/restore behavior. Define:
- automated backups and retention;
- restore drills with measured recovery time;
- migration rollback and forward-fix strategy;
- integrity checks and disk-space alerts;
- database encryption and storage access controls appropriate to the host.

Do not commit production database files, user data, secrets or provider credentials.

## Logging and observability

Use structured logs with request IDs and provider names. Monitor:
- request latency and error rate by endpoint;
- provider latency, failures, quotas and cache hits;
- data-import success, row counts, age and validation failures;
- ETA/toll fallback frequency;
- database size, backup age and restore test status.

Define an operator runbook for provider outages, stale datasets, database restore, credential rotation and security incidents.

## Deployment gates

Before production:
1. Run Django deployment checks.
2. Verify HTTPS, host validation and secure cookies from the deployed environment.
3. Verify secret/key handling and absence of committed credentials.
4. Run authentication, authorization, CSRF and rate-limit tests.
5. Complete a backup restore drill.
6. Verify logging redaction and operational alerts.
7. Publish privacy, data-source and attribution notices.

## Acceptance criteria

- No placeholder secret key can be used in production.
- Security policy identifies the actual supported release line and a private reporting route.
- A tested backup can be restored into a clean environment.
- Sensitive values are redacted from logs.
- Every user-specific API is checked for authentication, authorization and object ownership.
- Production readiness is based on deployed checks and evidence, not settings-file inspection alone.

## Sources

- [Django 5.2 deployment checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/)
- [Django security documentation](https://docs.djangoproject.com/en/5.2/topics/security/)
- [OWASP Application Security Verification Standard](https://owasp.org/www-project-application-security-verification-standard/)
