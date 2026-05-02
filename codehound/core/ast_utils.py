import ast
from pathlib import Path

def parse_file(filepath: str) -> ast.Module | None:
    try:
        source = Path(filepath).read_text(encoding="utf-8")
        return ast.parse(source)
    except (SyntaxError, UnicodeDecodeError):
        return None

def read_source(filepath: str) -> str:
    return Path(filepath).read_text(encoding="utf-8")

def get_source_lines(filepath: str) -> list[str]:
    return Path(filepath).read_text(encoding="utf-8").splitlines()

def get_line(filepath: str, lineno: int) -> str:
    lines = get_source_lines(filepath)
    if 0 <= lineno - 1 < len(lines):
        return lines[lineno - 1]
    return ""

def extract_functions(tree: ast.Module) -> list[ast.FunctionDef]:
    return [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]

def func_name(node: ast.FunctionDef) -> str:
    return node.name

def func_lineno(node: ast.FunctionDef) -> int:
    return node.lineno

def func_args(node: ast.FunctionDef) -> list[str]:
    args = []
    for arg in node.args.args:
        args.append(arg.arg)
    return args

def func_has_return(node: ast.FunctionDef) -> bool:
    for child in ast.walk(node):
        if isinstance(child, ast.Return) and child.value is not None:
            return True
    return False

def func_source_lines(node: ast.FunctionDef, filepath: str) -> str:
    lines = get_source_lines(filepath)
    start = node.lineno - 1
    end = (node.end_lineno or node.lineno)
    return "\n".join(lines[start:end])

def count_branches(node: ast.AST) -> int:
    count = 1
    for child in ast.walk(node):
        if isinstance(child, (ast.If, ast.For, ast.While, ast.ExceptHandler,
                              ast.And, ast.Or, ast.Try)):
            count += 1
        elif isinstance(child, ast.Match):
            count += len(child.cases)
        elif isinstance(child, ast.BoolOp):
            count += len(child.values) - 1
    return count

def iter_python_files(target_dir: str) -> list[str]:
    return [str(p) for p in Path(target_dir).rglob("*.py")]
