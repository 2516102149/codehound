import ast
from pathlib import Path
from ..core.models import TestCase, Fix
from ..core.ast_utils import parse_file, extract_functions, func_args, func_has_return

class TesterAgent:
    """Agent 3: Auto-generates pytest unit test stubs for fixed and existing functions."""

    def generate_tests(self, fixes: list[Fix], target_dir: str) -> list[TestCase]:
        test_cases: list[TestCase] = []
        seen: set[str] = set()

        for fix in fixes:
            filepath = fix.source_issue.file
            tree = parse_file(filepath)
            if tree is None:
                continue
            for func in extract_functions(tree):
                key = f"{filepath}:{func.name}"
                if key in seen:
                    continue
                seen.add(key)
                tc = self._gen_test_for_function(func, filepath)
                if tc:
                    test_cases.append(tc)

        return test_cases

    def _gen_test_for_function(self, func: ast.FunctionDef, filepath: str) -> TestCase | None:
        if func.name.startswith("__") and func.name.endswith("__"):
            return None

        args = func_args(func)
        has_return = func_has_return(func)

        module_path = str(Path(filepath).with_suffix("")).replace("\\", "/").replace("/", ".")
        test_name = f"test_{func.name}"

        lines = ['import pytest']
        lines.append(f'from {module_path} import {func.name}')
        lines.append('')
        lines.append(f'class Test{func.name.capitalize()}:')
        lines.append(f'    """Tests for {func.name}"""')
        lines.append('')

        if args:
            arg_list = ", ".join(args)
            basic_call = f"{func.name}({arg_list})"
            lines.append(f'    def {test_name}_basic(self):')
            lines.append(f'        """Basic smoke test for {func.name}"""')
            for arg in args:
                lines.append(f'        {arg} = None  # TODO: provide appropriate test value')
            if has_return:
                lines.append(f'        result = {basic_call}')
                lines.append(f'        assert result is not None')
            lines.append('')

            lines.append(f'    def {test_name}_edge_cases(self):')
            lines.append(f'        """Edge case tests for {func.name}"""')
            lines.append(f'        # TODO: Add edge case assertions')
            lines.append(f'        pass')
        else:
            lines.append(f'    def {test_name}_basic(self):')
            lines.append(f'        """Basic smoke test for {func.name}"""')
            if has_return:
                lines.append(f'        result = {func.name}()')
                lines.append(f'        assert result is not None')
            else:
                lines.append(f'        {func.name}()  # smoke test — ensure no exception')
            lines.append('')

            lines.append(f'    def {test_name}_edge_cases(self):')
            lines.append(f'        """Edge case tests for {func.name}"""')
            lines.append(f'        # TODO: Add edge case assertions')
            lines.append(f'        pass')

        return TestCase(
            function_name=func.name,
            test_code="\n".join(lines),
            imports_needed=["pytest"],
            description=f"Generated test for {func.name} in {filepath}",
        )
