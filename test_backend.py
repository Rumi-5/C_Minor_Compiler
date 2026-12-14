
import unittest
from pathlib import Path

from lexer import tokenize
from parser import Parser
from llvm_backend import LLVMBackend


def compile_to_llvm(source):
    """Compile C-Minor source into LLVM IR."""
    tokens = tokenize(source, path="test.cm")
    ast = Parser(tokens).parse()
    return LLVMBackend().generate(ast)


class TestLLVMBackend(unittest.TestCase):

    def test_sample_program(self):
        source_path = Path("sample.cm")
        source = source_path.read_text(encoding="utf-8")

        llvm_ir = compile_to_llvm(source)

        self.assertIn("define i32 @main", llvm_ir)
        self.assertTrue(llvm_ir.strip())

    def test_arithmetic_operations(self):
        source = """
        int main(void) {
            int a = 10;
            int b = 5;
            int c = a + b;
            int d = a - b;
            int e = a * b;
            return c;
        }
        """

        llvm_ir = compile_to_llvm(source)

        self.assertIn("add i32", llvm_ir)
        self.assertIn("sub i32", llvm_ir)
        self.assertIn("mul i32", llvm_ir)

    def test_function_call(self):
        source = """
        int add(int a, int b) {
            return a + b;
        }

        int main(void) {
            return add(2, 3);
        }
        """

        llvm_ir = compile_to_llvm(source)

        self.assertIn("define i32 @add", llvm_ir)
        self.assertIn("call i32 @add", llvm_ir)

    def test_conditional_branch(self):
        source = """
        int main(void) {
            int x = 10;

            if (x > 5) {
                return 1;
            } else {
                return 0;
            }
        }
        """

        llvm_ir = compile_to_llvm(source)

        self.assertIn("icmp", llvm_ir)
        self.assertIn("br i1", llvm_ir)

    def test_while_loop(self):
        source = """
        int main(void) {
            int i = 0;

            while (i < 5) {
                i = i + 1;
            }

            return i;
        }
        """

        llvm_ir = compile_to_llvm(source)

        self.assertIn("br i1", llvm_ir)
        self.assertIn("icmp", llvm_ir)

    def test_recursion(self):
        source = """
        int factorial(int n) {
            if (n <= 1) {
                return 1;
            }

            return n * factorial(n - 1);
        }

        int main(void) {
            return factorial(5);
        }
        """

        llvm_ir = compile_to_llvm(source)

        self.assertIn("define i32 @factorial", llvm_ir)
        self.assertIn("call i32 @factorial", llvm_ir)


if __name__ == "__main__":
    unittest.main(verbosity=2)
