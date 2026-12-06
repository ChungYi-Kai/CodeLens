"""Better-code suggestions (M2): rule-based rewrites, no LLM needed.

Each rule returns {rule, line, message, example}.
Python rules:
  R1  loop that only appends -> list comprehension
  R2  range(len(x)) -> enumerate(x)
  R3  string += inside a loop -> join
  R4  open() without with -> with open(...)
C++ rules:
  C1  index loop over .size() -> range-for
  C2  std::endl -> '\\n'
  C3  C-style array -> std::vector / std::array
"""

import ast

import tree_sitter_cpp as tscpp
from tree_sitter import Language, Parser

from .cpp_parser import _text

_CPP = Language(tscpp.language())


def suggest_python(code: str) -> list:
    tree = ast.parse(code)

    # Pre-pass: which names hold a string, or an empty list? Used as guards
    # so the rules don't fire on the wrong types (e.g. total += n is an int).
    string_vars = set()
    empty_list_vars = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if not isinstance(target, ast.Name):
                continue
            if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                string_vars.add(target.id)
            elif isinstance(node.value, ast.List) and len(node.value.elts) == 0:
                empty_list_vars.add(target.id)

    suggestions = []

    class Visitor(ast.NodeVisitor):
        def __init__(self):
            self.has_with = False
            self.open_lines = []

        def visit_With(self, node):
            self.has_with = True
            self.generic_visit(node)

        def visit_Call(self, node):
            # R2: range(len(x)) -> enumerate(x)
            if (
                isinstance(node.func, ast.Name)
                and node.func.id == "range"
                and len(node.args) == 1
                and isinstance(node.args[0], ast.Call)
                and isinstance(node.args[0].func, ast.Name)
                and node.args[0].func.id == "len"
            ):
                suggestions.append(
                    {
                        "rule": "R2",
                        "line": node.lineno,
                        "message": "range(len(x)) 可以改成 enumerate(x)，同时拿到下标和元素",
                        "example": "for i, item in enumerate(x):",
                    }
                )
            # R4: open() -- remember the line, decide after the walk.
            if isinstance(node.func, ast.Name) and node.func.id == "open":
                self.open_lines.append(node.lineno)
            self.generic_visit(node)

        def visit_For(self, node):
            # R1: loop whose only job is appending -> list comprehension.
            if (
                len(node.body) == 1
                and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Call)
                and isinstance(node.body[0].value.func, ast.Attribute)
                and node.body[0].value.func.attr == "append"
                and isinstance(node.body[0].value.func.value, ast.Name)
            ):
                call = node.body[0].value
                list_name = call.func.value.id
                if list_name in empty_list_vars:
                    loop_var = ast.unparse(node.target)
                    iter_text = ast.unparse(node.iter)
                    appended = ast.unparse(call.args[0]) if call.args else loop_var
                    suggestions.append(
                        {
                            "rule": "R1",
                            "line": node.lineno,
                            "message": f"这个 for 循环只做了一件事（往 {list_name} 里 append），可以改成列表推导式",
                            "example": f"{list_name} = [{appended} for {loop_var} in {iter_text}]",
                        }
                    )
            # R3: string += inside a loop -> join (only for real strings).
            for stmt in node.body:
                if (
                    isinstance(stmt, ast.AugAssign)
                    and isinstance(stmt.op, ast.Add)
                    and isinstance(stmt.target, ast.Name)
                    and stmt.target.id in string_vars
                ):
                    suggestions.append(
                        {
                            "rule": "R3",
                            "line": stmt.lineno,
                            "message": "循环里用 += 拼字符串会越拼越慢，先收集到列表里再 join",
                            "example": "result = ''.join(parts)",
                        }
                    )
                    break
            self.generic_visit(node)

    visitor = Visitor()
    visitor.visit(tree)
    if visitor.open_lines and not visitor.has_with:
        suggestions.append(
            {
                "rule": "R4",
                "line": visitor.open_lines[0],
                "message": "open() 打开的文件记得关闭，用 with 会自动关，不会忘",
                "example": "with open('file.txt') as f:",
            }
        )
    suggestions.sort(key=lambda s: s["line"])
    return suggestions


def suggest_cpp(code: str) -> list:
    code_bytes = code.encode()
    parser = Parser(_CPP)
    tree = parser.parse(code_bytes)
    suggestions = []
    endl_reported = False

    def walk(node):
        nonlocal endl_reported
        t = node.type
        if t == "for_statement":
            cond = node.child_by_field_name("condition")
            cond_text = _text(code_bytes, cond) if cond is not None else ""
            if ".size()" in cond_text:
                container = cond_text.split(".size()")[0].strip().split()[-1]
                suggestions.append(
                    {
                        "rule": "C1",
                        "line": node.start_point[0] + 1,
                        "message": f"用下标遍历 {container} 可以改成范围 for，更简短也不容易越界",
                        "example": f"for (auto &item : {container}) {{ ... }}",
                    }
                )
        elif t == "declaration":
            decl = node.child_by_field_name("declarator")
            if decl is not None and decl.type == "array_declarator":
                suggestions.append(
                    {
                        "rule": "C3",
                        "line": node.start_point[0] + 1,
                        "message": "原生数组长度固定，优先用 std::vector 或 std::array",
                        "example": "std::vector<int> arr = {1, 2, 3};",
                    }
                )
        elif t == "identifier" and _text(code_bytes, node) == "endl" and not endl_reported:
            endl_reported = True
            suggestions.append(
                {
                    "rule": "C2",
                    "line": node.start_point[0] + 1,
                    "message": "只是想换行就用 '\\n'，std::endl 每次都会强制刷新输出，很慢",
                    "example": "std::cout << s << '\\n';",
                }
            )
        for child in node.children:
            walk(child)

    walk(tree.root_node)
    suggestions.sort(key=lambda s: s["line"])
    return suggestions
