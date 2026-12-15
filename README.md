# C Minor Compiler

## Member 1 – Compiler Frontend

### Responsibilities
- Environment and toolchain setup
- Lexical analysis and token generation
- Syntax analysis and AST construction
- Frontend error detection
- Frontend testing

### Technologies
- Python
- Ubuntu (WSL)
- LLVM
- GCC
- Visual Studio Code

### Project Files

- `lexer.py` – Lexical analyzer
- `parser.py` – Syntax analyzer and AST generator
- `sample.cm` – Sample C Minor program
- `test_frontend.py` – Positive tests
- `test_negative.py` – Negative tests
- `test_boundary.py` – Boundary tests
- `test_grammar.py` – Grammar and AST tests
- `outputs/` – Tokens, AST and test results

### Test Results

| Test Category | Passed |
|---|---:|
| Positive | 7/7 |
| Negative | 10/10 |
| Boundary | 12/12 |
| Grammar and AST | 8/8 |
| Total | 37/37 |

### Integration

The `tokenize()` function generates tokens. The `Parser(tokens).parse()` function produces the AST for semantic analysis.

### Status

Initial frontend implementation and testing are complete. Full requirement verification, robustness testing and integration with semantic analysis and backend components remain pending.

### AI Assistance

ChatGPT was used to assist with environment setup, implementation, debugging, testing and documentation. The team must review and understand the implementation and follow the course academic integrity policy.

# Team Contributions

## Member 2 – Parser & Semantic Analysis

- Implemented syntax parsing and AST generation.
- Developed semantic analysis and error detection.
- Implemented symbol table management.
- Developed Student Intermediate Representation (IR) generation.
- Added support for functions, declarations, expressions, and control-flow statements.

## Member 3 – LLVM Backend & Compiler Integration

- Implemented LLVM IR generation from the AST.
- Added arithmetic operations and comparison support.
- Implemented function calls and recursion.
- Added code generation for `if-else`, `while`, and `for` loops.
- Implemented `break` and `continue` support.
- Integrated compiler components through the command-line interface.
- Integrated Clang for Linux x86-64 assembly generation.
- Developed backend unit tests and Linux compilation validation.

## Testing Results

| Test Category | Passed |
|---|---:|
| Positive Tests | 7/7 |
| Negative Tests | 10/10 |
| Boundary Tests | 12/12 |
| Grammar & AST Tests | 8/8 |
| LLVM Backend Tests | 6/6 |
| **Total** | **43/43** |

### Backend Validation
- LLVM IR generation
- Assembly generation using Clang
- Object file generation and ELF x86-64 validation
- Linux executable validation
- GitHub Actions workflow integration

**Course:** Compiler Construction  
**Institution:** Metropolitan University  
**Department:** Computer Science & Engineering

