from lexer import tokenize
from parser import Parser

tests = [
    ("Maximum integer",
     "int main(void) { return 2147483647; }"),

    ("Six parameters",
     "int f(int a,int b,int c,int d,int e,int g)"
     "{ return a; } int main(void){return 0;}"),

    ("64 local variables",
     "int main(void) {" +
     "".join(f"int x{i};" for i in range(64)) +
     "return 0;}"),

    ("16 nested blocks",
     "int main(void) {" + "{" * 15 +
     ";" + "}" * 15 + "return 0;}"),

    ("16 nested expressions",
     "int main(void){return " +
     "(" * 16 + "0" + ")" * 16 + ";}"),

    ("Recursion",
     "int f(int n){if(n==0)return 0;"
     "return f(n-1);} int main(void){return f(3);}"),

    ("Function prototype",
     "int f(int); int main(void){return f(0);}"
     "int f(int x){return x;}"),

    ("Logical operators",
     "int main(void){return !0 && 1 || 0;}"),

    ("32 functions",
     "".join(f"int f{i}(void){{return 0;}}"
             for i in range(31)) +
     "int main(void){return 0;}"),

    ("4000 tokens",
     "int main(void){\n" +
     (";" * 100 + "\n") * 39 +
     ";" * 90 + "\nreturn 0;}"),

    ("32 KiB input",
     ("//" + "a" * 1021 + "\n") * 32 +
     "int main(void){return 0;}"),

    ("2048 character line",
     "//" + "a" * 2046 +
     "\nint main(void){return 0;}")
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

raise SystemExit(0 if passed == len(tests) else 1)