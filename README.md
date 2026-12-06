# CodeLens · 代码透视镜

<p align="center">
  <a href="https://github.com/ChungYi-Kai/CodeLens"><b>▶ View on GitHub</b></a> &nbsp;·&nbsp;
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue" alt="Python 3.10+" /> &nbsp;
  <img src="https://img.shields.io/badge/C%2B%2B-tree--sitter-00599C" alt="C++ tree-sitter" /> &nbsp;
  <img src="https://img.shields.io/badge/Cost-%240-brightgreen" alt="Zero cost" />
</p>

A beginner-friendly code explainer: paste Python or C++ code, and it explains which functions and methods are used, in what execution order, and how to write it more idiomatically. Pure static analysis — no API keys, no LLM tokens, zero cost.

> 给初学者用的代码讲解小工具：粘贴一段 Python 或 C++ 代码，它讲清楚用了哪些函数和方法、按什么顺序执行，并给出更地道的写法。纯代码实现，不用大模型，不花钱。

**Web app:** coming in M4 — free deployment on Hugging Face Spaces. Open the link and use it in the browser, no install needed.

> 网页版在 M4 上线，免费部署在 Hugging Face Spaces，到时打开链接就能直接用，不用安装。

## Features

- **Dual-language parsing** — Python (stdlib `ast`) and C++ (tree-sitter), one unified output format
- **What the code uses** — functions defined and called, variables, imports / `#include`s, with line numbers
- **Markdown report** — the analysis is a Markdown report, ready to render on the web page
- **Execution flow** — coming in M1: step-by-step flow, including how `if` / `for` branches and loops run
- **Better-code suggestions** — coming in M2: rule-based rewrites (list comprehensions, `with`, `enumerate`; `std::vector`, `string_view`, range-for)
- **Knowledge base** — coming in M3: official docs + curated Chinese entries (SQLite / JSON), each with an official doc link

## How it works

1. **Parse.** Python code is parsed with the standard library `ast` module; C++ code with tree-sitter. Both produce a syntax tree.
2. **Walk.** A visitor walks the tree and picks out what matters: function definitions, calls, variables, imports / includes.
3. **Unify.** Both parsers fill in the same `ParseResult` model, so everything above them — explanations, suggestions, the web UI — never cares which language the code was written in.
4. **Report.** The result is printed as a Markdown report (defined functions, called functions, variables, imports), with line numbers.

No LLM is involved: the analysis is deterministic, fast, and free. A model API is an optional plugin for later — the core never depends on paid tokens.

## Tech stack

| Layer | Choice |
|---|---|
| Language | Python 3.10+ |
| Python parsing | stdlib `ast` (no extra dependency) |
| C++ parsing | tree-sitter + tree-sitter-cpp |
| Knowledge base (M3) | SQLite / JSON, official docs (docs.python.org, cppreference.com) |
| Web UI (M4) | Hugging Face Spaces (free) |

## Quick start

```bash
git clone https://github.com/ChungYi-Kai/CodeLens.git
cd CodeLens
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python check_m0.py
```

## Usage

```python
from code_explainer.analyze import analyze, print_report

code = open("samples/sample.py").read()
print_report(analyze(code, "python"))   # or "cpp" for C++ code
```

Try it with your own code: replace the sample file, or pass any string to `analyze()`.

## Project structure

```
CodeLens/
├── plan-m0.md                  # M0 spec: what the first milestone covers
├── README.md                   # this file
├── requirements.txt            # tree-sitter, tree-sitter-cpp
├── check_m0.py                 # M0 acceptance test: run both samples
├── samples/                    # beginner test code (regression samples)
│   ├── sample.py / sample.cpp  # parser test code
│   ├── word_freq.py            # word frequency with dict
│   ├── string_clean.py         # clean strings with strip/lower
│   └── grade.cpp               # score bands with range-for + if/else
└── src/
    └── code_explainer/
        ├── models.py           # shared ParseResult model
        ├── python_parser.py    # Python parser (ast)
        ├── cpp_parser.py       # C++ parser (tree-sitter)
        └── analyze.py          # unified entry point + Markdown report
```

## Roadmap

- [x] **M0 — Parse**: paste code, list what it uses (functions, calls, variables, imports)
- [ ] **M1 — Explain**: Chinese explanation per function (with official doc link) + step-by-step execution flow
- [ ] **M2 — Suggest**: rule-based better-code rewrites
- [ ] **M3 — Knowledge base**: official docs + curated entries (`id`, `lang`, `symbol`, `summary`, `doc_url`, `tip`), 20–30 high-frequency entries first
- [ ] **M4 — Web app**: deploy free on Hugging Face Spaces, open the link and use it
- [ ] **M5 — Polish**: README, examples, tests
