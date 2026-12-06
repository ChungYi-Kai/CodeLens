# M1–M4 设计说明

## M1 — 讲解：执行流程 + 函数讲解

**执行流程（`flow.py`）**：把代码按执行顺序列成大纲，函数体缩进在定义下面（函数体在被调用时才执行），`if`/`for`/`while` 的分支和循环体也缩进显示。

- Python：走 `ast` 树。`FunctionDef` → 定义函数；`If`/`For`/`While` → 分支/循环；`Assign`/`AugAssign` → 赋值；`Expr(Call)` → 调用；`Return` → 返回；`Import` → 引用。表达式文字用 `ast.unparse` 还原。
- C++：走 tree-sitter 树。`function_definition`、`if_statement`、`for_statement`/`for_range_loop`、`while_statement`、`declaration`、`expression_statement`（调用/赋值/`cout` 输出）、`preproc_include`，其余节点按原样往下走。

**函数讲解（`analyze.py` 的 `_explain_section` + `knowledge.py`）**：对代码里调用过的每个函数，按出现顺序去知识库查表；查到的显示一句话解释 + 官方文档链接 + 小提示；自己定义的函数注明“做法见执行流程”；查不到的不编链接、不编解释。

## M2 — 改进建议：规则库（`suggest.py`）

纯规则匹配，不用大模型。每条建议含规则号、行号、中文说明和改写示例。

| 规则 | 检测 | 改写方向 |
|---|---|---|
| R1 | for 循环里只有一句 `xxx.append(...)`，且 xxx 事先是 `[]` | 列表推导式（按实际代码生成） |
| R2 | `range(len(x))` | `enumerate(x)` |
| R3 | 循环里 `字符串变量 += ...`（先确认变量真是字符串，避免 `total += n` 这种整数误报） | 先收集再 `''.join(...)` |
| R4 | 用了 `open()` 但全篇没有 `with` | `with open(...) as f:` |
| C1 | 下标循环 `i < xxx.size()` | 范围 for |
| C2 | `std::endl` | `'\n'`（只报一次） |
| C3 | 原生定长数组声明 | `std::vector` / `std::array` |

## M3 — 知识库数据包（`knowledge/`）

- 格式：JSON，每条 `{id, lang, symbol, summary, doc_url, tip}`，一个语言一个文件。
- 数量：26 条（Python 15 条：len、range、enumerate、print、str、list、dict、sorted、sum、open、split、strip、lower、append、get；C++ 11 条：vector、string、sort、cout、cin、endl、push_back、string_view、begin、end、map）。
- 来源：Python 官方文档 docs.python.org；C++ cppreference.com（isocpp.org 链接的权威社区参考，CC-BY-SA）。
- 更新：标准库一年才变一次，不用定时刷；新 Python/C++ 版本发布或手动加条目时再补。
- 原则：只查表，不编造链接；知识库没有的函数就直说暂未收录。

## M4 — 网页版（`app.py`）

- Streamlit 应用：选语言 → 粘贴代码（或选示例）→ 点按钮 → 直接显示完整 Markdown 报告。
- 本地运行：`pip install -r requirements-web.txt && streamlit run app.py`。
- 部署：Hugging Face Spaces（免费）。建一个 Streamlit 类型的 Space，把仓库推上去，Space 会装 `requirements.txt` + `requirements-web.txt` 并运行 `streamlit run app.py`。部署需要一个 Hugging Face 账号和新建 Space 的操作，这一步要 Celine 自己动手或授权。

## 已知局限（诚实记录）

- `std::cout << ...` 是运算符表达式，不是函数调用，所以 `cout` 不会出现在“调用的函数”里；它会出现在执行流程（输出）和改进建议（C2）里。
- 类型使用（如 `std::vector<int>`）暂不追踪为“调用”，知识库里有这些条目是备用的。
- 改进建议是启发式规则，会漏掉一些情况，也可能在极少数写法上报多；规则只报有把握的模式。
- 执行流程是静态大纲，不是真的跑一遍代码，所以看不到变量的实际值。

## 验收

- `python check_m0.py`：M0 回归（解析清单不变）。
- `python check_all.py`：全部 5 段示例跑通完整流程（解析 + 流程 + 讲解 + 建议）。
- `python -m py_compile app.py`：网页应用文件语法通过。
