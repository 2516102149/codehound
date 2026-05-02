import ast
from ..core.models import Issue, Severity
from ..core.ast_utils import count_branches

MAX_COMPLEXITY = 10

class ComplexityAnalyzer:
    def analyze(self, tree: ast.Module, filepath: str) -> list[Issue]:
        issues = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                complexity = count_branches(node)
                if complexity > MAX_COMPLEXITY:
                    issues.append(Issue(
                        severity=Severity.WARNING,
                        file=filepath,
                        line=node.lineno,
                        message=f"Function '{node.name}' has cyclomatic complexity {complexity} (threshold: {MAX_COMPLEXITY})",
                        rule_id="CC-001",
                        suggestion=f"Refactor '{node.name}' into smaller functions. Consider extracting conditional blocks or loops into helper functions.",
                        code_snippet=self._get_snippet(node),
                    ))
        return issues

    def _get_snippet(self, node: ast.FunctionDef) -> str:
        lines = []
        for child in ast.iter_child_nodes(node):
            lines.append(ast.unparse(child))
        body = "\n".join(lines[:6])
        if len(lines) > 6:
            body += "\n..."
        return body
