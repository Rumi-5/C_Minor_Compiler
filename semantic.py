from lexer import tokenize
from parser import Parser
from symbol_table import SymbolTable


class SemanticError(Exception):
    def __init__(self, category, message, span=None):
        self.category = category
        self.message = message
        self.span = span or {}

        file_name = self.span.get("file", "<input>")
        start = self.span.get("start", [0, 0])
        line, column = start

        super().__init__(
            f"{file_name}:{line}:{column}: "
            f"{category}: {message}"
        )


class SemanticAnalyzer:
    def __init__(self):
        self.symbols = SymbolTable()
        self.errors = []
        self.current_function = None
        self.loop_depth = 0

    def error(self, category, message, node=None):
        span = node.get("span", {}) if node else {}
        self.errors.append(
            SemanticError(category, message, span)
        )

    def analyze(self, program):
        functions = program.get("functions", [])

        # Process functions in source order.
        for function in functions:
            self.register_function(function)

        # Validate main function.
        main = self.symbols.resolve_function("main")

        if main is None:
            self.error(
                "NAME_ERROR",
                "Program must define main()"
            )
        elif (
            main.return_type != "int"
            or main.param_types != ()
            or not main.defined
        ):
            self.error(
                "TYPE_ERROR",
                "main must be defined as int main(void)"
            )

        # Every declared function must have a definition.
        for function in self.symbols.all_functions():
            if not function.defined:
                self.error(
                    "NAME_ERROR",
                    f"Function '{function.name}' is declared "
                    "but not defined",
                    {"span": function.span} if function.span else None
                )

        # Analyze function bodies.
        for function in functions:
            if function["type"] == "Function":
                self.analyze_function(function)

        if self.errors:
            raise self.errors[0]

        return program

    def register_function(self, node):
        name = node["name"]
        return_type = node["return_type"]
        param_types = [
            parameter["data_type"]
            for parameter in node.get("params", [])
        ]

        is_definition = node["type"] == "Function"

        try:
            self.symbols.declare_function(
                name,
                return_type,
                param_types,
                span=node.get("span"),
                is_definition=is_definition
            )
        except ValueError as error:
            self.error("CALL_ERROR", str(error), node)

    def analyze_function(self, function):
        self.current_function = function
        self.symbols.enter_scope()
        self.loop_depth = 0

        for parameter in function.get("params", []):
            name = parameter.get("name")

            if name is None:
                continue

            symbol = self.symbols.define(
                name,
                parameter["data_type"],
                "parameter",
                parameter.get("span")
            )

            if symbol is None:
                self.error(
                    "NAME_ERROR",
                    f"Duplicate parameter '{name}'",
                    parameter
                )

        # The function body shares the parameter scope.
        self.analyze_block(function["body"], create_scope=False)

        self.symbols.exit_scope()
        self.current_function = None

    def analyze_block(self, block, create_scope=True):
        if create_scope:
            self.symbols.enter_scope()

        for item in block.get("items", []):
            self.analyze_statement(item)

        if create_scope:
            self.symbols.exit_scope()

    def analyze_statement(self, node):
        kind = node["type"]

        if kind == "Block":
            self.analyze_block(node)
            return

        if kind == "Declaration":
            name = node["name"]

            symbol = self.symbols.define(
                name,
                "int",
                "variable",
                node.get("span")
            )

            if symbol is None:
                self.error(
                    "NAME_ERROR",
                    f"Duplicate declaration of '{name}'",
                    node
                )

            if node.get("value") is not None:
                self.analyze_expression(node["value"])

            return

        if kind == "ExpressionStatement":
            self.analyze_expression(node["value"])
            return

        if kind == "If":
            self.analyze_expression(node["condition"])
            self.analyze_statement(node["body"])

            if node.get("alternative") is not None:
                self.analyze_statement(node["alternative"])

            return

        if kind == "While":
            self.analyze_expression(node["condition"])

            self.loop_depth += 1
            self.analyze_statement(node["body"])
            self.loop_depth -= 1
            return

        if kind == "For":
            self.symbols.enter_scope()

            if node.get("init") is not None:
                if isinstance(node["init"], dict):
                    if node["init"]["type"] == "Declaration":
                        self.analyze_statement(node["init"])
                    else:
                        self.analyze_expression(node["init"])

            if node.get("condition") is not None:
                self.analyze_expression(node["condition"])

            if node.get("update") is not None:
                self.analyze_expression(node["update"])

            self.loop_depth += 1
            self.analyze_statement(node["body"])
            self.loop_depth -= 1

            self.symbols.exit_scope()
            return

        if kind == "Return":
            self.analyze_return(node)
            return

        if kind in ("Break", "Continue"):
            if self.loop_depth == 0:
                self.error(
                    "CONTROL_FLOW_ERROR",
                    f"'{kind.lower()}' used outside a loop",
                    node
                )
            return

        if kind in ("Empty",):
            return

        self.error(
            "TYPE_ERROR",
            f"Unsupported statement '{kind}'",
            node
        )

        return_type = self.current_function["return_type"]
        value = node.get("value")
    def analyze_return(self, node):
        return_type = self.current_function["return_type"]
        value = node.get("value")

        if return_type == "int":
            if value is None:
                self.error(
                    "RETURN_ERROR",
                    "int function must return an integer expression",
                    node
                )
            else:
                actual_type = self.analyze_expression(value)

                if actual_type != "int":
                    self.error(
                        "TYPE_ERROR",
                        "Return statement requires an int expression",
                        node
                    )

        elif return_type == "void":
            if value is not None:
                self.error(
                    "RETURN_ERROR",
                    "void function cannot return a value",
                    node
                )
                self.analyze_expression(value)
    def analyze_expression(self, node):
        kind = node["type"]

        if kind == "Number":
            return "int"

        if kind == "Identifier":
            symbol = self.symbols.resolve(node["name"])

            if symbol is None:
                function = self.symbols.resolve_function(node["name"])

                if function is not None:
                    self.error(
                        "TYPE_ERROR",
                        f"Function '{node['name']}' used as a variable",
                        node
                    )
                else:
                    self.error(
                        "NAME_ERROR",
                        f"Undeclared variable '{node['name']}'",
                        node
                    )

                return None

            return symbol.data_type

        if kind == "Group":
            return self.analyze_expression(node["value"])

        if kind == "Call":
            return self.analyze_call(node)

        if kind == "UnaryExpression":
            operand_type = self.analyze_expression(
                node["operand"]
            )

            if operand_type != "int":
                self.error(
                    "TYPE_ERROR",
                    "Unary operator requires an int operand",
                    node
                )

            return "int"

        if kind in ("BinaryExpression", "Assignment"):
            left_type = self.analyze_expression(node["left"])
            right_type = self.analyze_expression(node["right"])
            operator = node["operator"]

            if kind == "Assignment":
                left = node["left"]

                if left["type"] != "Identifier":
                    if left["type"] == "Group":
                        target = left["value"]
                    else:
                        target = left

                    if target["type"] != "Identifier":
                        self.error(
                            "TYPE_ERROR",
                            "Assignment target must be a variable",
                            node
                        )

                if left_type != "int" or right_type != "int":
                    self.error(
                        "TYPE_ERROR",
                        "Assignment requires int operands",
                        node
                    )

                return "int"

            if left_type != "int" or right_type != "int":
                self.error(
                    "TYPE_ERROR",
                    f"Operator '{operator}' requires int operands",
                    node
                )

            return "int"

        self.error(
            "TYPE_ERROR",
            f"Unsupported expression '{kind}'",
            node
        )

        return None

    def analyze_call(self, node):
        name = node["name"]
        arguments = node.get("arguments", [])

        function = self.symbols.resolve_function(name)

        for argument in arguments:
            self.analyze_expression(argument)

        if function is None:
            self.error(
                "CALL_ERROR",
                f"Call to undeclared function '{name}'",
                node
            )
            return None

        if len(arguments) != len(function.param_types):
            self.error(
                "CALL_ERROR",
                f"Function '{name}' expects "
                f"{len(function.param_types)} arguments, "
                f"got {len(arguments)}",
                node
            )

        if len(arguments) > 6:
            self.error(
                "CALL_ERROR",
                "Maximum 6 arguments are allowed",
                node
            )

        if function.return_type == "void":
            return "void"

        return "int"


def analyze(program):
    analyzer = SemanticAnalyzer()
    return analyzer.analyze(program)


def compile_semantic(source, path="sample.cm"):
    tokens = tokenize(source, path)
    program = Parser(tokens, path).parse()
    return analyze(program)


if __name__ == "__main__":
    import sys

    file_path = (
        sys.argv[1] if len(sys.argv) > 1 else "sample.cm"
    )

    with open(file_path, "r", encoding="utf-8") as file:
        source = file.read()

    try:
        compile_semantic(source, file_path)
        print("Semantic analysis: PASS")
    except (SemanticError, ValueError) as error:
        print(error)
        raise SystemExit(1)



