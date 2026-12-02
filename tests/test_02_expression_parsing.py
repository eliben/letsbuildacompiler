import io
import unittest

from part02_expression_parsing import Compiler
from tests.wasm_util import run_wasm

module_template = r"""
(module
  (func (export "main") (result i32)
{instrs}
  )
)
""".lstrip()


class TestCompileAndExecute(unittest.TestCase):
    def compile_and_run(self, src: str) -> int:
        output = io.StringIO()
        compiler = Compiler(src, output=output)
        compiler.expression()
        instrs = output.getvalue()

        full_code = module_template.format(instrs=instrs)
        return run_wasm(full_code)

    def test_single_number(self):
        result = self.compile_and_run("4")
        self.assertEqual(result, 4)

    def test_simple_addition(self):
        result = self.compile_and_run("3+5")
        self.assertEqual(result, 8)

    def test_mixed_operations(self):
        result = self.compile_and_run("(3+5)*2-8/4")
        self.assertEqual(result, 14)

    def test_multiple_operations(self):
        result = self.compile_and_run("1-2+4*3")
        self.assertEqual(result, 11)

    def test_nested_parentheses(self):
        result = self.compile_and_run("((2+3)*(4-1))/5")
        self.assertEqual(result, 3)


class TestCompilerEmittedSource(unittest.TestCase):
    def split_emission(self, output):
        """Return compiler emission as a list of non-empty lines.

        Accepts either a string or a StringIO-like object with getvalue().
        """
        if hasattr(output, "getvalue"):
            text = output.getvalue()
        else:
            text = str(output)
        return [line.strip() for line in text.splitlines() if line.strip()]

    def test_basic_term(self):
        output = io.StringIO()
        compiler = Compiler("3*9", output=output)
        compiler.term()

        self.assertEqual(
            self.split_emission(output), ["i32.const 3", "i32.const 9", "i32.mul"]
        )

    def test_expression(self):
        output = io.StringIO()
        compiler = Compiler("(3+5)*2-8/4", output=output)
        compiler.expression()

        self.assertEqual(
            self.split_emission(output),
            [
                "i32.const 3",
                "i32.const 5",
                "i32.add",
                "i32.const 2",
                "i32.mul",
                "i32.const 8",
                "i32.const 4",
                "i32.div_s",
                "i32.sub",
            ],
        )


if __name__ == "__main__":
    unittest.main()
