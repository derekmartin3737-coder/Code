from __future__ import annotations

import argparse
from pathlib import Path

from sa20_pack.models import MigrationReport
from sa20_pack.reporting import report_to_json
from sa20_pack.runner import run_migration


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sa20-pack",
        description="Migrate common SQLAlchemy 1.4 legacy patterns to 2.0-safe code.",
    )
    parser.add_argument("path", help="Repository or package path to migrate.")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write changes back to disk. Default is dry-run.",
    )
    parser.add_argument(
        "--diff",
        action="store_true",
        help="Print unified diffs for changed files.",
    )
    parser.add_argument(
        "--report",
        default="migration-report.json",
        help="Where to write the machine-generated JSON report.",
    )
    return parser


def _print_summary(report: MigrationReport) -> None:
    print(f"Status: {report.status}")
    print(f"Files scanned: {report.files_scanned}")
    print(f"Files changed: {len(report.files_changed)}")
    print(f"Transforms applied: {report.transform_count}")
    print(f"Unsupported findings: {report.unsupported_count}")
    print(f"Overall confidence: {report.overall_confidence:.3f}")

    if report.validation_results:
        for result in report.validation_results:
            if result.skipped:
                print(f"[{result.phase}] skipped: {result.note}")
            else:
                outcome = "passed" if result.returncode == 0 else "failed"
                print(f"[{result.phase}] {outcome}: {' '.join(result.command)}")
    else:
        print("Validation: skipped in dry-run mode")


def _print_diffs(report: MigrationReport) -> None:
    for file_result in report.file_results:
        if file_result.diff:
            print(file_result.diff)


def _write_report(report: MigrationReport, report_path: Path) -> None:
    report_path.write_text(report_to_json(report), encoding="utf-8")


def _exit_code(report: MigrationReport) -> int:
    if report.status in {"validated", "preview_only"}:
        return 0
    if report.status == "manual_review_required":
        return 2
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    root = Path(args.path).resolve()
    report = run_migration(root=root, apply=args.apply, show_diff=args.diff)

    if args.diff:
        _print_diffs(report)
    _write_report(report, Path(args.report).resolve())
    _print_summary(report)

    return _exit_code(report)
