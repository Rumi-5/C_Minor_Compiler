import unittest

from ir import generate_ir


class IRGeneratorTests(unittest.TestCase):

    def generate(self, body):
        source = f"""
        int main(void) {{
            {body}
        }}
        """
        return generate_ir(source)

    def test_variable_and_arithmetic(self):
        ir = self.generate("""
            int x = 5;
            int y = 10;
            int z = x + y;
            return z;
        """)

        self.assertIn("x = 5", ir)
        self.assertIn("y = 10", ir)
        self.assertIn("x + y", ir)
        self.assertIn("RETURN z", ir)

    def test_if_else(self):
        ir = self.generate("""
            int x = 5;
            if (x > 0) {
                x = 1;
            } else {
                x = 2;
            }
            return x;
        """)

        self.assertIn("IF_FALSE", ir)
        self.assertIn("GOTO", ir)
        self.assertIn("x = 1", ir)
        self.assertIn("x = 2", ir)

    def test_while_loop(self):
        ir = self.generate("""
            int x = 0;
            while (x < 5) {
                x = x + 1;
            }
            return x;
        """)

        self.assertIn("x < 5", ir)
        self.assertIn("GOTO", ir)

    def test_for_loop(self):
        ir = self.generate("""
            int x = 0;
            for (int i = 0; i < 5; i = i + 1) {
                x = x + i;
            }
            return x;
        """)

        self.assertIn("i = 0", ir)
        self.assertIn("i < 5", ir)
        self.assertIn("i = t", ir)
        self.assertIn("GOTO", ir)

    def test_function_call(self):
        source = """
        int add(int a, int b) {
            return a + b;
        }

        int main(void) {
            int x = add(2, 3);
            return x;
        }
        """

        ir = generate_ir(source)

        self.assertIn("FUNCTION add", ir)
        self.assertIn("PARAM a", ir)
        self.assertIn("PARAM b", ir)
        self.assertIn("CALL add(2, 3)", ir)

    def test_break_and_continue(self):
        ir = self.generate("""
            int x = 0;
            while (x < 10) {
                x = x + 1;

                if (x == 3) {
                    continue;
                }

                if (x == 7) {
                    break;
                }
            }
            return x;
        """)

        self.assertIn("IF_FALSE", ir)
        self.assertIn("GOTO", ir)

    def test_logical_expression(self):
        ir = self.generate("""
            int x = 5;
            if (x > 0 && x < 10) {
                return 1;
            }
            return 0;
        """)

        self.assertIn("&&", ir)

    def test_unary_expression(self):
        ir = self.generate("""
            int x = 5;
            int y = -x;
            return y;
        """)

        self.assertIn("= -", ir)


if __name__ == "__main__":
    unittest.main(verbosity=2)
