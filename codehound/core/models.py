from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

class Severity(str, Enum):
    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"

@dataclass
class Issue:
    severity: Severity
    file: str
    line: int
    message: str
    rule_id: str
    suggestion: str = ""
    code_snippet: str = ""

    def __hash__(self):
        return hash((self.rule_id, self.file, self.line))

@dataclass
class Fix:
    source_issue: Issue
    file: str
    original_code: str
    fixed_code: str
    unified_diff: str = ""

@dataclass
class TestCase:
    function_name: str
    test_code: str
    imports_needed: list[str] = field(default_factory=list)
    description: str = ""

@dataclass
class SummaryStats:
    total_files: int = 0
    total_issues: int = 0
    error_count: int = 0
    warning_count: int = 0
    info_count: int = 0
    fixes_generated: int = 0
    tests_generated: int = 0

@dataclass
class Report:
    summary: SummaryStats = field(default_factory=SummaryStats)
    issues: list[Issue] = field(default_factory=list)
    fixes: list[Fix] = field(default_factory=list)
    test_cases: list[TestCase] = field(default_factory=list)
    target_dir: str = ""
    timestamp: str = ""
