"""Unified entry point: one way in, same report shape for both languages."""

from .cpp_parser import parse_cpp
from .flow import trace_cpp, trace_python
from .knowledge import lookup
from .models import ParseResult
from .python_parser import parse_python
from .suggest import suggest_cpp, suggest_python


def analyze(code: str, language: str) -> ParseResult:
    """Parse pasted code. language is "python" or "cpp"."""
    if language == "python":
        return parse_python(code)
    if language == "cpp":
        return parse_cpp(code)
    raise ValueError(f"unsupported language: {language!r}")


def build_report(result: ParseResult) -> str:
    """M0: the 'what does this code use' list as Markdown."""
    data = result.to_dict()
    lines = [f"## {data['language']} 代码用了什么", ""]
    lines.append("### 定义的函数")
    for f in data["functions_defined"]:
        params = ", ".join(f["params"])
        lines.append(f"- `{f['name']}({params})` — 第 {f['line']} 行")
    if not data["functions_defined"]:
        lines.append("- （无）")
    lines.append("")
    lines.append("### 调用的函数")
    for c in data["functions_called"]:
        lines.append(f"- `{c['name']}` — 第 {c['line']} 行")
    if not data["functions_called"]:
        lines.append("- （无）")
    lines.append("")
    lines.append("### 用到的变量")
    lines.append("- " + ("、".join(f"`{v}`" for v in data["variables"]) or "（无）"))
    lines.append("")
    lines.append("### 引用")
    lines.append("- " + ("、".join(f"`{i}`" for i in data["imports"]) or "（无）"))
    return "\n".join(lines)


def print_report(result: ParseResult) -> None:
    """Print the M0 report."""
    print(build_report(result))


def _flow_section(code: str, language: str) -> str:
    steps = trace_python(code) if language == "python" else trace_cpp(code)
    lines = ["### 执行流程", "", "按顺序走一遍：函数体在被调用时才执行。", ""]
    for step in steps:
        indent = "  " * step["depth"]
        lines.append(f"{indent}- {step['text']}")
    return "\n".join(lines)


def _explain_section(result: ParseResult) -> str:
    lines = ["### 函数讲解", ""]
    seen = []
    for call in result.functions_called:
        if call.name not in seen:
            seen.append(call.name)
    defined = {f.name for f in result.functions_defined}
    shown = False
    for name in seen:
        entry = lookup(result.language, name)
        if entry is None:
            continue
        shown = True
        lines.append(f"- `{name}` — {entry['summary']}")
        lines.append(f"  - 官方文档：{entry['doc_url']}")
        lines.append(f"  - 小提示：{entry['tip']}")
    own = [n for n in seen if n in defined]
    if own:
        lines.append(
            "- 你自己定义的函数（"
            + "、".join(f"`{n}`" for n in own)
            + "）：做法见上面的执行流程。"
        )
        shown = True
    if not shown:
        lines.append("- 这段代码调用的函数知识库暂未收录。")
    return "\n".join(lines)


def _suggest_section(code: str, language: str) -> str:
    suggestions = suggest_python(code) if language == "python" else suggest_cpp(code)
    lines = ["### 改进建议", ""]
    if not suggestions:
        lines.append("- 这段代码没有发现常见的可改进写法。🎉")
        return "\n".join(lines)
    for s in suggestions:
        lines.append(f"- 第 {s['line']} 行 [{s['rule']}]：{s['message']}")
        lines.append(f"  - 可以改成：`{s['example']}`")
    return "\n".join(lines)


def full_report(code: str, language: str) -> str:
    """Full M1+M2 report: parse + flow + explanations + suggestions."""
    result = analyze(code, language)
    parts = [
        build_report(result),
        "",
        _flow_section(code, language),
        "",
        _explain_section(result),
        "",
        _suggest_section(code, language),
    ]
    return "\n".join(parts)


def print_full_report(code: str, language: str) -> None:
    """Print the full report."""
    print(full_report(code, language))
