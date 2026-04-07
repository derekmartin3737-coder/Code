# Demo

## Goal

Show a public failing-before / passing-after migration on the included fixture
repo.

## Fixture

`fixtures/demo_repo`

Pre-migration it contains:

- `select([User.name])`
- `joinedload("addresses")`
- `join("addresses")`
- `update(..., whereclause=..., values=...)`
- `session.query(User).get(...)`

## Failing Pre-Migration State

From the fixture repo:

```bash
python -m pytest -q -p no:cacheprovider
```

Expected: failures under SQLAlchemy 2.0.

## Migration Command

```bash
python -m sa20_pack.cli fixtures/demo_repo --apply --diff --report artifacts/demo-migration-report.json
```

## Report Output

See:

- `artifacts/demo-migration-report.json`
- `artifacts/demo-migration.diff`

The report should show:

- files changed
- transforms applied
- unsupported patterns found
- validation outcomes
- remaining TODOs
- confidence assessment

Representative summary:

```text
Status: validated
Files scanned: 5
Files changed: 2
Transforms applied: 6
Unsupported findings: 0
Overall confidence: 0.935
```

Representative diff excerpt:

```diff
- statement = select([User.name])
+ statement = select(User.name)

- return session.query(User).get(user_id)
+ return session.get(User, user_id)

- joinedload("addresses")
+ joinedload(User.addresses)
```

## Passing Post-Migration State

After the codemod:

```bash
python -m pytest -q -p no:cacheprovider
```

Expected: green test run on the fixture repo.

## Buyer-visible takeaway

The demo value is not only that code changes. The value is:

- deterministic rewrites
- visible diff
- machine-generated report
- explicit unsupported bucket
- passing validation after the run
