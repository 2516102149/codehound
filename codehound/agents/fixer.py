import difflib
from ..core.models import Issue, Fix, Severity
from ..core.ast_utils import get_source_lines, func_source_lines, extract_functions, parse_file

class FixerAgent:
    """Agent 2: Generates code fix suggestions for issues found by Scanner."""

    def generate_fixes(self, issues: list[Issue]) -> list[Fix]:
        fixes = []
        error_issues = [i for i in issues if i.severity == Severity.ERROR]
        warning_issues = [i for i in issues if i.severity == Severity.WARNING]
        sorted_issues = error_issues + warning_issues

        for issue in sorted_issues:
            fix = self._generate_fix(issue)
            if fix and fix.unified_diff:
                fixes.append(fix)

        return fixes

    def _generate_fix(self, issue: Issue) -> Fix | None:
        rule_handlers = {
            "SEC-003": self._fix_eval,
            "SEC-004": self._fix_exec,
            "SEC-009": self._fix_os_system,
            "SEC-010": self._fix_shell_true,
            "SEC-012": self._fix_yaml_load,
            "SEC-014": self._fix_debug_true,
            "STY-005": self._fix_bare_except,
            "STY-006": self._fix_wildcard_import,
            "SEC-001": self._fix_hardcoded_secret,
            "SEC-002": self._fix_hardcoded_secret,
        }
        handler = rule_handlers.get(issue.rule_id)
        if handler:
            return handler(issue)
        return self._generic_fix(issue)

    def _make_diff(self, filepath: str, original: str, fixed: str,
                   start_line: int, end_line: int) -> str:
        orig_lines = original.splitlines(True)
        fixed_lines = fixed.splitlines(True)

        file_lines = []
        try:
            with open(filepath, encoding="utf-8") as f:
                file_lines = f.readlines()
        except (OSError, UnicodeDecodeError):
            file_lines = [l + "\n" for l in original.splitlines()]

        before = "".join(file_lines[:start_line - 1])
        after = "".join(file_lines[end_line:])

        orig_full = before + "".join(orig_lines) + after
        fixed_full = before + "".join(fixed_lines) + after

        diff = difflib.unified_diff(
            orig_full.splitlines(True), fixed_full.splitlines(True),
            fromfile=filepath, tofile=filepath,
            n=3,
        )
        return "".join(diff)

    def _generic_fix(self, issue: Issue) -> Fix | None:
        fix = Fix(
            source_issue=issue,
            file=issue.file,
            original_code=issue.code_snippet,
            fixed_code="# FIX: " + issue.suggestion,
        )
        try:
            fix.unified_diff = self._make_diff(
                issue.file, issue.code_snippet, fix.fixed_code,
                issue.line, issue.line + issue.code_snippet.count("\n"),
            )
        except Exception:
            pass
        return fix

    def _fix_eval(self, issue: Issue) -> Fix:
        return self._simple_replace(issue, "eval(", "# FIX: Replace eval() with a safe alternative\n# eval(")

    def _fix_exec(self, issue: Issue) -> Fix:
        return self._simple_replace(issue, "exec(", "# FIX: Replace exec() with a safe alternative\n# exec(")

    def _fix_os_system(self, issue: Issue) -> Fix:
        return self._simple_replace(issue, "os.system(", "# FIX: Replace os.system with subprocess.run\n# subprocess.run([")

    def _fix_shell_true(self, issue: Issue) -> Fix:
        return self._simple_replace(issue, "shell=True", "shell=False  # FIX: Use shell=False and pass args as list")

    def _fix_yaml_load(self, issue: Issue) -> Fix:
        return self._simple_replace(issue, "yaml.load(", "yaml.safe_load(")

    def _fix_debug_true(self, issue: Issue) -> Fix:
        return self._simple_replace(
            issue, "DEBUG = True",
            "DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'  # FIX: Read from env"
        )

    def _fix_bare_except(self, issue: Issue) -> Fix:
        return self._simple_replace(issue, "except:", "except Exception as e:\n    # TODO: Specify concrete exception type")

    def _fix_wildcard_import(self, issue: Issue) -> Fix:
        return self._simple_replace(issue, issue.code_snippet, f"# FIX: Replace wildcard import with explicit imports\n{issue.code_snippet}")

    def _fix_hardcoded_secret(self, issue: Issue) -> Fix:
        return self._simple_replace(
            issue, issue.code_snippet,
            f"# FIX: Move to environment variable\n# {issue.code_snippet}\n# import os\n# value = os.environ.get('SECRET_NAME')"
        )

    def _simple_replace(self, issue: Issue, old: str, new: str) -> Fix:
        fix = Fix(
            source_issue=issue,
            file=issue.file,
            original_code=old,
            fixed_code=new,
        )
        try:
            fix.unified_diff = self._make_diff(
                issue.file, old, new,
                issue.line, issue.line + old.count("\n"),
            )
        except Exception:
            fix.unified_diff = f"- {old}\n+ {new}"
        return fix
