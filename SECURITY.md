# Security Policy

## Supported versions

This repository is a prototype and does not currently publish tagged production releases or a formal long-term support schedule. Security fixes should target the latest maintained default branch. Older commits and untagged snapshots are not guaranteed to receive backports.

| Version / line | Security support |
|---|---|
| Latest default-branch revision | Best-effort review and fixes |
| Older commits / forks | No guaranteed support |
| Unreleased experimental branches | No guaranteed support |

Update this table when the project begins publishing versioned releases.

## Reporting a vulnerability

Do not publish exploitable details, credentials, personal data or proof-of-concept payloads in a public issue.

Use GitHub's **Report a vulnerability** function on the repository's Security tab, if enabled, to submit a private vulnerability report to the maintainers. If private vulnerability reporting is unavailable, contact the repository owner through a verified GitHub profile channel and request a private disclosure route before sharing technical details.

Please include:
- affected commit or release;
- affected component and deployment assumptions;
- impact and realistic attack prerequisites;
- concise reproduction steps that do not access third-party data;
- suggested mitigation, if known.

## Response expectations

This project does not yet publish a formal security-response SLA. Maintainers should acknowledge a report, confirm whether it is reproducible, agree on coordinated disclosure timing and communicate remediation status privately. Do not assume that silence means a report has been accepted or fixed.

## Scope and safe testing

Only test systems and accounts you own or have explicit authorization to assess. Avoid denial-of-service testing, destructive actions, accessing other users' trip/location data, or exfiltrating secrets. Stop testing and report immediately if sensitive data is exposed.

## Security maintenance

Before production deployment, review the [Django 5.2 deployment checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/) and the repository's [production security and operations research](docs/research/06-production-security-and-operations.md).
