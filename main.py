"""
Entry point for the Goldbach multi-agent investigation system.

Usage
-----
    python main.py [--limit N] [--threshold T]

Arguments
---------
  --limit N       Upper bound for computational verification (default: 10 000)
  --threshold T   Evaluation score threshold for resurrection (default: 0.65)
"""

from __future__ import annotations

import argparse
import json
import sys

from goldbach.orchestrator import GoldbachOrchestrator


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Goldbach Conjecture Multi-Agent Investigation System"
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=10_000,
        help="Upper bound for computational verification (default: 10 000)",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.65,
        help="Evaluation score threshold for resurrection (default: 0.65)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = _parse_args(argv)

    orchestrator = GoldbachOrchestrator(
        upper_bound=args.limit,
        resurrection_threshold=args.threshold,
    )
    orchestrator.run()
    report = orchestrator.get_report()

    if report:
        print("\n" + "=" * 60)
        print("FINAL REPORT")
        print("=" * 60)
        print(json.dumps(report, indent=2, default=str))


if __name__ == "__main__":
    main(sys.argv[1:])
