
class Symbol:
    def __init__(self, name, data_type, kind, symbol_id, span=None):
        self.name = name
        self.data_type = data_type
        self.kind = kind
        self.symbol_id = symbol_id
        self.span = span

    def __repr__(self):
        return (
            f"Symbol(name={self.name!r}, "
            f"type={self.data_type!r}, "
            f"kind={self.kind!r}, "
            f"id={self.symbol_id})"
        )


class FunctionInfo:
    def __init__(
        self,
        name,
        return_type,
        param_types,
        span=None,
        defined=False
    ):
        self.name = name
        self.return_type = return_type
        self.param_types = tuple(param_types)
        self.span = span
        self.defined = defined

    def __repr__(self):
        return (
            f"FunctionInfo(name={self.name!r}, "
            f"return_type={self.return_type!r}, "
            f"param_types={self.param_types!r}, "
            f"defined={self.defined})"
        )


class Scope:
    def __init__(self, parent=None):
        self.parent = parent
        self.symbols = {}

    def define(self, symbol):
        if symbol.name in self.symbols:
            return False

        self.symbols[symbol.name] = symbol
        return True

    def resolve(self, name):
        if name in self.symbols:
            return self.symbols[name]

        if self.parent is not None:
            return self.parent.resolve(name)

        return None


class SymbolTable:
    def __init__(self):
        self.current_scope = Scope()
        self.next_id = 1
        self.functions = {}

    # Scope management

    def enter_scope(self):
        self.current_scope = Scope(self.current_scope)

    def exit_scope(self):
        if self.current_scope.parent is not None:
            self.current_scope = self.current_scope.parent

    # Variable and parameter management

    def define(self, name, data_type, kind, span=None):
        symbol = Symbol(
            name=name,
            data_type=data_type,
            kind=kind,
            symbol_id=self.next_id,
            span=span
        )

        if not self.current_scope.define(symbol):
            return None

        self.next_id += 1
        return symbol

    def resolve(self, name):
        return self.current_scope.resolve(name)

    # Function management

    def declare_function(
        self,
        name,
        return_type,
        param_types,
        span=None,
        is_definition=False
    ):
        param_types = tuple(param_types)

        if name not in self.functions:
            info = FunctionInfo(
                name=name,
                return_type=return_type,
                param_types=param_types,
                span=span,
                defined=is_definition
            )

            self.functions[name] = info
            return info

        existing = self.functions[name]

        if (
            existing.return_type != return_type
            or existing.param_types != param_types
        ):
            raise ValueError(
                f"Incompatible declaration of function '{name}'"
            )

        if is_definition:
            if existing.defined:
                raise ValueError(
                    f"Multiple definitions of function '{name}'"
                )

            existing.defined = True

        return existing

    def resolve_function(self, name):
        return self.functions.get(name)

    def all_functions(self):
        return self.functions.values()

    