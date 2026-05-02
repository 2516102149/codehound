# CodeHound — AI-Driven Multi-Agent Code Quality CLI

**Scan → Fix → Test → Report**: A 4-agent collaborative pipeline that automatically detects code issues, generates fixes, produces unit tests, and outputs comprehensive reports.

## Multi-Agent Pipeline

```
User runs: codehound scan ./src
         │
    ┌────▼─────┐
    │ Scanner  │  Agent 1: AST parsing + 4 analyzers
    │          │  → Complexity, Duplication, Security, Style
    └────┬─────┘
         │ List[Issue]
    ┌────▼─────┐
    │  Fixer   │  Agent 2: Rule-based auto-fix generation
    │          │  → Unified diff patches
    └────┬─────┘
         │ List[Fix]
    ┌────▼─────┐
    │  Tester  │  Agent 3: Pytest stub generator
    │          │  → Test functions with smoke + edge cases
    └────┬─────┘
         │ List[TestCase]
    ┌────▼─────┐
    │ Reporter │  Agent 4: Markdown/JSON report generator
    │          │  → codehound_report.md
    └──────────┘
```

## 4 Built-in Analyzers

| Analyzer | Detects |
|----------|---------|
| **Complexity** | Cyclomatic complexity > 10 (AST branch counting) |
| **Duplication** | Near-duplicate code blocks across files (difflib) |
| **Security** | Hardcoded secrets, eval/exec, SQL injection, XSS, pickle, shell=True |
| **Style** | Long functions, too many params, missing docstrings, bare except, wildcard imports |

## Installation

```bash
pip install -e .
```

Zero external dependencies required. Python 3.10+.

## Usage

```bash
# Scan a directory
codehound scan ./src

# Output JSON report
codehound scan ./src --format json -o report.json

# Dogfood: scan itself
codehound scan ./codehound/
```

## Example: Scan the built-in fixture

```bash
codehound scan ./tests/fixtures/
```

The fixture contains intentionally bad code to demonstrate all 4 analyzers:
- SEC-001: Hardcoded passwords
- SEC-003: `eval()` usage
- SEC-009: `os.system()` call
- SEC-011: `pickle.loads()` unsafe deserialization
- SEC-012: `yaml.load()` instead of `yaml.safe_load()`
- SEC-014: `DEBUG = True` in production
- CC-001: Function with cyclomatic complexity > 10
- STY-001: Function > 50 lines
- STY-002: Function with > 6 parameters
- STY-003: Missing docstrings
- STY-004: Non-snake_case naming
- STY-005: Bare except clause
- STY-006: Wildcard import

## License

MIT
