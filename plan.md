# CodeLens — Plan

Notes on how this project works, what each part does, and what's left to do. Written while building it, so it matches the code as it is now.

> 给自己留的项目笔记：这个东西是怎么做的，每部分干什么，还剩什么没做。边做边写，和现在的代码对得上。

## What it is

Paste in a bit of Python or C++ code, and CodeLens tells you three things: what functions and methods the code uses, the order things run in, and how the code could be written better. No model, no tokens, no cost — it's all plain code reading code.

> 粘贴一段 Python 或 C++ 代码，CodeLens 讲三件事：用了哪些函数和方法、按什么次序执行、怎么写更地道。不用大模型，不花钱，就是用代码读代码。

Right now it only knows Python and C++ — the two languages I'm mainly learning. More languages later, maybe.

> 目前只支持 Python 和 C++，也就是我主要学的两门语言，以后可能再加。

## How it's put together

Three layers, and the middle one is the whole trick:

```
pasted code ──► pick a parser ──► one shared result ──► print the report
                  ├─ Python: ast (stdlib, nothing to install)
                  └─ C++: tree-sitter
```

No matter which language goes in, what comes out is the same shape (`ParseResult` in `models.py`): which functions are defined, which are called, which variables are used, what got imported. That way the explaining, the suggestions and the web page never have to care which language it was.

> 不管 Python 还是 C++，解析完都变成同一个格式（`models.py` 里的 `ParseResult`）。这样讲解、建议、网页这些上层都不用管代码是什么语言写的。

`ParseResult` holds:

- `language` — `"python"` or `"cpp"`
- `functions_defined` — name, line, params
- `functions_called` — name, line
- `variables` — variable names
- `imports` — Python `import`s / C++ `#include`s

## M0 — Parsing (done)

**Python** (`python_parser.py`) uses the stdlib `ast` module: parse the code into a tree, walk it with a `NodeVisitor`, and pick out `FunctionDef` (definitions), `Call` (calls — a plain `Name` like `print(...)`, or an `Attribute` like `nums.append(...)`, recorded as `append`), `Name` (variables), `Import` / `ImportFrom`.

One thing worth remembering: for a method call like `text.split()`, the object (`text`) counts as a variable, and for a chain like `name.strip().lower()`, both `strip` and `lower` get recorded. That wasn't true at first — fixed on 2026-12-06.

> Python 解析用标准库 `ast`：把代码变成树，走一遍，抓定义、调用、变量、引用。记得：`text.split()` 里的 `text` 算变量，`strip().lower()` 这种链式调用两个方法都记。一开始漏了，12 月 6 日修好了。

**C++** (`cpp_parser.py`) uses tree-sitter — checked on 2026-12-06, it works (`pip install tree-sitter tree-sitter-cpp`, parses without errors). Same idea: walk the tree, pick out `function_definition`, `call_expression`, `preproc_include`, `declaration`.

Calls with a prefix like `std::sort` or `nums.begin()` are recorded by their last bit (`sort`, `begin`). Good enough for now; the fancy version can wait.

> C++ 解析用 tree-sitter，2026 年 12 月 6 日验证过能用。带前缀的调用（`std::sort`、`nums.begin()`）先记最后一段名字，够用就行。

To check M0 still works: `python check_m0.py` — both sample files should list the right things.

## M1 — Explaining (done)

Two parts, in `flow.py` and `analyze.py`.

**Execution flow.** The code is laid out as an outline, in the order things actually run: definitions first (bodies indented underneath — they only run when called), then `if` branches and `for` / `while` loops with their bodies indented too. Python walks the `ast` tree; C++ walks the tree-sitter tree.

**Function explanations.** For every function the code calls, look it up in the knowledge base and show a short explanation, the official doc link, and a tip. Functions you wrote yourself get a note pointing back at the flow. If a function isn't in the base, say so — never make up a link.

> 执行流程是照代码执行的次序列成的大纲，函数体缩进在定义下面（调用时才执行），分支和循环体也缩进显示。函数讲解是去知识库查表：有就给简短的解释、官方文档链接和小提示；自己写的函数指回流程；查不到就直说，不编链接。

## M2 — Suggestions (done)

Seven rules in `suggest.py`, all pattern matching, no model. Each one gives a rule number, the line, an explanation, and the rewritten code.

| Rule | Spots | Suggests |
|---|---|---|
| R1 | a `for` loop that only does `xxx.append(...)`, where `xxx` started as `[]` | a list comprehension, generated from the actual code |
| R2 | `range(len(x))` | `enumerate(x)` |
| R3 | `string += ...` inside a loop (only when the variable really is a string — `total += n` doesn't count) | collect into a list, then `''.join(...)` |
| R4 | `open()` used but no `with` anywhere | `with open(...) as f:` |
| C1 | an index loop like `i < xxx.size()` | a range-based `for` |
| C2 | `std::endl` | `'\n'` (reported once) |
| C3 | a plain fixed-size array | `std::vector` / `std::array` |

> 七条规则，全是模式匹配，不用大模型。每条都给规则号、行号、说明和改好的写法。

## M3 — Knowledge base (done)

`knowledge/` holds JSON, one file per language. Each entry is `{id, lang, symbol, summary, doc_url, tip}`. 26 entries so far: 15 Python (len, range, enumerate, print, str, list, dict, sorted, sum, open, split, strip, lower, append, get) and 11 C++ (vector, string, sort, cout, cin, endl, push_back, string_view, begin, end, map).

Sources: Python's official docs (docs.python.org) and cppreference.com. On C++: there's no single official free docs site the way Python has one — cppreference is the community reference that isocpp.org links to, CC-BY-SA, and it's what everyone actually uses.

The standard library barely changes, so this doesn't need frequent updates — top it up when a new Python or C++ release lands, or whenever a new entry is worth adding.

> 知识库在 `knowledge/` 里，JSON 格式，一个语言一个文件，现在 26 条。Python 看官方文档，C++ 看 cppreference。标准库一年才变一次，不用定时刷，新版本发布或想到要加的时候再补。

## M4 — Web app (app ready, deploy pending)

`app.py` is a Streamlit app: pick a language, paste code (or pick a sample), hit the button, and the full report shows up. Runs locally with `streamlit run app.py` — and note `requirements.txt` also lists streamlit now, because Hugging Face Spaces installs from that file.

Deploying is the one step left: create a free Space on Hugging Face (Streamlit SDK), push this repo to it, and the Space builds and serves it. That needs a Hugging Face account and a new Space — a person has to do that part.

> 网页版是 Streamlit 应用，本地 `streamlit run app.py` 就能跑。部署还差一步：在 Hugging Face 上建一个免费 Space，把仓库推上去。这一步要账号，得人来动手。

## Things that don't work yet

- `std::cout << ...` is an operator expression, not a function call, so `cout` doesn't show up under "functions called". It does show up in the flow (as output) and in the suggestions (C2).
- Using a type like `std::vector<int>` isn't tracked as a call either. The knowledge base has entries for those anyway, for later.
- The suggestion rules are heuristics: they miss some cases, and once in a while they might flag something that doesn't need changing. They only fire on patterns I'm fairly sure about.
- The flow is a static outline, not a real run — you can't see what the variables actually hold.

> 还有些小毛病：`cout` 不是函数调用，所以不会出现在“调用的函数”里（流程和建议里有它）；类型使用暂不追踪；建议规则是启发式的，会漏，也可能偶尔多报；流程是静态大纲，不是真跑一遍，看不到变量的实际值。

## How to check it still works

- `python check_m0.py` — the parsing checklist, both languages.
- `python check_all.py` — the full pipeline on all five samples.
- `python -m py_compile app.py` — the web app file parses.

## Environment

- Python 3.10+ (checked on 3.12 here).
- Only `requirements.txt` to install. No cost, no tokens.
