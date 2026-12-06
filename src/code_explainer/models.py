"""Shared data model.

Both parsers (Python `ast`, C++ tree-sitter) produce the same shape:
a ParseResult. Everything above the parsers (explanations, suggestions,
web UI) only ever sees this model, so adding a new language later means
writing one more parser, not changing the rest.
"""

from dataclasses import dataclass, field


@dataclass
class FunctionInfo:
    """A function defined in the pasted code."""

    name: str
    line: int
    params: list = field(default_factory=list)


@dataclass
class CallInfo:
    """A function/method called in the pasted code."""

    name: str
    line: int


@dataclass
class ParseResult:
    """Unified parse result, same for every language."""

    language: str  # "python" or "cpp"
    functions_defined: list = field(default_factory=list)  # list[FunctionInfo]
    functions_called: list = field(default_factory=list)  # list[CallInfo]
    variables: list = field(default_factory=list)  # list[str]
    imports: list = field(default_factory=list)  # list[str]: import / #include

    def to_dict(self) -> dict:
        return {
            "language": self.language,
            "functions_defined": [
                {"name": f.name, "line": f.line, "params": f.params}
                for f in self.functions_defined
            ],
            "functions_called": [
                {"name": c.name, "line": c.line} for c in self.functions_called
            ],
            "variables": sorted(set(self.variables)),
            "imports": sorted(set(self.imports)),
        }
