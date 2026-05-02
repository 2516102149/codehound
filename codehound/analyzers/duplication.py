import ast
from collections import defaultdict
from difflib import SequenceMatcher
from ..core.models import Issue, Severity

MIN_BLOCK_LINES = 5
SIMILARITY_THRESHOLD = 0.85

class DuplicationAnalyzer:
    def analyze(self, tree: ast.Module, filepath: str, all_files: list[str]) -> list[Issue]:
        issues = []
        funcs = self._extract_func_bodies(tree, filepath)
        from ..core.ast_utils import parse_file, extract_functions, func_source_lines

        for other_file in all_files:
            if other_file == filepath:
                continue
            other_tree = parse_file(other_file)
            if other_tree is None:
                continue
            other_funcs = self._extract_func_bodies(other_tree, other_file)
            for fa in funcs:
                for fb in other_funcs:
                    ratio = SequenceMatcher(None, fa["body"], fb["body"]).ratio()
                    if ratio >= SIMILARITY_THRESHOLD and len(fa["body"].splitlines()) >= MIN_BLOCK_LINES:
                        issues.append(Issue(
                            severity=Severity.INFO,
                            file=filepath,
                            line=fa["lineno"],
                            message=f"Function '{fa['name']}' is {ratio:.0%} similar to '{fb['name']}' in {fb['file']}",
                            rule_id="DUP-001",
                            suggestion=f"Extract the shared logic into a common utility function and call it from both functions.",
                            code_snippet=fa["body"][:200],
                        ))
        return issues

    def _extract_func_bodies(self, tree: ast.Module, filepath: str) -> list[dict]:
        from ..core.ast_utils import func_source_lines
        funcs = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                body = func_source_lines(node, filepath)
                funcs.append({"name": node.name, "body": body, "lineno": node.lineno, "file": filepath})
        return funcs
