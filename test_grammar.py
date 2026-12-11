from lexer import tokenize
from parser import Parser


def parse(source):
    return Parser(tokenize(source)).parse()


def expression(code):
    ast = parse("int main(void){return " + code + ";}")
    return ast["functions"][0]["body"]["items"][0]["value"]


# Operator precedence
ast = expression("2 + 3 * 4")
assert ast["operator"] == "+"
assert ast["right"]["operator"] == "*"
print("Operator precedence: PASS")

# Parentheses
ast = expression("(2 + 3) * 4")
assert ast["operator"] == "*"
assert ast["left"]["type"] == "Group"
print("Parentheses: PASS")

# Assignment associativity
ast = expression("a = b = 5")
assert ast["type"] == "Assignment"
assert ast["right"]["type"] == "Assignment"
print("Assignment: PASS")

# Unary operator
ast = expression("!0")
assert ast["type"] == "UnaryExpression"
print("Unary operator: PASS")

# Empty for loop
parse("int main(void){for(;;){break;}return 0;}")
print("Empty for loop: PASS")

# Void function
parse("void f(void){return;} int main(void){f();return 0;}")
print("Void function: PASS")

# Comment separation
tokens = tokenize("int/**/x;")
assert tokens[0][1] == "int"
assert tokens[1][1] == "x"
print("Comment separation: PASS")

# CRLF line tracking
tokens = tokenize("int\r\nx;")
assert tokens[1][3:] == (2, 1)
print("Line tracking: PASS")

print("\nTotal Passed: 8/8")