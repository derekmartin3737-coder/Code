# Pricing

## Product ladder

### Free scan

Price: **$0**

Use the public repo, CLI, and GitHub Action for:

- core deterministic transforms
- manual-review findings
- JSON migration report
- diff preview
- demo fixture and public docs

The point of the free tier is qualification and trust. A buyer should know
whether the repo is a fit before paying.

### One-time edge-case pack

Launch target: **$299 per team**

What it adds:

- wider edge-case coverage
- more SQLAlchemy pattern presets
- richer reports and rollout checklists
- manager-facing migration summary
- enterprise-safe docs/templates

What the buyer is really paying for:

- fewer repetitive manual fixes
- clearer unsupported buckets
- tighter rollout confidence

### Async migration review

Launch target: **$1,500 fixed scope**

What it includes:

- one bounded repo triage pass
- unsupported-pattern map
- risk notes
- next-step checklist
- async response inside the published support boundary

What it does not include:

- open-ended consulting
- full application debugging
- guaranteed full migration ownership

## Why the split works

Free spreads because it is genuinely useful and easy to prove.

Paid differentiates on:

- wider coverage
- better presets
- better reporting
- better docs/templates
- bounded human help where it actually matters

That keeps the repo public and useful without giving away the entire revenue
engine.

## Who should not buy this

Do not buy if:

- you have not run the free scan yet
- your repo needs a full custom migration service
- your repo depends on unsupported patterns being auto-rewritten today
- you expect the paid pack to guarantee a passing application without manual
  review

## What happens if validation fails

If a migration run fails validation, the result is a failed migration run. The
tool should report that clearly instead of pretending the migration succeeded.

That means the buyer still gets useful information:

- what changed
- what was unsupported
- which validation phase failed

But it does not count as a quiet success.

## What the paid pack does not cover

The paid pack still does not promise:

- full `Query` to `select()` migration coverage
- transaction-semantics decisions for legacy execution paths
- async SQLAlchemy migration
- custom framework wrappers that hide SQLAlchemy internals
- full-service debugging of application-specific failures
