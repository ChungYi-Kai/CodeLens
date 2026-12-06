"""C++ parser: tree-sitter (pip install tree-sitter tree-sitter-cpp).

Verified working 2026-12-06: parses cleanly, no errors.

How it works: tree-sitter turns C++ source into a syntax tree, just like
ast does for Python. We walk the tree and pick out the node types we care
about (see plan-m0.md):
  - function_definition -> a defined function (name + parameters)
  - call_expression     -> a call (add, sort, begin, ...)
  - preproc_include     -> an #include
  - declaration         -> a variable declaration
Then we fill in the shared ParseResult (see models.py).
"""

import tree_sitter_cpp as tscpp
from tree_sitter import Language, Parser

from .models import CallInfo, FunctionInfo, ParseResult

_CPP = Language(tscpp.language())


def _text(code_bytes: bytes, node) -> str:
    return code_bytes[node.start_byte:node.end_byte].decode(errors="replace")


def _last_identifier(code_bytes, node):
    """Last `identifier` child of a qualified name (std::sort -> sort)."""
    ident = None
    for child in node.children:
        if child.type == "identifier":
            ident = child
    return _text(code_bytes, ident) if ident is not None else None


def _decl_identifier(code_bytes, node):
    """Variable name inside a declarator (drills through * / [] / = ...)."""
    if node is None:
        return None
    if node.type == "identifier":
        return _text(code_bytes, node)
    inner = node.child_by_field_name("declarator")
    if inner is not None:
        return _decl_identifier(code_bytes, inner)
    for child in node.children:
        if child.type == "identifier":
            return _text(code_bytes, child)
    return None


def _function_name(code_bytes, node):
    declarator = node.child_by_field_name("declarator")
    if declarator is None:
        return None
    inner = declarator.child_by_field_name("declarator")
    if inner is None:
        return None
    if inner.type == "identifier":
        return _text(code_bytes, inner)
    if inner.type == "qualified_identifier":
        return _last_identifier(code_bytes, inner)
    return None


def _function_params(code_bytes, node):
    params = []
    declarator = node.child_by_field_name("declarator")
    if declarator is None:
        return params
    plist = declarator.child_by_field_name("parameters")
    if plist is None:
        return params
    for child in plist.children:
        if child.type != "parameter_declaration":
            continue
        name = _decl_identifier(code_bytes, child.child_by_field_name("declarator"))
        if name:
            params.append(name)
    return params


def _call_name(code_bytes, node):
    func = node.child_by_field_name("function")
    if func is None:
        return None
    if func.type == "identifier":
        return _text(code_bytes, func)
    if func.type == "qualified_identifier":
        return _last_identifier(code_bytes, func)
    if func.type == "field_expression":
        field = func.child_by_field_name("field")
        return _text(code_bytes, field) if field is not None else None
    return None


def _include_name(code_bytes, node):
    for child in node.children:
        if child.type in ("system_lib_string", "string_literal"):
            return _text(code_bytes, child).strip('<>"')
    return None


def parse_cpp(code: str) -> ParseResult:
    """Parse C++ source and return a unified ParseResult."""
    code_bytes = code.encode()
    parser = Parser(_CPP)
    tree = parser.parse(code_bytes)
    result = ParseResult(language="cpp")

    def walk(node):
        line = node.start_point[0] + 1
        if node.type == "function_definition":
            name = _function_name(code_bytes, node)
            if name:
                result.functions_defined.append(
                    FunctionInfo(
                        name=name,
                        line=line,
                        params=_function_params(code_bytes, node),
                    )
                )
        elif node.type == "call_expression":
            name = _call_name(code_bytes, node)
            if name:
                result.functions_called.append(CallInfo(name=name, line=line))
        elif node.type == "preproc_include":
            name = _include_name(code_bytes, node)
            if name:
                result.imports.append(name)
        elif node.type == "declaration":
            decl = node.child_by_field_name("declarator")
            # Skip function prototypes (int f();) -- not variables.
            if decl is None or decl.type != "function_declarator":
                name = _decl_identifier(code_bytes, decl)
                if name:
                    result.variables.append(name)
        for child in node.children:
            walk(child)

    walk(tree.root_node)
    return result
