# sa20-pack

`sa20-pack` is a zero-infrastructure codemod pack for one narrow upgrade path:
moving common SQLAlchemy 1.4 legacy Core/ORM patterns to SQLAlchemy 2.0-safe
code.

It is deliberately opinionated:

- deterministic transforms first
- fail closed on ambiguous cases
- machine-generated migration report every run
- validation is part of the migration, not an afterthought

## Why this exists

SQLAlchemy's official migration story is good documentation and warning-driven
cleanup, but not a maintained codemod product. That leaves room for a narrow
tool that handles the boring high-frequency rewrites, then surfaces the risky
stuff for humans.

## Current coverage

- legacy declarative import rewrites
- `select([..])` list-syntax rewrites
- `session.query(Model).get(pk)` -> `session.get(Model, pk)`
- simple string relationship `join()` rewrites
- simple string loader option rewrites
- simple DML constructor keyword rewrites
- manual-review findings for unsupported legacy patterns

## Quickstart

See [quickstart](docs/quickstart.md).

## Launch check

Before announcing the public site, run:

```bash
python -m sa20_pack.launch_readiness
```

or:

```bash
sa20-pack-launch-check
```

The command fails if required launch assets are missing or if
`site/config.js` still contains placeholder values.

## Docs

- [Market selection](docs/market-selection.md)
- [Product spec](docs/product-spec.md)
- [Demo](docs/demo.md)
- [Pricing](docs/pricing.md)
- [Deployment](docs/deployment.md)
- [Company setup](docs/company-setup.md)
- [Launch readiness](docs/launch-readiness.md)
- [Privacy policy](docs/privacy-policy.md)
- [Refund policy](docs/refund-policy.md)
- [Terms of sale](docs/terms-of-sale.md)
- [License terms](docs/license-terms.md)
- [Support scope](docs/support-scope.md)
- [KPI dashboard](docs/kpi-dashboard.md)
- [Packaging](docs/packaging.md)
- [Limitations](docs/limitations.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Manual migration comparison](docs/comparison.md)
- [Open-source split](docs/open-source-split.md)
- [Backlog](docs/backlog.md)

## Status

This repo now includes:

- market selection documented
- target chosen
- working codemod CLI
- demo fixtures
- validation runner
- GitHub Action wrapper
- public storefront assets under `site/`
- launch/pricing/legal/docs assets
- generated demo report and diff in `artifacts/`

## License

MIT, unless the packaging strategy changes before public release.
