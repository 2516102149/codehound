import argparse
import sys
from pathlib import Path
from .orchestrator import Orchestrator

def main():
    parser = argparse.ArgumentParser(
        prog="codehound",
        description="AI-Driven Multi-Agent Code Quality CLI — Scan, Fix, Test, Report",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    scan_parser = sub.add_parser("scan", help="Run the full analysis pipeline")
    scan_parser.add_argument("target", help="Directory or file to scan")
    scan_parser.add_argument("-o", "--output", help="Output report file path", default=None)
    scan_parser.add_argument("--format", choices=["markdown", "json"], default="markdown",
                             help="Report format")

    args = parser.parse_args()

    if args.command == "scan":
        target = Path(args.target)
        if not target.exists():
            print(f"Error: '{args.target}' does not exist", file=sys.stderr)
            sys.exit(1)

        orch = Orchestrator()
        report = orch.run(str(target), args.output, args.format)

        if report.summary.total_issues == 0:
            print("\n✓ No issues found. Code looks good!")
        else:
            print(f"\n✓ Analysis complete. {report.summary.error_count} error(s), "
                  f"{report.summary.warning_count} warning(s), {report.summary.info_count} info(s).")

if __name__ == "__main__":
    main()
