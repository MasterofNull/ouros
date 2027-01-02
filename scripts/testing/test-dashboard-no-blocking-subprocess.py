#!/usr/bin/env python3
"""Reject blocking calls in dashboard coroutine bodies."""

import ast
from pathlib import Path

BLOCKING = {"subprocess.run", "subprocess.check_output", "time.sleep",
            "requests.get", "requests.post"}


class Check(ast.NodeVisitor):
    def __init__(self, path):
        self.path = path
        self.active = False
        self.errors = 0

    def visit_AsyncFunctionDef(self, node):
        previous = self.active
        self.active = True
        self.generic_visit(node)
        self.active = previous

    def visit_FunctionDef(self, node):
        previous = self.active
        self.active = False
        self.generic_visit(node)
        self.active = previous

    visit_Lambda = visit_FunctionDef

    def visit_Call(self, node):
        if self.active and ast.unparse(node.func) in BLOCKING:
            print(f"{self.path}:{node.lineno} {ast.unparse(node.func)}")
            self.errors += 1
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
