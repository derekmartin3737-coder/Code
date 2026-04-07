# Support Scope

Last updated: 2026-04-06

`sa20-pack` support is intentionally bounded.

## Free support

Free support is limited to:

- clarifying published docs
- clarifying current supported scope
- clarifying current unsupported patterns

Free support does not include custom repo debugging.

## Paid async support

Paid async support is for bounded migration triage, not open-ended consulting.

Launch scope should be treated as:

- one named repo or one clearly bounded code slice
- a fixed deliverable
- a fixed response window
- async only unless a different product explicitly says otherwise

## Out of scope

- full application debugging
- infrastructure support
- database/data migration execution
- deployment ownership
- on-call style support
- private environment access
- regulated-data handling without a separate formal process

## Security boundary

Do not send secrets, production credentials, or regulated data in ordinary
support requests.

## Best way to request support

Send:

- order reference
- SQLAlchemy version details
- report excerpt
- the unsupported pattern or validation failure
- a minimal sanitized repro if available
