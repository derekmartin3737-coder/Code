# AGENTS.md

## Mission

Build a zero-cost, repo-native codemod migration product that can become the
default tool for one painful breaking upgrade path, with deterministic
transforms first, LLM use optional only for edge cases, and a validation loop
that refuses to claim success when typecheck/build/tests fail.

## Current Decision

- Chosen target: SQLAlchemy 1.4 -> 2.0 migration pack for the highest-frequency
  legacy ORM/Core patterns.
- Product positioning: a narrow "legacy query and execution API" codemod pack,
  not a claim to fully automate every SQLAlchemy 2.0 migration.
- Reason for current bias: very high ecosystem size, painful upgrade path,
  strong buyer willingness to pay, weak existing automation compared with the
  other finalists.

## Evidence Status

- Official docs reviewed:
  - SQLAlchemy 2.0 migration guide
  - SQLAlchemy declarative mapping docs
  - ESLint flat-config migration guide and migrator announcement
  - Tailwind CSS v4 upgrade guide and v4 launch post
  - Pydantic v2 migration guide and bump-pydantic repo
  - GitHub Pages limits
  - Cloudflare Pages docs and Cloudflare Web Analytics docs
  - Lemon Squeezy getting-paid, payments, fees, and supported-countries docs
  - SBA business-structure and EIN guidance
  - IRS EIN guidance
  - Oregon business registration, assumed-business-name, and license-directory pages
  - FTC advertising and endorsement guidance
  - USPTO trademark search guidance
  - FinCEN BOI toolkit
- Public issue/discussion signal reviewed:
  - SQLAlchemy migration discussion examples
  - Tailwind upgrade issues/discussions
  - Pydantic V2 issue examples
- Install-base proxies reviewed:
  - `sqlalchemy` and `pydantic` PyPI download stats
  - `tailwindcss` npm package page
  - `eslint` npm dependents/package metadata

## Constraints

- Startup cost must remain exactly $0.
- No paid API, hosting, ads, datasets, or dev tools.
- Everything must live in a normal repository workflow.
- Deterministic transforms first; uncertain cases go to manual review.
- Every code/doc change is only "done" after local verification succeeds.

## Planned Repo Shape

- `docs/`
  - `market-selection.md`
  - `product-spec.md`
  - `pricing.md`
  - `launch-posts.md`
  - `demo.md`
- `src/sa20_pack/`
  - CLI
  - codemods
  - validation runner
  - report generator
  - fixture support
- `tests/`
- `fixtures/`
- `.github/actions/sa20-pack/`
- `.github/workflows/`

## Verification Standard

The repo should support:

- format/lint
- typecheck
- tests
- package build

And the migration runner itself should produce a structured report showing:

- files changed
- transforms applied
- unsupported/manual-review findings
- validation command results
- overall confidence

## Session Notes

- Workspace started empty and not yet initialized as a git repository.
- Python 3.12.10 is available.
- Node 22.11.0 is available.
- `uv` is not installed.
- `npm` works through `npm.cmd`.
- `mypy 1.20.0` crashed the interpreter on this machine; pinning to
  `mypy 1.11.2` fixed that.
- Windows filesystem permissions in this workspace caused repeated temp/cache
  failures. The validation runner now redirects temp, bytecode, and cache paths
  into repo-local scratch directories.

## Current State

- `docs/market-selection.md` completed with rubric, scorecard, and decision.
- `docs/product-spec.md` completed.
- `docs/max-revenue-todo.md` completed as the working revenue roadmap.
- `docs/max-revenue-todo.md` now also contains the detailed go-live checklist
  for website hosting, payments, payout access, analytics, and legal readiness.
- Static storefront pages now exist under `site/` with config-based checkout
  links, success/cancel pages, policy page, and Cloudflare analytics hook.
- Repo launch/legal docs now exist for deployment, company setup, policies, KPI
  tracking, and launch readiness.
- `sa20_pack.launch_readiness` now checks for missing launch assets and
  placeholder values in `site/config.js`.
- Core CLI, transforms, validation runner, reporting, and fixtures are working.
- Demo fixture migrates from failing pre-state to passing post-state.
- Generated demo artifacts live under `artifacts/`.
- GitHub Action wrapper and CI workflow are scaffolded.

## Next Steps

1. Execute the P0 go-live decisions in `docs/max-revenue-todo.md`:
   seller identity, Cloudflare Pages storefront, Lemon Squeezy checkout, PayPal
   payout path, and placeholder replacement in `site/config.js`.
2. Decide whether to keep the compile-based build step or add a clean
   wheel/sdist packaging path as a separate verified command.
3. Expand transform coverage into the next most common removed legacy helpers.
4. Test on real public SQLAlchemy repos or sanitized customer-style samples.
5. Turn the paid edge-case split from docs into an actual packaged offer.
6. Keep this file updated as decisions harden or blockers appear.
