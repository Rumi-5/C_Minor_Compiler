
from lexer import tokenize
from parser import Parser
from semantic import compile_semantic


class IRGenerator:
    def __init__(self):
        self.instructions = []
        self.temp_count = 0
        self.label_count = 0
        self.loop_stack = []

    def emit(self, instruction):
        self.instructions.append(instruction)

    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def emit_label(self, label):
        self.emit(f"{label}:")

    def generate(self, ast):
        for function in ast.get("functions", []):
            if function["type"] == "FunctionPrototype":
                self.generate_prototype(function)
            elif function["type"] == "Function":
                self.generate_function(function)

        return "\n".join(self.instructions)

    def generate_prototype(self, node):
        params = ", ".join(
            param["data_type"] for param in node.get("params", [])
        )
        self.emit(
            f"DECLARE {node['return_type']} "
            f"{node['name']}({params})"
        )

    def generate_function(self, node):
        self.emit("")
        self.emit(f"FUNCTION {node['name']}")

        for param in node.get("params", []):
            self.emit(f"PARAM {param['name']}")

        self.generate_block(node["body"])

        self.emit(f"END FUNCTION {node['name']}")

    def generate_block(self, node):
        for statement in node.get("items", []):
            self.generate_statement(statement)

    def generate_statement(self, node):
        kind = node["type"]

        if kind == "Block":
            self.generate_block(node)

        elif kind == "Declaration":
            name = node["name"]
            value = node.get("value")

            if value is not None:
                result = self.generate_expression(value)
                self.emit(f"{name} = {result}")

        elif kind == "ExpressionStatement":
            self.generate_expression(node["value"])

        elif kind == "Return":
            value = node.get("value")

            if value is None:
                self.emit("RETURN")
            else:
                result = self.generate_expression(value)
                self.emit(f"RETURN {result}")

        elif kind == "If":
            self.generate_if(node)

        elif kind == "While":
            self.generate_while(node)

        elif kind == "For":
            self.generate_for(node)

        elif kind == "Break":
            if self.loop_stack:
                self.emit(f"GOTO {self.loop_stack[-1][0]}")

        elif kind == "Continue":
            if self.loop_stack:
                self.emit(f"GOTO {self.loop_stack[-1][1]}")

        elif kind == "Empty":
            pass

        else:
            raise ValueError(f"Unsupported statement: {kind}")

    def generate_if(self, node):
        condition = self.generate_expression(node["condition"])

        else_label = self.new_label()
        end_label = self.new_label()

        self.emit(f"IF_FALSE {condition} GOTO {else_label}")

        self.generate_statement(node["body"])

        if node.get("alternative") is not None:
            self.emit(f"GOTO {end_label}")
            self.emit_label(else_label)
            self.generate_statement(node["alternative"])
            self.emit_label(end_label)
        else:
            self.emit_label(else_label)

    def generate_while(self, node):
        start_label = self.new_label()
        end_label = self.new_label()

        self.emit_label(start_label)

        condition = self.generate_expression(node["condition"])
        self.emit(f"IF_FALSE {condition} GOTO {end_label}")

        self.loop_stack.append((end_label, start_label))
        self.generate_statement(node["body"])
        self.loop_stack.pop()

        self.emit(f"GOTO {start_label}")
        self.emit_label(end_label)

    def generate_for(self, node):
        init = node.get("init")
        condition_node = node.get("condition")
        update = node.get("update")

        if init is not None:
            if init["type"] == "Declaration":
                self.generate_statement(init)
            else:
                self.generate_expression(init)

        condition_label = self.new_label()
        update_label = self.new_label()
        end_label = self.new_label()

        self.emit_label(condition_label)

        if condition_node is not None:
            condition = self.generate_expression(condition_node)
            self.emit(f"IF_FALSE {condition} GOTO {end_label}")

        self.loop_stack.append((end_label, update_label))
        self.generate_statement(node["body"])
        self.loop_stack.pop()

        self.emit_label(update_label)

        if update is not None:
            self.generate_expression(update)

        self.emit(f"GOTO {condition_label}")
        self.emit_label(end_label)

    def generate_expression(self, node):
        kind = node["type"]

        if kind == "Number":
            return str(node["value"])

        elif kind == "Identifier":
            return node["name"]

        elif kind == "Group":
            return self.generate_expression(node["value"])

        elif kind == "Call":
            arguments = []

            for argument in node.get("arguments", []):
                arguments.append(self.generate_expression(argument))

            temp = self.new_temp()
            args = ", ".join(arguments)

            self.emit(f"{temp} = CALL {node['name']}({args})")
            return temp

        elif kind == "Assignment":
            left = node["left"]["name"]
            operator = node["operator"]
            right = self.generate_expression(node["right"])

            if operator == "=":
                self.emit(f"{left} = {right}")
            else:
                base_operator = operator[:-1]
                temp = self.new_temp()
                self.emit(f"{temp} = {left} {base_operator} {right}")
                self.emit(f"{left} = {temp}")

            return left

        elif kind == "BinaryExpression":
            left = self.generate_expression(node["left"])
            right = self.generate_expression(node["right"])

            temp = self.new_temp()
            operator = node["operator"]

            self.emit(f"{temp} = {left} {operator} {right}")
            return temp

        elif kind == "UnaryExpression":
            operator = node["operator"]
            operand_node = node["operand"]

            if operator in ("++", "--"):
                operand = self.generate_expression(operand_node)
                temp = self.new_temp()
                arithmetic = "+" if operator == "++" else "-"
                self.emit(f"{temp} = {operand} {arithmetic} 1")
                self.emit(f"{operand} = {temp}")
                return temp

            operand = self.generate_expression(operand_node)
            temp = self.new_temp()
            self.emit(f"{temp} = {operator}{operand}")
            return temp

        else:
            raise ValueError(f"Unsupported expression: {kind}")


def generate_ir(source, path="sample.cm"):
    # Run semantic analysis before generating IR.
    compile_semantic(source, path)

    tokens = tokenize(source, path)
    ast = Parser(tokens, path).parse()

    generator = IRGenerator()
    return generator.generate(ast)


if __name__ == "__main__":
    import sys

    file_path = sys.argv[1] if len(sys.argv) > 1 else "sample.cm"

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            source_code = file.read()

        result = generate_ir(source_code, file_path)

        print("=== Intermediate Representation ===")
        print(result)

    except Exception as error:
        print(f"IR Generation Error: {error}")
        sys.exit(1)
