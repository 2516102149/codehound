import ast
from ..core.models import Issue, Severity

MAX_FUNC_LINES = 50
MAX_PARAMS = 6

SNAKE_CASE_RE = r"^[a-z][a-z0-9_]*$"

class StyleAnalyzer:
    def analyze(self, tree: ast.Module, filepath: str, source: str) -> list[Issue]:
        issues = []
        issues.extend(self._check_function_length(tree, filepath))
        issues.extend(self._check_too_many_params(tree, filepath))
        issues.extend(self._check_docstrings(tree, filepath))
        issues.extend(self._check_naming(tree, filepath))
        issues.extend(self._check_bare_excepts(tree, filepath))
        issues.extend(self._check_unused_imports(tree, filepath))
        return issues

    def _check_function_length(self, tree: ast.Module, filepath: str) -> list[Issue]:
        issues = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.end_lineno and node.lineno:
                    length = node.end_lineno - node.lineno + 1
                    if length > MAX_FUNC_LINES:
                        issues.append(Issue(
                            severity=Severity.WARNING,
                            file=filepath,
                            line=node.lineno,
                            message=f"Function '{node.name}' is {length} lines long (threshold: {MAX_FUNC_LINES})",
                            rule_id="STY-001",
                            suggestion=f"Break '{node.name}' into smaller, single-responsibility functions.",
                            code_snippet=f"def {node.name}(...):  # {length} lines",
                        ))
        return issues

    def _check_too_many_params(self, tree: ast.Module, filepath: str) -> list[Issue]:
        issues = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                params = len(node.args.args)
                if params > MAX_PARAMS:
                    issues.append(Issue(
                        severity=Severity.WARNING,
                        file=filepath,
                        line=node.lineno,
                        message=f"Function '{node.name}' has {params} parameters (threshold: {MAX_PARAMS})",
                        rule_id="STY-002",
                        suggestion="Group related parameters into a dataclass, TypedDict, or use the builder pattern.",
                        code_snippet=f"def {node.name}({', '.join(a.arg for a in node.args.args[:4])}, ...):",
                    ))
        return issues

    def _check_docstrings(self, tree: ast.Module, filepath: str) -> list[Issue]:
        issues = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name.startswith("_"):
                    continue
                if not self._has_docstring(node):
                    issues.append(Issue(
                        severity=Severity.INFO,
                        file=filepath,
                        line=node.lineno,
                        message=f"Function '{node.name}' is missing a docstring",
                        rule_id="STY-003",
                        suggestion=f"Add a concise docstring describing what '{node.name}' does, its parameters, and return value.",
                        code_snippet=f"def {node.name}(...):",
                    ))
        return issues

    def _check_naming(self, tree: ast.Module, filepath: str) -> list[Issue]:
        import re
        issues = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not re.match(SNAKE_CASE_RE, node.name) and not node.name.startswith("__"):
                    issues.append(Issue(
                        severity=Severity.INFO,
                        file=filepath,
                        line=node.lineno,
                        message=f"Function '{node.name}' does not follow snake_case naming convention",
                        rule_id="STY-004",
                        suggestion=f"Rename '{node.name}' to snake_case.",
                        code_snippet=f"def {node.name}(...):",
                    ))
        return issues

    def _check_bare_excepts(self, tree: ast.Module, filepath: str) -> list[Issue]:
        issues = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler):
                if node.type is None:
                    issues.append(Issue(
                        severity=Severity.WARNING,
                        file=filepath,
                        line=node.lineno,
                        message="Bare except clause — catches all exceptions including SystemExit and KeyboardInterrupt",
                        rule_id="STY-005",
                        suggestion="Catch specific exceptions: 'except ValueError as e:'",
                        code_snippet="except:",
                    ))
        return issues

    def _check_unused_imports(self, tree: ast.Module, filepath: str) -> list[Issue]:
        # Simple heuristic: check for wildcard imports
        issues = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                if node.module and node.names[0].name == "*":
                    issues.append(Issue(
                        severity=Severity.WARNING,
                        file=filepath,
                        line=node.lineno,
                        message=f"Wildcard import 'from {node.module} import *'",
                        rule_id="STY-006",
                        suggestion="Explicitly import only what you need, or use __all__ in the source module.",
                        code_snippet=f"from {node.module} import *",
                    ))
        return issues

    def _has_docstring(self, node: ast.FunctionDef) -> bool:
        if (node.body and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Constant)
                and isinstance(node.body[0].value.value, str)):
            return True
        return False
