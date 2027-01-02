#!/usr/bin/env python3
"""Reject blocking calls in dashboard coroutine bodies."""

import ast
from pathlib import Path

BLOCKING = {"subprocess.run", "subprocess.check_output", "time.sleep",
            "requests.get", "requests.post"}


class Check(ast.NodeVisitor):
    def __init__(self, path):
        self.path = path
        self.errors = 0
        self.seen = set()

    def visit_Module(self, node):
        self.module = self.helpers(node)
        self.methods = {}
        self.generic_visit(node)

    @staticmethod
    def helpers(node):
        return {fn.name: fn for fn in node.body if isinstance(fn, ast.FunctionDef)}

    def visit_ClassDef(self, node):
        previous = self.methods
        self.methods = self.helpers(node)
        self.generic_visit(node)
        self.methods = previous

    def visit_AsyncFunctionDef(self, node):
        for statement in node.body:
            self.visit(statement)

    def visit_FunctionDef(self, node):
        # Nested coroutines are checked independently.
        for child in ast.walk(node):
            if isinstance(child, ast.AsyncFunctionDef):
                self.visit(child)

    def visit_Lambda(self, node):
        pass

    def visit_Call(self, node):
        name = ast.unparse(node.func)
        if name in BLOCKING and node not in self.seen:
            print(f"{self.path}:{node.lineno} {name}")
            self.errors += 1
            self.seen.add(node)
        helper = self.module.get(name)
        if name.startswith(("self.", "cls.")):
            helper = self.methods.get(name.split(".", 1)[1])
        if helper and helper not in self.seen:
            self.seen.add(helper)
            methods = self.methods
            if helper in self.module.values():
                self.methods = {}
            for statement in helper.body:
                self.visit(statement)
            self.methods = methods
        self.generic_visit(node)


def main():
    root = Path(__file__).resolve().parents[2]
    files = sorted((root / "dashboard/backend").rglob("*.py"))
    if not files:
        raise SystemExit("No dashboard sources found")
    errors = 0
    for path in files:
        check = Check(path.relative_to(root))
        check.visit(ast.parse(path.read_bytes(), filename=str(path)))
        errors += check.errors
    print(f"{errors} blocking calls")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
