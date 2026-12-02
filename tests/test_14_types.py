import io
import unittest

from part14_types import Compiler
from tests.wasm_util import run_wasm


class TestCompileAndExecute(unittest.TestCase):
    def compile_to_wasm(self, src: str, show=False) -> str:
        output = io.StringIO()
        compiler = Compiler(src, output=output)
        compiler.toplevel()
        if show:
            print("--------- WASM CODE ---------")
            print(output.getvalue())
            print("-----------------------------")
        return output.getvalue()

    def compile_and_run(
        self,
        src: str,
        show=False,
    ) -> int:
        full_code = self.compile_to_wasm(src, show=show)
        return run_wasm(full_code)

    def test_global_with_type(self):
        result = self.compile_and_run(
            r"""
            var quad X=0
            var long Q=99

            program testprog
            begin
                X = X + 32
            end
            .
            """
        )
        self.assertEqual(result, 32)

        result = self.compile_and_run(
            r"""
            var quad X=9, Y=10;
            var quad Z=5;

            program testprog
            begin
                X = X + Y * Z
            end
            .
            """,
        )
        self.assertEqual(result, 59)

    def test_basic_long_conversion(self):
        result = self.compile_and_run(
            r"""
            var quad X=0;
            var long A=10;

            program testprog
            begin
                X = A
            end
            .
            """,
        )
        self.assertEqual(result, 10)

    def test_long_arithmetic(self):
        result = self.compile_and_run(
            r"""
            var long A=20, B=5, C=0;
            var quad X;

            program testprog
            begin
                C = A + B
                X = C
            end
            .
            """
        )
        self.assertEqual(result, 25)

    def test_long_to_quad_arithmetic_conversion(self):
        # Quad in LHS
        result = self.compile_and_run(
            r"""
            var long LNG=10;
            var quad QD=20;
            var quad X=0;

            program testprog
            begin
                X = QD + LNG;
            end
            .
            """
        )
        self.assertEqual(result, 30)

        # Long in LHS
        result = self.compile_and_run(
            r"""
            var long LNG=50;
            var quad QD=20;
            var quad X=0;

            program testprog
            begin
                X = LNG + QD;
            end
            .
            """,
        )
        self.assertEqual(result, 70)

        # Sequence of operations
        result = self.compile_and_run(
            r"""
            var long A=5, B=15;
            var quad C=20;
            var quad X=0;

            program testprog
            begin
                X = A + B + C;
            end
            .
            """,
        )
        self.assertEqual(result, 40)

    def test_long_wraparound(self):
        # 47000^2 is large than 2^31-1, so it should wrap around to negative,
        # which will be sign-extended to quad.
        result = self.compile_and_run(
            r"""
            var long A=47000;
            var long B;
            var quad X=0;

            program testprog
            begin
                B = A * A
                X = B
            end
            .
            """
        )
        self.assertLess(result, 0)

    def test_logical_long(self):
        result = self.compile_and_run(
            r"""
            var long A=10, B=20;
            var quad X=0;

            program testprog
            begin
                if A < B
                    X = 1
                else
                    X = 0
                end
            end
            .
            """
        )
        self.assertEqual(result, 1)


if __name__ == "__main__":
    unittest.main()
