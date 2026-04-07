# Launch Posts

## Short Community Post

I built a narrow codemod pack for one annoying upgrade path: common
SQLAlchemy 1.4 legacy Core/ORM patterns to SQLAlchemy 2.0-safe code.

It does deterministic rewrites first, dumps unsupported patterns into a manual
review bucket, and then runs repo validation instead of pretending the upgrade
"worked."

Repo includes:

- CLI
- GitHub Action
- JSON migration report
- failing-before / passing-after demo fixture

## Longer Forum Post

Most migration tooling dies in one of two ways:

1. it is too broad and becomes an unreliable "AI refactor" toy, or
2. it is too shallow and stops at regex edits.

This project goes the other direction: one painful upgrade path only,
SQLAlchemy 1.4 -> 2.0 legacy Core/ORM breakages that are structurally safe to
rewrite.

What it automates today:

- `select([..])`
- `session.query(Model).get(pk)`
- simple string relationship joins
- simple string loader options
- simple DML constructor keyword rewrites
- legacy declarative imports

What it does not fake:

- `engine.execute(...)`
- multi-hop string joins
- dotted loader paths
- removed `Query` helpers outside current coverage

Every run emits a JSON report and validates the target repo instead of stopping
at a diff.

## Repo Description

Codemod migration pack for common SQLAlchemy 1.4 -> 2.0 legacy Core/ORM
breakages, with deterministic rewrites, manual-review findings, and validation
reports.

## Demo Script

1. Show the failing fixture repo test run.
2. Run `sa20-pack fixtures/demo_repo --apply --diff --report artifacts/demo-migration-report.json`.
3. Open the report and point to:
   - transforms applied
   - zero unsupported findings
   - validation results
4. Re-run tests and show green.
5. End with the limits: `engine.execute(...)` still goes to manual review.

## Before/After Post Text

Before:

- SQLAlchemy 2.0 fixture fails on legacy `select([..])`, string loader options,
  string joins, and old DML constructor kwargs.

After:

- same repo passes after deterministic rewrites plus validation.

## FAQ For Skeptical Replies

### "Why not just use the migration guide?"

You still should. The tool exists to remove the repetitive edits and leave the
human attention for the dangerous parts.

### "Why not do full Query -> select migration?"

Because narrow and trustworthy beats broad and flaky for a first paid product.

### "Why not use AI for everything?"

Because deterministic transforms are easier to trust, easier to demo, and much
easier to support without infrastructure cost.
