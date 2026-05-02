from datetime import datetime
from pathlib import Path
from ..core.models import Issue, Fix, TestCase, Report, SummaryStats, Severity

class ReporterAgent:
    """Agent 4: Aggregates all results and generates a markdown report."""

    def generate(self, issues: list[Issue], fixes: list[Fix],
                 test_cases: list[TestCase], target_dir: str) -> Report:
        summary = self._build_summary(issues, fixes, test_cases)
        report = Report(
            summary=summary,
            issues=issues,
            fixes=fixes,
            test_cases=test_cases,
            target_dir=target_dir,
            timestamp=datetime.now().isoformat(),
        )
        return report

    def render_markdown(self, report: Report) -> str:
        lines = []
        lines.append(f"# CodeHound Analysis Report")
        lines.append(f"")
        lines.append(f"**Target**: `{report.target_dir}`  ")
        lines.append(f"**Generated**: {report.timestamp}  ")
        lines.append(f"")

        lines.extend(self._render_summary(report.summary))

        if report.issues:
            lines.extend(self._render_issues(report.issues))
        if report.fixes:
            lines.extend(self._render_fixes(report.fixes))
        if report.test_cases:
            lines.extend(self._render_tests(report.test_cases))

        return "\n".join(lines)

    def render_json(self, report: Report) -> str:
        import json
        def serialize(obj):
            if hasattr(obj, "__dataclass_fields__"):
                return {k: serialize(v) for k, v in obj.__dict__.items()}
            if isinstance(obj, Severity):
                return obj.value
            return str(obj)
        return json.dumps(serialize(report), indent=2, ensure_ascii=False)

    def _build_summary(self, issues: list[Issue], fixes: list[Fix],
                       test_cases: list[TestCase]) -> SummaryStats:
        files: set[str] = set()
        errors = 0
        warnings = 0
        infos = 0
        for i in issues:
            files.add(i.file)
            if i.severity == Severity.ERROR:
                errors += 1
            elif i.severity == Severity.WARNING:
                warnings += 1
            else:
                infos += 1

        return SummaryStats(
            total_files=len(files),
            total_issues=len(issues),
            error_count=errors,
            warning_count=warnings,
            info_count=infos,
            fixes_generated=len(fixes),
            tests_generated=len(test_cases),
        )

    def _render_summary(self, s: SummaryStats) -> list[str]:
        lines = []
        lines.append("## Summary")
        lines.append("")
        lines.append("| Metric | Count |")
        lines.append("|--------|-------|")
        lines.append(f"| Files analyzed | {s.total_files} |")
        lines.append(f"| Total issues | {s.total_issues} |")
        lines.append(f"| Errors | {s.error_count} |")
        lines.append(f"| Warnings | {s.warning_count} |")
        lines.append(f"| Info | {s.info_count} |")
        lines.append(f"| Fixes generated | {s.fixes_generated} |")
        lines.append(f"| Tests generated | {s.tests_generated} |")
        lines.append("")
        return lines

    def _render_issues(self, issues: list[Issue]) -> list[str]:
        lines = []
        lines.append("## Issues Found")
        lines.append("")

        errors = [i for i in issues if i.severity == Severity.ERROR]
        warnings = [i for i in issues if i.severity == Severity.WARNING]
        infos = [i for i in issues if i.severity == Severity.INFO]

        if errors:
            lines.append("### Errors")
            lines.append("")
            for i in errors:
                lines.extend(self._render_issue(i))
        if warnings:
            lines.append("### Warnings")
            lines.append("")
            for i in warnings:
                lines.extend(self._render_issue(i))
        if infos:
            lines.append("### Info")
            lines.append("")
            for i in infos:
                lines.extend(self._render_issue(i))

        return lines

    def _render_issue(self, i: Issue) -> list[str]:
        lines = []
        lines.append(f"**{i.rule_id}** — `{i.file}:{i.line}`  ")
        lines.append(f"> {i.message}  ")
        if i.suggestion:
            lines.append(f"  ")
            lines.append(f"  **Suggestion**: {i.suggestion}  ")
        if i.code_snippet:
            lines.append(f"  ")
            lines.append(f"  ```python")
            lines.append(f"  {i.code_snippet}")
            lines.append(f"  ```")
        lines.append("")
        return lines

    def _render_fixes(self, fixes: list[Fix]) -> list[str]:
        lines = []
        lines.append("## Generated Fixes")
        lines.append("")
        for f in fixes:
            lines.append(f"### {f.source_issue.rule_id} — `{f.file}:{f.source_issue.line}`")
            lines.append("")
            lines.append(f"**{f.source_issue.message}**")
            lines.append("")
            if f.unified_diff:
                lines.append("```diff")
                lines.append(f.unified_diff)
                lines.append("```")
            lines.append("")
        return lines

    def _render_tests(self, test_cases: list[TestCase]) -> list[str]:
        lines = []
        lines.append("## Generated Test Cases")
        lines.append("")
        for tc in test_cases:
            lines.append(f"### `{tc.function_name}`")
            lines.append("")
            if tc.description:
                lines.append(f"{tc.description}")
                lines.append("")
            lines.append("```python")
            lines.append(tc.test_code)
            lines.append("```")
            lines.append("")
        return lines
