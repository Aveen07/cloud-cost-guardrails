"""CLI: read a CSV/JSON export, print ranked findings."""
import argparse
import csv
import json
import sys

from .rules import evaluate_all


def load(path):
    with open(path, newline="") as fh:
        if path.endswith(".json"):
            data = json.load(fh)
            return data if isinstance(data, list) else data["resources"]
        return list(csv.DictReader(fh))


def main(argv=None):
    parser = argparse.ArgumentParser(prog="cost-guardrails")
    parser.add_argument("export", help="CSV or JSON resource export")
    parser.add_argument("--idle-cpu", type=float, default=5.0)
    parser.add_argument("--oversized-cpu", type=float, default=20.0)
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--fail-over", type=float, default=None,
                        help="exit 1 if estimated monthly savings exceed this")
    args = parser.parse_args(argv)

    findings = evaluate_all(load(args.export), idle_cpu=args.idle_cpu,
                            oversized_cpu=args.oversized_cpu)
    total = round(sum(f.monthly_savings for f in findings), 2)
    if args.format == "json":
        print(json.dumps({
            "findings": [f.__dict__ for f in findings],
            "estimated_monthly_savings": total,
        }, indent=2))
    else:
        for f in findings:
            print(f"${f.monthly_savings:>8.2f}/mo  {f.rule:<20} {f.resource_id}: {f.detail}")
        print(f"\n{len(findings)} finding(s), estimated savings ${total:.2f}/month")
    if args.fail_over is not None and total > args.fail_over:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
