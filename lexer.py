import re

KEYWORDS = set(
    "int void if else while for break continue return".split()
)

RESERVED = set("""
alignas alignof auto bool case char const constexpr
default do double enum extern false float goto inline
long nullptr register restrict short signed sizeof static
static_assert struct switch thread_local true typedef
typeof typeof_unqual union unsigned volatile _Alignas
_Alignof _Atomic _BitInt _Bool _Complex _Decimal32
_Decimal64 _Decimal128 _Generic _Imaginary _Noreturn
_Static_assert _Thread_local
""".split())

PATTERN = re.compile(
    r"(?P<SPACE>[ \t\v\f\n]+|\r\n)"
    r"|(?P<COMMENT>//[^\r\n]*|/\*[\s\S]*?\*/)"
    r"|(?P<NUMBER>[0-9][A-Za-z0-9_.']*)"
    r"|(?P<NAME>[A-Za-z_][A-Za-z0-9_]*)"
    r"|(?P<BADOP><<=|>>=|\+\+|--|->|\+=|-=|\*=|/=|%=|&=|\|=|\^=|<<|>>|\.\.\.|<:|:>|<%|%>|::)"
    r"|(?P<OPERATOR>==|!=|<=|>=|&&|\|\||[+\-*/%=<>!])"
    r"|(?P<SEPARATOR>[(){};,])"
    r"|(?P<BAD>[?&|^~.\[\]:\"'])"
)


def tokenize(source, path="sample.cm"):
    tokens = []
    position = 0
    line = 1
    column = 1
    line_start = True

    def error(code, message):
        raise ValueError(
            f"{path}:{line}:{column}: error: {code}: {message}"
        )

    while position < len(source):

        if source.startswith(("#", "%:"), position):
            if line_start:
                error(
                    "UNSUPPORTED_PREPROCESSING_DIRECTIVE",
                    "Directive not allowed"
                )
            error("LEXICAL_ERROR", "Unexpected directive marker")

        if source.startswith(("\\\n", "\\\r\n"), position):
            error(
                "UNSUPPORTED_LINE_SPLICING",
                "Line splicing not allowed"
            )

        if source.startswith("/*", position):
            if source.find("*/", position + 2) == -1:
                error("LEXICAL_ERROR", "Unterminated comment")

        match = PATTERN.match(source, position)

        if not match:
            error("LEXICAL_ERROR", "Invalid character")

        word = match.group()
        kind = match.lastgroup

        if not word.isascii():
            error("LEXICAL_ERROR", "Non-ASCII character")

        if kind == "NUMBER":
            if (
                not re.fullmatch(r"0|[1-9][0-9]*", word)
                or len(word) > 10
                or int(word) > 2147483647
            ):
                error("UNSUPPORTED_FEATURE", "Invalid integer")

            kind = "INTEGER"

        elif kind == "NAME":
            if word in RESERVED:
                error("UNSUPPORTED_FEATURE", "Reserved keyword")

            if word in KEYWORDS:
                kind = "KEYWORD"
            else:
                kind = "IDENTIFIER"

        elif kind in ("BADOP", "BAD"):
            error("UNSUPPORTED_FEATURE", "Unsupported token")

        if kind not in ("SPACE", "COMMENT"):
            tokens.append(
                (kind, word, path, line, column)
            )
            line_start = False

        for char in word:
            if char == "\n":
                line += 1
                column = 1
                line_start = True
            else:
                column += 1

        position = match.end()

    return tokens


if __name__ == "__main__":
    source = """int main(void) {
    // Sample program
    int a = 10;
    return a;
}"""

    for token in tokenize(source):
        print(token)