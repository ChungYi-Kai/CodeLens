"""Python parser: stdlib `ast` only, nothing extra to install.

How it works: ast.parse() turns source code into a syntax tree. We walk
the tree with an ast.NodeVisitor and pick out the nodes we care about:
  - FunctionDef  -> a function definition (name, line, parameter names)
  - Call         -> a call. func is a Name for plain calls like print(...),
                    an Attribute for method calls like nums.append(...)
                    (we record "append").
  - Name         -> a variable name. We skip the function part of a Call,
                    so print/circle_area don't end up in the variables list.
  - Import / ImportFrom -> imported module names.
Then we fill in the shared ParseResult (see models.py).
"""

import ast

from .models import CallInfo, FunctionInfo, ParseResult


class _Visitor(ast.NodeVisitor):
    def __init__(self):
        self.functions_defined = []
        self.functions_called = []
        self.variables = []
        self.imports = []

    def visit_FunctionDef(self, node):
        params = [a.arg for a in node.args.args]
        self.functions_defined.append(
            FunctionInfo(name=node.name, line=node.lineno, params=params)
        )
        self.generic_visit(node)

    def visit_Call(self, node):
        name = None
        func = node.func
        if isinstance(func, ast.Name):
            name = func.id
        elif isinstance(func, ast.Attribute):
            name = func.attr
        if name:
            self.functions_called.append(CallInfo(name=name, line=node.lineno))
        # Visit the object of a method call (e.g. `text` in text.split()),
        # and any chained calls (e.g. the inner strip() in a.strip().lower()),
        # but NOT a plain function name: the function being called is a call,
        # not a variable.
        if isinstance(func, ast.Attribute):
            self.visit(func.value)
        for arg in node.args:
            self.visit(arg)
        for kw in node.keywords:
            self.visit(kw.value)

    def visit_Name(self, node):
        self.variables.append(node.id)
        self.generic_visit(node)

    def visit_Import(self, node):
        for alias in node.names:
            self.imports.append(alias.name.split(".")[0])
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        if node.module:
            self.imports.append(node.module.split(".")[0])
        self.generic_visit(node)


def parse_python(code: str) -> ParseResult:
    """Parse Python source and return a unified ParseResult."""
    tree = ast.parse(code)
    visitor = _Visitor()
    visitor.visit(tree)
    return ParseResult(
        language="python",
        functions_defined=visitor.functions_defined,
        functions_called=visitor.functions_called,
        variables=visitor.variables,
        imports=visitor.imports,
    )
