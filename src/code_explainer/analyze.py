"""Unified entry point: one way in, same report shape for both languages."""

from .cpp_parser import parse_cpp
from .models import ParseResult
from .python_parser import parse_python


def analyze(code: str, language: str) -> ParseResult:
    """Parse pasted code. language is "python" or "cpp"."""
    if language == "python":
        return parse_python(code)
    if language == "cpp":
        return parse_cpp(code)
    raise ValueError(f"unsupported language: {language!r}")


def print_report(result: ParseResult) -> None:
    """Print the 'what does this code use' list as a Markdown report.

    Markdown so the same report can later be rendered on the web page.
    """
    data = result.to_dict()
    print(f"## {data['language']} 代码用了什么")
    print()
    print("### 定义的函数")
    for f in data["functions_defined"]:
        params = ", ".join(f["params"])
        print(f"- `{f['name']}({params})` — 第 {f['line']} 行")
    if not data["functions_defined"]:
        print("- （无）")
    print()
    print("### 调用的函数")
    for c in data["functions_called"]:
        print(f"- `{c['name']}` — 第 {c['line']} 行")
    if not data["functions_called"]:
        print("- （无）")
    print()
    print("### 用到的变量")
    print("- " + ("、".join(f"`{v}`" for v in data["variables"]) or "（无）"))
    print()
    print("### 引用")
    print("- " + ("、".join(f"`{i}`" for i in data["imports"]) or "（无）"))
