from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from sa20_pack.diffing import build_unified_diff
from sa20_pack.discovery import iter_python_files
from sa20_pack.models import FileMigrationResult, MigrationReport
from sa20_pack.transforms import apply_sqlalchemy20_transforms
from sa20_pack.validation import run_validation


def run_migration(root: Path, apply: bool, show_diff: bool) -> MigrationReport:
    file_results: list[FileMigrationResult] = []

    for file_path in iter_python_files(root):
        relative_path = file_path.relative_to(root).as_posix()
        original_source = file_path.read_text(encoding="utf-8")
        updated_source, transforms, findings, parse_error = (
            apply_sqlalchemy20_transforms(original_source)
        )
        changed = updated_source != original_source
        diff = (
            build_unified_diff(relative_path, original_source, updated_source)
            if (show_diff and changed)
            else None
        )

        if apply and changed:
            file_path.write_text(updated_source, encoding="utf-8")

        file_results.append(
            FileMigrationResult(
                path=relative_path,
                changed=changed,
                transforms=transforms,
                findings=findings,
                diff=diff,
                parse_error=parse_error,
            )
        )

    validation_results = run_validation(root) if apply else []

    return MigrationReport(
        root_path=str(root),
        mode="apply" if apply else "dry-run",
        created_at=datetime.now(UTC).isoformat(),
        files_scanned=len(file_results),
        file_results=file_results,
        validation_results=validation_results,
    )
