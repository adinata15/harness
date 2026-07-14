"""CLI entry point: `uv run harness eval ...`."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from harness.baseline import check_baseline, load_baseline
from harness.report import dump_report_json, format_report
from harness.runner import run_dataset


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="harness",
        description="AI evaluation harness — datasets, graders, CI gates",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    eval_p = sub.add_parser("eval", help="Run a golden-set evaluation")
    eval_p.add_argument(
        "dataset",
        type=Path,
        help="Path to a case file or dataset directory",
    )
    eval_p.add_argument(
        "--agent",
        choices=("stub", "agent_trial"),
        default="stub",
        help="Agent under test (default: stub)",
    )
    eval_p.add_argument(
        "--baseline",
        type=Path,
        default=None,
        help="Baseline JSON; exit non-zero on regression",
    )
    eval_p.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable report JSON on stdout",
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "eval":
        report = run_dataset(args.dataset, agent_name=args.agent)
        if args.json:
            print(dump_report_json(report))
        else:
            print(format_report(report))

        exit_code = 0 if report.failed == 0 else 1

        if args.baseline is not None:
            baseline = load_baseline(args.baseline)
            gate = check_baseline(report, baseline)
            for message in gate.messages:
                print(f"baseline: {message}", file=sys.stderr)
            if not gate.ok:
                exit_code = 1

        raise SystemExit(exit_code)

    parser.error(f"unknown command: {args.command}")


if __name__ == "__main__":
    main()
