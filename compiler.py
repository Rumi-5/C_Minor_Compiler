from semantic import analyze, SemanticError
from ir import IRGenerator
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

from pathlib import Path

from lexer import tokenize
from parser import Parser
from llvm_backend import LLVMBackend


VERSION = "1.0.0"


def find_clang():
    """Find the installed LLVM Clang executable."""

    clang = shutil.which("clang")

    if clang:
        return clang

    windows_clang = Path(r"C:\Program Files\LLVM\bin\clang.exe")

    if windows_clang.exists():
        return str(windows_clang)

    raise RuntimeError(
        "LLVM Clang not found. Install LLVM or add clang to PATH."
    )


def atomic_write(path, content):
    """Write output safely without destroying an existing file."""

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    fd, temp_path = tempfile.mkstemp(
        prefix=path.stem + "_",
        suffix=path.suffix,
        dir=str(path.parent)
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as file:
            file.write(content)

        os.replace(temp_path, path)

    except Exception:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise


def collect_symbols(node, symbols=None):
    """Collect function and variable names from the AST."""

    if symbols is None:
        symbols = {
            "functions": [],
            "variables": []
        }

    if isinstance(node, dict):
        kind = node.get("type")

        if kind in ("Function", "FunctionPrototype"):
            symbols["functions"].append({
                "name": node.get("name"),
                "return_type": node.get("return_type")
            })

        elif kind == "Declaration":
            symbols["variables"].append(node.get("name"))

        for value in node.values():
            collect_symbols(value, symbols)

    elif isinstance(node, list):
        for item in node:
            collect_symbols(item, symbols)

    return symbols


def build_argument_parser():
    parser = argparse.ArgumentParser(
        prog="cminorcc",
        description="C-Minor Compiler - LLVM Backend"
    )

    parser.add_argument(
        "source",
        nargs="?",
        help="Input C-Minor source file"
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"C-Minor Compiler {VERSION}"
    )

    parser.add_argument(
        "--backend",
        choices=["llvm", "qbe"],
        default="llvm",
        help="Select backend"
    )

    parser.add_argument(
        "--check",
        action="store_true",
        help="Check source without generating output"
    )

    parser.add_argument(
        "--dump-tokens",
        action="store_true",
        help="Display lexer tokens"
    )

    parser.add_argument(
        "--dump-ast",
        action="store_true",
        help="Display parsed AST"
    )

    parser.add_argument(
        "--dump-symbols",
        action="store_true",
        help="Display collected symbols"
    )

    parser.add_argument(
        "--dump-ir",
        action="store_true",
        help="Display Student IR"
    )

    parser.add_argument(
        "--emit-backend-ir",
        action="store_true",
        help="Generate LLVM IR (.ll)"
    )

    parser.add_argument(
        "--capabilities",
        action="store_true",
        help="Display supported compiler features"
    )

    parser.add_argument(
        "-o",
        "--output",
        help="Specify output file"
    )

    return parser


def compile_source(args):
    if args.backend == "qbe":
        raise RuntimeError(
            "QBE backend is not implemented. Use --backend=llvm."
        )

    source_path = Path(args.source)

    if not source_path.exists():
        raise RuntimeError(
            f"Source file not found: {source_path}"
        )

    if not source_path.is_file():
        raise RuntimeError(
            f"Not a regular file: {source_path}"
        )

    source = source_path.read_text(encoding="utf-8")

    # Lexical analysis
    tokens = tokenize(source, path=str(source_path))

    if args.dump_tokens:
        for token in tokens:
            print(token)

    # Syntax analysis
    ast = Parser(tokens).parse()
    # Semantic Analysis
    analyze(ast)

    # Generate Student IR
    student_ir = IRGenerator().generate(ast)
    if args.dump_ast:
        print(json.dumps(ast, indent=4, ensure_ascii=False, default=str))

    if args.dump_symbols:
        symbols = collect_symbols(ast)
        print(json.dumps(symbols, indent=4, ensure_ascii=False))

    if args.dump_ir:
        print("=== Intermediate Representation ===")
        print(student_ir)
        return 0

    if args.check:
        print("Source check successful.")
        return 0

    # LLVM Backend
    llvm_ir = LLVMBackend().generate(ast)

    if args.emit_backend_ir:
        output_path = (
            Path(args.output)
            if args.output
            else source_path.with_suffix(".ll")
        )

        atomic_write(output_path, llvm_ir)
        print(f"LLVM IR generated: {output_path}")
        return 0

    # Generate Linux x86-64 assembly using LLVM Clang.
    clang = find_clang()

    output_path = (
        Path(args.output)
        if args.output
        else source_path.with_suffix(".s")
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    fd, temp_path = tempfile.mkstemp(
        prefix=output_path.stem + "_",
        suffix=".s",
        dir=str(output_path.parent)
    )
    os.close(fd)

    try:
        process = subprocess.run(
            [
                clang,
                "--target=x86_64-pc-linux-gnu",
                "-x",
                "ir",
                "-S",
                "-",
                "-o",
                temp_path
            ],
            input=llvm_ir,
            text=True,
            capture_output=True
        )

        if process.returncode != 0:
            raise RuntimeError(
                process.stderr.strip() or "LLVM backend failed."
            )

        os.replace(temp_path, output_path)

    except Exception:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise

    print(f"Assembly generated: {output_path}")
    return 0


def main():
    parser = build_argument_parser()
    args = parser.parse_args()

    if args.capabilities:
        print("C-Minor Compiler Capabilities")
        print("-----------------------------")
        print("LLVM backend: supported")
        print("QBE backend: not implemented")
        print("Target: x86_64-pc-linux-gnu")
        print("Input: C-Minor source")
        print("Output: LLVM IR / Linux assembly")
        return 0

    if not args.source:
        parser.error("an input source file is required")

    try:
        return compile_source(args)

    except (ValueError, RuntimeError, OSError, SemanticError) as error:
        print(f"cminorcc: error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
