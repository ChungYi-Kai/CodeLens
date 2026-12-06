"""CodeLens web app (Streamlit). Run: streamlit run app.py

Deploy (M4): Hugging Face Spaces (free) — create a Space with the
Streamlit SDK and push this repo; the Space installs requirements.txt
and requirements-web.txt, then runs `streamlit run app.py`.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

import streamlit as st

from code_explainer.analyze import full_report

st.set_page_config(page_title="CodeLens · 代码透视镜", page_icon="🔍")
st.title("🔍 CodeLens · 代码透视镜")
st.write(
    "Paste Python or C++ code, and CodeLens explains which functions are used, "
    "in what order, and how to write it better. 纯代码实现，不花钱。"
)

SAMPLES = {
    "（自己粘贴）": None,
    "sample.py — Python 函数 + 循环": "samples/sample.py",
    "word_freq.py — 统计词频": "samples/word_freq.py",
    "string_clean.py — 清洗字符串": "samples/string_clean.py",
    "sample.cpp — C++ 排序 + 函数": "samples/sample.cpp",
    "grade.cpp — 分数分档": "samples/grade.cpp",
}

language = st.selectbox(
    "语言 / Language",
    ["python", "cpp"],
    format_func=lambda x: "Python" if x == "python" else "C++",
)
choice = st.selectbox("或选一段示例代码 / Try a sample", list(SAMPLES))

default_code = ""
if SAMPLES[choice]:
    default_code = (Path(__file__).parent / SAMPLES[choice]).read_text()

code = st.text_area("粘贴代码 / Paste code", value=default_code, height=300)

if st.button("讲解这段代码 ✨"):
    if not code.strip():
        st.warning("先粘贴一段代码吧。")
    else:
        st.markdown(full_report(code, language))
