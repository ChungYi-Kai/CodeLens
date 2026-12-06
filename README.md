# CodeLens · 代码透视镜

<p align="center">
  <a href="https://github.com/ChungYi-Kai/CodeLens"><b>▶ View on GitHub</b></a> &nbsp;·&nbsp;
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue" alt="Python 3.10+" /> &nbsp;
  <img src="https://img.shields.io/badge/C%2B%2B-tree--sitter-00599C" alt="C++ tree-sitter" /> &nbsp;
  <img src="https://img.shields.io/badge/Cost-%240-brightgreen" alt="Zero cost" />
</p>

A beginner-friendly code explainer: paste Python or C++ code, and it explains which functions and methods are used, in what execution order, and how to write it more idiomatically. Pure static analysis — no API keys, no LLM tokens, zero cost. Currently Python and C++ only — the two languages I'm mainly learning. More languages may be added later.

> 给初学者用的代码讲解小工具：粘贴一段 Python 或 C++ 代码，它讲清楚用了哪些函数和方法、按什么顺序执行，并给出更地道的写法。纯代码实现，不用大模型，不花钱。目前只支持 Python 和 C++（我主要学的两门语言），以后可能加入更多语言。

**Web app:** the Streamlit app is ready (`app.py`) — deploy it free on Hugging Face Spaces, open the link and use it in the browser, no install needed.

> 网页版：Streamlit 应用已就绪（`app.py`），免费部署在 Hugging Face Spaces，到时打开链接就能直接用，不用安装。

## Features

- **Dual-language parsing** — Python (stdlib `ast`) and C++ (tree-sitter), one unified output format
- **What the code uses** — functions defined and called, variables, imports / `#include`s, with line numbers
- **Markdown report** — the analysis is a Markdown report, ready to render on the web page
- **Execution flow** — step-by-step flow, including how `if` / `for` branches and loops run
- **Function explanations** — a one-line Chinese explanation per function, with an official doc link and a tip
- **Better-code suggestions** — rule-based rewrites (list comprehensions, `with`, `enumerate`; `std::vector`, `string_view`, range-for)
- **Knowledge base** — 26 curated entries from official docs (JSON), each with an official doc link
- **Web app** — Streamlit app included (`app.py`); deploy free on Hugging Face Spaces

## How it works

1. **Parse.** Python code is parsed with the standard library `ast` module; C++ code with tree-sitter. Both produce a syntax tree.
2. **Walk.** A visitor walks the tree and picks out what matters: function definitions, calls, variables, imports / includes.
3. **Unify.** Both parsers fill in the same `ParseResult` model, so everything above them — explanations, suggestions, the web UI — never cares which language the code was written in.
4. **Flow.** A tracer outlines the execution order: definitions, branches, loops, calls, in order.
5. **Explain.** Each called function is looked up in the knowledge base: a one-line explanation, an official doc link, and a tip. Unknown functions are left blank — no invented links.
6. **Suggest.** Rule-based checks point out more idiomatic rewrites, with the rewritten code shown.
7. **Report.** Everything is printed as a Markdown report, ready to render on the web page.

No LLM is involved: the analysis is deterministic, fast, and free. A model API is an optional plugin for later — the core never depends on paid tokens.

## Tech stack

| Layer | Choice |
|---|---|
| Language | Python 3.10+ |
| Python parsing | stdlib `ast` (no extra dependency) |
| C++ parsing | tree-sitter + tree-sitter-cpp |
| Knowledge base | JSON, 26 entries, official docs (docs.python.org, cppreference.com) |
| Web UI | Streamlit (`app.py`); deploy on Hugging Face Spaces (free) |

## Quick start

```bash
git clone https://github.com/ChungYi-Kai/CodeLens.git
cd CodeLens
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python check_m0.py
python check_all.py
```

## Usage

```python
from code_explainer.analyze import analyze, print_report, print_full_report

code = open("samples/sample.py").read()
print_report(analyze(code, "python"))   # or "cpp" for C++ code
print_full_report(code, "python")       # parse + flow + explanations + suggestions
```

Try it with your own code: replace the sample file, or pass any string to `analyze()`.

Or run the web app:

```bash
pip install -r requirements-web.txt
streamlit run app.py
```

## Project structure

```
CodeLens/
├── plan-m0.md                  # M0 spec: what the first milestone covers
├── plan-m1-m4.md               # M1–M4 design: flow, suggestions, knowledge base, web app
├── README.md                   # this file
├── requirements.txt            # tree-sitter, tree-sitter-cpp
├── requirements-web.txt        # streamlit (web UI only)
├── app.py                      # Streamlit web app (M4)
├── check_m0.py                 # M0 acceptance test: run both samples
├── check_all.py                # Full pipeline test: all 5 samples
├── samples/                    # beginner test code (regression samples)
│   ├── sample.py / sample.cpp  # parser test code
│   ├── word_freq.py            # word frequency with dict
│   ├── string_clean.py         # clean strings with strip/lower
│   └── grade.cpp               # score bands with range-for + if/else
├── knowledge/                  # knowledge base (M3): 26 entries
│   ├── python.json             # 15 Python entries
│   └── cpp.json                # 11 C++ entries
└── src/
    └── code_explainer/
        ├── models.py           # shared ParseResult model
        ├── python_parser.py    # Python parser (ast)
        ├── cpp_parser.py       # C++ parser (tree-sitter)
        ├── flow.py             # execution flow tracer (M1)
        ├── knowledge.py        # knowledge base loader (M3)
        ├── suggest.py          # better-code suggestions (M2)
        └── analyze.py          # unified entry point + Markdown report
```

## Roadmap

- [x] **M0 — Parse**: paste code, list what it uses (functions, calls, variables, imports)
- [x] **M1 — Explain**: Chinese explanation per function (with official doc link) + step-by-step execution flow
- [x] **M2 — Suggest**: rule-based better-code rewrites
- [x] **M3 — Knowledge base**: official docs + curated entries (`id`, `lang`, `symbol`, `summary`, `doc_url`, `tip`), 26 entries (Python 15 + C++ 11)
- [ ] **M4 — Web app**: Streamlit app ready (`app.py`); deploy free on Hugging Face Spaces (needs a Space)
- [ ] **M5 — Polish**: README, examples, tests
