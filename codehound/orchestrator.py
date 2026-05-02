from pathlib import Path
from .agents.scanner import ScannerAgent
from .agents.fixer import FixerAgent
from .agents.tester import TesterAgent
from .agents.reporter import ReporterAgent
from .core.models import Report

class Orchestrator:
    """Coordinates the multi-agent pipeline: Scan → Fix → Test → Report."""

    def __init__(self):
        self.scanner = ScannerAgent()
        self.fixer = FixerAgent()
        self.tester = TesterAgent()
        self.reporter = ReporterAgent()

    def run(self, target_dir: str, output_path: str | None = None,
            fmt: str = "markdown") -> Report:
        target_dir = str(Path(target_dir).resolve())

        print(f"[Scanner] Scanning {target_dir} ...")
        issues = self.scanner.scan(target_dir)
        print(f"[Scanner] Found {len(issues)} issue(s)")

        print(f"[Fixer] Generating fixes ...")
        fixes = self.fixer.generate_fixes(issues)
        print(f"[Fixer] Generated {len(fixes)} fix(es)")

        print(f"[Tester] Generating test cases ...")
        test_cases = self.tester.generate_tests(fixes, target_dir)
        print(f"[Tester] Generated {len(test_cases)} test case(s)")

        print(f"[Reporter] Generating report ...")
        report = self.reporter.generate(issues, fixes, test_cases, target_dir)

        if fmt == "json":
            content = self.reporter.render_json(report)
            ext = ".json"
        else:
            content = self.reporter.render_markdown(report)
            ext = ".md"

        if output_path:
            out = Path(output_path)
        else:
            out = Path(target_dir) / f"codehound_report{ext}"

        out.write_text(content, encoding="utf-8")
        print(f"[Reporter] Report saved to {out}")

        return report
