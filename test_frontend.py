from lexer import tokenize
from parser import Parser

tests = [
    ("Variable", "int main(void) { int a = 10; return a; }"),
    ("Arithmetic", "int main(void) { return 2 + 3 * 4; }"),
    ("If Else", "int main(void) { if (1) return 0; else return 1; return 0; }"),
    ("While Loop", "int main(void) { while (0) { break; } return 0; }"),
    ("For Loop", "int main(void) { for (int i = 0; i < 5; i = i + 1) {} return 0; }"),
    ("Function Call", "int add(int a, int b) { return a+b; } int main(void) { return add(2,3); }"),
    ("Comment", "int main(void) { /* comment */ return 0; }")
]

passed = 0

for name, source in tests:
    try:
        tokens = tokenize(source)
        ast = Parser(tokens).parse()
        print(name + ": PASS")
        passed += 1
    except Exception as error:
        print(name + ": FAIL")
        print(error)

print(f"\nTotal Passed: {passed}/{len(tests)}")