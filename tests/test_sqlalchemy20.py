from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

from sa20_pack.runner import run_migration
from sa20_pack.transforms.sqlalchemy20 import apply_sqlalchemy20_transforms

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"


def test_rewrites_declarative_imports() -> None:
    source = (
        "from sqlalchemy.ext.declarative import declarative_base, declared_attr\n"
        "Base = declarative_base()\n"
    )

    transformed, applications, findings, parse_error = apply_sqlalchemy20_transforms(
        source
    )

    assert "from sqlalchemy.orm import declarative_base, declared_attr" in transformed
    assert any(item.transform_id == "declarative_imports" for item in applications)
    assert findings == []
    assert parse_error is None


def test_rewrites_select_list_syntax() -> None:
    source = "stmt = select([User.id, User.name])\n"

    transformed, applications, _, _ = apply_sqlalchemy20_transforms(source)

    assert transformed == "stmt = select(User.id, User.name)\n"
    assert any(item.transform_id == "select_list_syntax" for item in applications)


def test_rewrites_query_get() -> None:
    source = "user = session.query(User).get(user_id)\n"

    transformed, applications, _, _ = apply_sqlalchemy20_transforms(source)

    assert transformed == "user = session.get(User, user_id)\n"
    assert any(item.transform_id == "query_get" for item in applications)


def test_rewrites_string_join_and_loader_options() -> None:
    source = (
        'users = session.query(User).options(joinedload("addresses"))'
        '.join("addresses").all()\n'
    )

    transformed, applications, findings, _ = apply_sqlalchemy20_transforms(source)

    assert "joinedload(User.addresses)" in transformed
    assert ".join(User.addresses)" in transformed
    assert findings == []
    transform_ids = {item.transform_id for item in applications}
    assert "string_join" in transform_ids
    assert "string_loader_option" in transform_ids


def test_rewrites_simple_dml_constructor_kwargs() -> None:
    source = (
        "stmt = update(user_table, whereclause=user_table.c.id == 1, "
        'values={"name": "Ada"})\n'
    )

    transformed, applications, findings, _ = apply_sqlalchemy20_transforms(source)

    assert (
        transformed == "stmt = update(user_table).where(user_table.c.id == 1)"
        '.values({"name": "Ada"})\n'
    )
    assert any(item.transform_id == "dml_constructor_kwargs" for item in applications)
    assert findings == []


def test_flags_manual_review_patterns() -> None:
    source = (
        "engine.execute(stmt)\n"
        'session.query(User).join("orders", "items")\n'
        'session.query(User).options(joinedload("orders.items")).all()\n'
        "session.query(User).from_self()\n"
    )

    _, _, findings, _ = apply_sqlalchemy20_transforms(source)

    finding_codes = {item.code for item in findings}
    assert "engine_execute_removed" in finding_codes
    assert "multi_hop_string_join" in finding_codes
    assert "dotted_loader_path" in finding_codes
    assert "query_from_self_removed" in finding_codes


def test_demo_repo_fails_before_and_passes_after_migration() -> None:
    source_fixture = FIXTURES_DIR / "demo_repo"
    scratch_root = Path("test_runs")
    scratch_root.mkdir(exist_ok=True)
    working_copy = scratch_root / f"demo_repo_{uuid4().hex}"

    try:
        shutil.copytree(
            source_fixture,
            working_copy,
            ignore=shutil.ignore_patterns(
                "dist",
                "sa20_tmp",
                "ruff_cache",
                "mypy_cache",
                "*.egg-info",
                "__pycache__",
            ),
        )

        before = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
            cwd=working_copy,
            check=False,
            capture_output=True,
            text=True,
        )
        assert before.returncode != 0

        report = run_migration(working_copy, apply=True, show_diff=False)

        assert report.status == "validated"
        assert report.validation_passed
        assert report.unsupported_count == 0
        assert "src/demo_repo/legacy_queries.py" in report.files_changed

        after = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
            cwd=working_copy,
            check=False,
            capture_output=True,
            text=True,
        )
        assert after.returncode == 0, after.stdout + after.stderr
    finally:
        shutil.rmtree(working_copy, ignore_errors=True)
