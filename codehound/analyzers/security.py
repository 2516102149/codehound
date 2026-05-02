import ast
import re
from ..core.models import Issue, Severity

HARDCODED_SECRET_PATTERNS = [
    (r'(?i)(password|passwd|pwd|secret|api[_-]?key|token|auth[_-]?token)\s*=\s*["\'][^"\']+["\']',
     "SEC-001", "Hardcoded credential"),
    (r'(?i)(private[_-]?key|ssh[_-]?key)\s*=\s*["\'][^"\']{20,}["\']',
     "SEC-002", "Hardcoded private key"),
]

DANGEROUS_CALLS = {
    "eval": "SEC-003",
    "exec": "SEC-004",
    "compile": "SEC-005",
    "__import__": "SEC-006",
}

VULNERABLE_PATTERNS = [
    (r'(?i).*\.execute\s*\(\s*["\']\s*SELECT.*\+', "SEC-007", "Potential SQL injection via string concatenation"),
    (r'(?i).*\.execute\s*\(\s*f["\']\s*SELECT', "SEC-008", "Potential SQL injection via f-string"),
    (r'os\.system\s*\(', "SEC-009", "OS command execution — use subprocess.run with shell=False"),
    (r'subprocess\.\w+\s*\([^)]*shell\s*=\s*True', "SEC-010", "shell=True detected — risk of command injection"),
    (r'pickle\.(load|loads)', "SEC-011", "Unsafe deserialization — pickle can execute arbitrary code"),
    (r'yaml\.load\s*\(', "SEC-012", "Use yaml.safe_load() instead of yaml.load()"),
    (r'(?i)\.?innerHTML\s*=', "SEC-013", "innerHTML assignment — potential XSS"),
]

class SecurityAnalyzer:
    def analyze(self, tree: ast.Module, filepath: str, source: str) -> list[Issue]:
        issues = []

        issues.extend(self._check_hardcoded_secrets(source, filepath))
        issues.extend(self._check_dangerous_calls(tree, filepath))
        issues.extend(self._check_vulnerable_patterns(tree, filepath, source))
        issues.extend(self._check_debug_enabled(source, filepath))

        return issues

    def _check_hardcoded_secrets(self, source: str, filepath: str) -> list[Issue]:
        issues = []
        for pattern, rule_id, desc in HARDCODED_SECRET_PATTERNS:
            for match in re.finditer(pattern, source):
                lineno = source[:match.start()].count("\n") + 1
                issues.append(Issue(
                    severity=Severity.ERROR,
                    file=filepath,
                    line=lineno,
                    message=f"{desc} found in source code",
                    rule_id=rule_id,
                    suggestion="Move credentials to environment variables or a secure vault. Use os.environ or python-dotenv.",
                    code_snippet=match.group()[:80] + "...",
                ))
        return issues

    def _check_dangerous_calls(self, tree: ast.Module, filepath: str) -> list[Issue]:
        issues = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                name = self._get_call_name(node)
                if name in DANGEROUS_CALLS:
                    issues.append(Issue(
                        severity=Severity.ERROR,
                        file=filepath,
                        line=node.lineno,
                        message=f"Dangerous function '{name}()' called",
                        rule_id=DANGEROUS_CALLS[name],
                        suggestion=f"Avoid using {name}(). For eval/exec, there is almost always a safer alternative.",
                        code_snippet=ast.unparse(node)[:100],
                    ))
        return issues

    def _check_vulnerable_patterns(self, tree: ast.Module, filepath: str, source: str) -> list[Issue]:
        issues = []
        lines = source.splitlines()
        for pattern, rule_id, desc in VULNERABLE_PATTERNS:
            for i, line in enumerate(lines, 1):
                if re.match(pattern, line):
                    issues.append(Issue(
                        severity=Severity.WARNING,
                        file=filepath,
                        line=i,
                        message=desc,
                        rule_id=rule_id,
                        suggestion=self._get_suggestion(rule_id),
                        code_snippet=line.strip()[:120],
                    ))
        return issues

    def _check_debug_enabled(self, source: str, filepath: str) -> list[Issue]:
        issues = []
        if re.search(r'(?i)DEBUG\s*=\s*True', source):
            lineno = source[:re.search(r'(?i)DEBUG\s*=\s*True', source).start()].count("\n") + 1
            issues.append(Issue(
                severity=Severity.WARNING,
                file=filepath,
                line=lineno,
                message="DEBUG mode enabled — should not be active in production",
                rule_id="SEC-014",
                suggestion="Use environment-specific config. Load DEBUG from os.environ with a safe default of False.",
                code_snippet="DEBUG = True",
            ))
        return issues

    def _get_call_name(self, node: ast.Call) -> str:
        if isinstance(node.func, ast.Name):
            return node.func.id
        if isinstance(node.func, ast.Attribute):
            return node.func.attr
        return ""

    def _get_suggestion(self, rule_id: str) -> str:
        suggestions = {
            "SEC-007": "Use parameterized queries: cursor.execute('SELECT ... WHERE id=?', (id,))",
            "SEC-008": "Use parameterized queries instead of f-strings in SQL statements.",
            "SEC-009": "Use subprocess.run(args, shell=False) instead.",
            "SEC-010": "Set shell=False and pass arguments as a list.",
            "SEC-011": "Use json.loads() for data, or a sandboxed deserializer.",
            "SEC-012": "Use yaml.safe_load() instead.",
            "SEC-013": "Use textContent or DOM sanitization libraries.",
        }
        return suggestions.get(rule_id, "")
