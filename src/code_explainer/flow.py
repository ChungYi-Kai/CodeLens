"""Execution flow tracer (M1): outline the code's execution order.

Produces an ordered list of steps: {"line": int, "depth": int, "text": str}.
Function bodies are shown indented under their definition (they run when
the function is called). Branches and loops show their bodies indented too.
"""

import ast

import tree_sitter_cpp as tscpp
from tree_sitter import Language, Parser

from .cpp_parser import (
    _call_name,
    _function_name,
    _function_params,
    _include_name,
    _text,
)

_CPP = Language(tscpp.language())

_OP_SYMBOLS = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.Mod: "%"}


def _short(text, limit=40):
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[:limit] + "…"


def _unparse(node, limit=40):
    try:
        return _short(ast.unparse(node), limit)
    except Exception:
        return "…"


def trace_python(code: str) -> list:
    tree = ast.parse(code)
    steps = []

    def add(line, depth, text):
        steps.append({"line": line, "depth": depth, "text": text})

    def call_name(node):
        func = node.func
        if isinstance(func, ast.Name):
            return func.id
        if isinstance(func, ast.Attribute):
            return func.attr
        return "函数"

    def walk_stmt(stmt, depth):
        if isinstance(stmt, ast.FunctionDef):
            params = ", ".join(a.arg for a in stmt.args.args)
            add(stmt.lineno, depth, f"定义函数 {stmt.name}({params})")
            for s in stmt.body:
                walk_stmt(s, depth + 1)
        elif isinstance(stmt, ast.ClassDef):
            add(stmt.lineno, depth, f"定义类 {stmt.name}")
            for s in stmt.body:
                walk_stmt(s, depth + 1)
        elif isinstance(stmt, ast.If):
            add(stmt.lineno, depth, f"如果 {_unparse(stmt.test)}：")
            for s in stmt.body:
                walk_stmt(s, depth + 1)
            if stmt.orelse:
                add(stmt.lineno, depth, "否则：")
                for s in stmt.orelse:
                    walk_stmt(s, depth + 1)
        elif isinstance(stmt, ast.For):
            add(stmt.lineno, depth, f"对 {_unparse(stmt.target)} in {_unparse(stmt.iter)} 循环：")
            for s in stmt.body:
                walk_stmt(s, depth + 1)
        elif isinstance(stmt, ast.While):
            add(stmt.lineno, depth, f"当 {_unparse(stmt.test)} 时循环：")
            for s in stmt.body:
                walk_stmt(s, depth + 1)
        elif isinstance(stmt, ast.Return):
            value = _unparse(stmt.value) if stmt.value is not None else "（无）"
            add(stmt.lineno, depth, f"返回 {value}")
        elif isinstance(stmt, ast.Assign):
            targets = "、".join(_unparse(t) for t in stmt.targets)
            add(stmt.lineno, depth, f"把 {_unparse(stmt.value)} 赋值给 {targets}")
        elif isinstance(stmt, ast.AugAssign):
            op = _OP_SYMBOLS.get(type(stmt.op), "?")
            add(stmt.lineno, depth, f"{_unparse(stmt.target)} {op}= {_unparse(stmt.value)}")
        elif isinstance(stmt, ast.Expr):
            if isinstance(stmt.value, ast.Call):
                add(stmt.lineno, depth, f"调用 {call_name(stmt.value)}(...)")
            else:
                add(stmt.lineno, depth, f"执行 {_unparse(stmt.value)}")
        elif isinstance(stmt, ast.Import):
            names = "、".join(a.name for a in stmt.names)
            add(stmt.lineno, depth, f"引用 {names}")
        elif isinstance(stmt, ast.ImportFrom):
            add(stmt.lineno, depth, f"从 {stmt.module or ''} 引用")
        else:
            add(stmt.lineno, depth, f"执行 {_unparse(stmt)}")

    for stmt in tree.body:
        walk_stmt(stmt, 0)
    return steps


def trace_cpp(code: str) -> list:
    code_bytes = code.encode()
    parser = Parser(_CPP)
    tree = parser.parse(code_bytes)
    steps = []

    def add(node, depth, text):
        steps.append({"line": node.start_point[0] + 1, "depth": depth, "text": text})

    def node_text(node, limit=40):
        return _short(_text(code_bytes, node), limit)

    def find_body(node):
        body = node.child_by_field_name("body")
        if body is not None:
            return body
        for child in node.children:
            if child.type == "compound_statement":
                return child
        return None

    def header_text(node, body):
        if body is None:
            return node_text(node)
        raw = code_bytes[node.start_byte:body.start_byte].decode(errors="replace")
        return _short(raw)

    def walk(node, depth):
        t = node.type
        if t == "function_definition":
            name = _function_name(code_bytes, node)
            params = ", ".join(_function_params(code_bytes, node))
            add(node, depth, f"定义函数 {name}({params})")
            body = find_body(node)
            if body is not None:
                walk(body, depth + 1)
        elif t == "compound_statement":
            for child in node.children:
                if child.type in ("{", "}"):
                    continue
                walk(child, depth)
        elif t == "if_statement":
            cond = node.child_by_field_name("condition")
            cond_text = node_text(cond) if cond is not None else "…"
            add(node, depth, f"如果 {cond_text}：")
            cons = node.child_by_field_name("consequence")
            if cons is not None:
                walk(cons, depth + 1)
            alt = node.child_by_field_name("alternative")
            if alt is not None:
                add(node, depth, "否则：")
                walk(alt, depth + 1)
        elif t in ("for_statement", "for_range_loop"):
            body = find_body(node)
            add(node, depth, f"循环 {header_text(node, body)}：")
            if body is not None:
                walk(body, depth + 1)
        elif t == "while_statement":
            cond = node.child_by_field_name("condition")
            cond_text = node_text(cond) if cond is not None else "…"
            add(node, depth, f"当 {cond_text} 时循环：")
            body = find_body(node)
            if body is not None:
                walk(body, depth + 1)
        elif t == "return_statement":
            raw = node_text(node)
            value = raw[len("return"):].strip(" ;") if raw.startswith("return") else raw
            add(node, depth, f"返回 {value}")
        elif t == "declaration":
            add(node, depth, f"声明 {node_text(node)}")
        elif t == "expression_statement":
            child = next((c for c in node.children if c.is_named), None)
            if child is not None and child.type == "call_expression":
                name = _call_name(code_bytes, child)
                add(node, depth, f"调用 {name}(...)" if name else f"调用 {node_text(child)}")
            elif child is not None and child.type == "assignment_expression":
                add(node, depth, f"赋值：{node_text(child)}")
            elif "cout" in node_text(node):
                add(node, depth, f"输出 {node_text(node)}")
            else:
                add(node, depth, f"执行 {node_text(node)}")
        elif t == "preproc_include":
            name = _include_name(code_bytes, node)
            add(node, depth, f"引用 {name}" if name else "引用头文件")
        else:
            for child in node.children:
                if child.is_named:
                    walk(child, depth)

    walk(tree.root_node, 0)
    return steps
