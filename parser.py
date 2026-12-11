from lexer import tokenize
import json
import sys


class Parser:

    PRECEDENCE = {
        "=": 1,
        "||": 2,
        "&&": 3,
        "==": 4, "!=": 4,
        "<": 5, "<=": 5, ">": 5, ">=": 5,
        "+": 6, "-": 6,
        "*": 7, "/": 7, "%": 7
    }

    def __init__(self, tokens, path="sample.cm"):
        self.tokens = tokens
        self.position = 0
        self.path = path

    def current(self):
        if self.position < len(self.tokens):
            return self.tokens[self.position][1]
        return None

    def error(self, message):
        if self.position < len(self.tokens):
            token = self.tokens[self.position]
            path, line, column = token[2:]
        elif self.tokens:
            token = self.tokens[-1]
            path, line, column = token[2:]
            column += len(token[1])
        else:
            path, line, column = self.path, 1, 1

        raise ValueError(
            f"{path}:{line}:{column}: error: "
            f"SYNTAX_ERROR: {message}"
        )

    def take(self):
        if self.current() is None:
            self.error("Unexpected end of input")

        token = self.tokens[self.position]
        self.position += 1
        return token

    def accept(self, value):
        if self.current() == value:
            self.take()
            return True
        return False

    def expect(self, value):
        if not self.accept(value):
            self.error(f"Expected '{value}'")

    def identifier(self):
        if self.current() is None:
            self.error("Expected identifier")

        if self.tokens[self.position][0] != "IDENTIFIER":
            self.error("Expected identifier")

        return self.take()[1]

    def node(self, kind, start, **fields):
        if self.tokens and self.position > start:
            first = self.tokens[start]
            last = self.tokens[self.position - 1]

            span = {
                "file": first[2],
                "start": [first[3], first[4]],
                "end": [last[3], last[4] + len(last[1])]
            }
        else:
            span = None

        return {
            "type": kind,
            "span": span,
            **fields
        }

    def primary(self):
        start = self.position

        if self.accept("("):
            value = self.expression()
            self.expect(")")
            return self.node(
                "Group", start, value=value
            )

        token = self.take()

        if token[0] == "INTEGER":
            return self.node(
                "Number", start, value=int(token[1])
            )

        if token[0] == "IDENTIFIER":
            name = token[1]

            if self.accept("("):
                arguments = []

                if self.current() != ")":
                    arguments.append(self.expression())

                    while self.accept(","):
                        arguments.append(self.expression())

                self.expect(")")

                return self.node(
                    "Call", start,
                    name=name, arguments=arguments
                )

            return self.node(
                "Identifier", start, name=name
            )

        self.position -= 1
        self.error("Invalid expression")

    def unary(self):
        start = self.position

        if self.current() in ("+", "-", "!"):
            operator = self.take()[1]

            return self.node(
                "UnaryExpression", start,
                operator=operator,
                operand=self.unary()
            )

        return self.primary()

    def expression(self, minimum=1):
        start = self.position
        left = self.unary()

        while self.current() in self.PRECEDENCE:
            operator = self.current()
            precedence = self.PRECEDENCE[operator]

            if precedence < minimum:
                break

            self.take()

            if operator == "=":
                right = self.expression(precedence)
                kind = "Assignment"
            else:
                right = self.expression(precedence + 1)
                kind = "BinaryExpression"

            left = self.node(
                kind, start,
                operator=operator,
                left=left, right=right
            )

        return left

    def declaration(self):
        start = self.position

        self.expect("int")
        name = self.identifier()
        value = None

        if self.accept("="):
            value = self.expression()

        self.expect(";")

        return self.node(
            "Declaration", start,
            name=name, value=value
        )

    def block(self):
        start = self.position
        self.expect("{")
        items = []

        while self.current() != "}":
            if self.current() is None:
                self.error("Expected '}'")

            if self.current() == "int":
                items.append(self.declaration())
            else:
                items.append(self.statement())

        self.expect("}")

        return self.node(
            "Block", start, items=items
        )

    def statement(self):
        start = self.position

        if self.current() == "{":
            return self.block()

        if self.accept("if"):
            self.expect("(")
            condition = self.expression()
            self.expect(")")
            body = self.statement()
            alternative = None

            if self.accept("else"):
                alternative = self.statement()

            return self.node(
                "If", start,
                condition=condition,
                body=body,
                alternative=alternative
            )

        if self.accept("while"):
            self.expect("(")
            condition = self.expression()
            self.expect(")")

            return self.node(
                "While", start,
                condition=condition,
                body=self.statement()
            )

        if self.accept("for"):
            self.expect("(")
            init = None
            condition = None
            update = None

            if self.current() == "int":
                init = self.declaration()
            else:
                if self.current() != ";":
                    init = self.expression()
                self.expect(";")

            if self.current() != ";":
                condition = self.expression()

            self.expect(";")

            if self.current() != ")":
                update = self.expression()

            self.expect(")")

            return self.node(
                "For", start,
                init=init,
                condition=condition,
                update=update,
                body=self.statement()
            )

        if self.accept("break"):
            self.expect(";")
            return self.node("Break", start)

        if self.accept("continue"):
            self.expect(";")
            return self.node("Continue", start)

        if self.accept("return"):
            value = None

            if self.current() != ";":
                value = self.expression()

            self.expect(";")

            return self.node(
                "Return", start, value=value
            )

        if self.accept(";"):
            return self.node("Empty", start)

        value = self.expression()
        self.expect(";")

        return self.node(
            "ExpressionStatement", start, value=value
        )

    def function(self):
        start = self.position

        if self.current() not in ("int", "void"):
            self.error("Expected function return type")

        return_type = self.take()[1]
        name = self.identifier()

        self.expect("(")
        params = []

        if not self.accept("void"):
            while True:
                param_start = self.position
                self.expect("int")
                param_name = None

                if (
                    self.current() is not None
                    and self.tokens[self.position][0]
                    == "IDENTIFIER"
                ):
                    param_name = self.identifier()

                params.append(self.node(
                    "Parameter", param_start,
                    name=param_name, data_type="int"
                ))

                if not self.accept(","):
                    break

        self.expect(")")

        if self.accept(";"):
            return self.node(
                "FunctionPrototype", start,
                name=name,
                return_type=return_type,
                params=params
            )

        if any(p["name"] is None for p in params):
            self.error("Parameter name required")

        body = self.block()

        return self.node(
            "Function", start,
            name=name,
            return_type=return_type,
            params=params,
            body=body
        )

    def parse(self):
        functions = []

        while self.current() is not None:
            functions.append(self.function())

        return self.node(
            "Program", 0, functions=functions
        )


if __name__ == "__main__":
    source = """
    int add(int a, int b) {
        return a + b;
    }

    int main(void) {
        int x = 0;

        for (int i = 0; i < 5; i = i + 1) {
            x = add(x, i);
        }

        if (x == 10) {
            return 0;
        }

        return 1;
    }
    """

    try:
        tokens = tokenize(source)
        ast = Parser(tokens).parse()
        print(json.dumps(ast, indent=4))

    except ValueError as error:
        print(error, file=sys.stderr)
        sys.exit(1)