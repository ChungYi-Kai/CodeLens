# M0 准备：第一步做什么

## M0 目标（一句话）

工具先长出「眼睛」：粘贴一段 Python 或 C++ 代码，它能列出这段代码**用了什么**——定义了哪些函数、调用了哪些函数、用到了哪些变量、引用了哪些库。还不做讲解、不做建议、不碰知识库和网页。

## 架构（M0 只有三层）

```
粘贴的代码 ──► 选解析器 ──► 统一结果 ──► 打印清单
                ├─ Python：ast（标准库，不用装）
                └─ C++：tree-sitter（已验证可用，见下方）
```

关键设计：**不管 Python 还是 C++，解析完都变成同一个格式**（`models.py` 里的 `ParseResult`）。这样以后加讲解、加建议、加新语言，都不用改上层。

## 数据模型（已写好，见 src/code_explainer/models.py）

`ParseResult` 包含：

- `language`：`"python"` 或 `"cpp"`
- `functions_defined`：定义了哪些函数（名字、在第几行、参数）
- `functions_called`：调用了哪些函数（名字、在第几行）
- `variables`：用到的变量名
- `imports`：引用了什么（Python 的 `import` / C++ 的 `#include`）

## Python 解析器怎么设计（src/code_explainer/python_parser.py）

工具：标准库 `ast`，不用装任何东西。

- `ast.parse(code)` 把代码变成一棵语法树
- 写一个 `ast.NodeVisitor` 的子类，走一遍这棵树，抓这些节点：
  - `FunctionDef`：函数定义，取名字、行号、参数名
  - `Call`：函数调用，`func` 是 `Name` 就是普通调用（如 `print(...)`），是 `Attribute` 就是方法调用（如 `nums.append(...)`，名字记成 `append`）
  - `Name`：变量名（出现在读/写位置的都算）
  - `Import` / `ImportFrom`：引用了哪些模块
- 填进 `ParseResult` 返回

## C++ 解析器怎么设计（src/code_explainer/cpp_parser.py）

工具：tree-sitter，**已在 2026-12-06 验证可用**（`pip install tree-sitter tree-sitter-cpp`，解析无报错）。

- `Language(tscpp.language())` + `Parser`，`parser.parse(code.encode())` 得到语法树
- 走一遍树，抓这些节点类型：
  - `function_definition`：函数定义，名字在 `declarator` 字段下的 `identifier`
  - `call_expression`：函数调用，`function` 字段是 `identifier`（如 `add(...)`）或 `field_identifier`（如 `v.push_back(...)`、`std::cout` 这类带 `::` / `.` 的，记最后一段名字）
  - `preproc_include`：`#include`，取 `<...>` 或 `"..."` 里的内容
  - `declaration`：变量声明，取声明的变量名
- 填进同一个 `ParseResult` 返回

注意：C++ 的调用名字有 `std::sort`、`nums.begin()` 这种带前缀的，M0 先记最后一段（如 `sort`、`begin`），够用就行，精细处理以后再说。

## 任务清单（按顺序做）

- [ ] 1. 建环境：在项目文件夹里建虚拟环境，`pip install -r requirements.txt`，确认能 `import tree_sitter_cpp`
- [ ] 2. 看懂数据模型：读 `src/code_explainer/models.py`，知道解析结果长什么样
- [ ] 3. 写 Python 解析器：实现 `parse_python()`，用 `samples/sample.py` 测
- [ ] 4. 写 C++ 解析器：实现 `parse_cpp()`，用 `samples/sample.cpp` 测
- [ ] 5. 写统一入口：实现 `analyze(code, language)` 和 `print_report()`，两种语言走同一条路
- [ ] 6. 跑验收：`python check_m0.py`，两段示例的清单都正确

## 验收标准（M0 做完的样子）

- `python check_m0.py` 能跑通，不报错
- Python 示例的清单里有：`circle_area`、`main` 两个定义；`print`、`circle_area` 等调用；`math` 这个 import
- C++ 示例的清单里有：`add`、`main` 两个定义；`sort`、`add` 等调用；`iostream`、`vector`、`algorithm` 三个 include
- 两种语言打印出来的清单格式一模一样

## 官方数据来源（M3 知识库用，先记下来）

- Python：官方文档 docs.python.org（Library Reference），最权威，免费
- C++：cppreference.com。实话说：C++ 没有像 Python 那样的单一「官方」免费文档站，cppreference 是 isocpp.org（C++ 官方组织网站）链接的权威社区参考，人人都在用，内容是 CC-BY-SA 协议，可以合理使用并注明来源。M3 做数据包时再细定怎么取（`inspect` 式 introspection 对 C++ 不适用，C++ 主要靠整理常用条目 + 引用 cppreference）

## 环境要求

- Python 3.10 以上（本地验证用的是 3.12）
- M0 只需要 `requirements.txt` 里的两个包，不花钱，不用 token
