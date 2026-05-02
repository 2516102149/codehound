import ast
from pathlib import Path
from ..core.models import Issue, Severity
from ..core.ast_utils import parse_file, read_source, iter_python_files
from ..analyzers.complexity import ComplexityAnalyzer
from ..analyzers.duplication import DuplicationAnalyzer
from ..analyzers.security import SecurityAnalyzer
from ..analyzers.style import StyleAnalyzer

class ScannerAgent:
    """Agent 1: Scans a codebase and collects all issues from all analyzers."""

    def __init__(self):
        self.complexity = ComplexityAnalyzer()
        self.duplication = DuplicationAnalyzer()
        self.security = SecurityAnalyzer()
        self.style = StyleAnalyzer()

    def scan(self, target_dir: str) -> list[Issue]:
        all_issues: list[Issue] = []
        py_files = iter_python_files(target_dir)
        if not py_files:
            return all_issues

        for filepath in py_files:
            tree = parse_file(filepath)
            if tree is None:
                continue
            source = read_source(filepath)

            all_issues.extend(self.complexity.analyze(tree, filepath))
            all_issues.extend(self.security.analyze(tree, filepath, source))
            all_issues.extend(self.style.analyze(tree, filepath, source))

        for filepath in py_files:
            tree = parse_file(filepath)
            if tree is None:
                continue
            all_issues.extend(self.duplication.analyze(tree, filepath, py_files))

        all_issues.sort(key=lambda i: (i.file, i.line))
        return all_issues
