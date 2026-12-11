from lexer import tokenize
from parser import Parser

tests = [
    ("Missing semicolon", "int main(void) { return 0 }", "SYNTAX_ERROR"),
    ("Invalid integer", "int x = 0x10;", "UNSUPPORTED_FEATURE"),
    ("Leading zero", "int x = 012;", "UNSUPPORTED_FEATURE"),
    ("Integer overflow", "int x = 2147483648;", "UNSUPPORTED_FEATURE"),
    ("Invalid operator", "x++;", "UNSUPPORTED_FEATURE"),
    ("Preprocessor", "#include <stdio.h>", "UNSUPPORTED_PREPROCESSING_DIRECTIVE"),
    ("Unclosed comment", "/* comment", "LEXICAL_ERROR"),
    ("Missing brace", "int main(void) { return 0;", "SYNTAX_ERROR"),
    ("Unsupported type", "float x;", "UNSUPPORTED_FEATURE"),
    ("Invalid character", "int x = @;", "LEXICAL_ERROR")
]

passed = 0

for name, source, expected in tests:
    try:
        Parser(tokenize(source)).parse()
        print(name + ": FAIL")

    except ValueError as error:
        if expected in str(error):
            print(name + ": PASS")
            passed += 1
        else:
            print(name + ": FAIL")
            print(error)

print(f"\nTotal Passed: {passed}/{len(tests)}")

raise SystemExit(0 if passed == len(tests) else 1)