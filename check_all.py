"""M1-M4 acceptance: run the full pipeline on every sample.

Run from the project root:  python check_all.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from code_explainer.analyze import full_report

ROOT = Path(__file__).parent
SAMPLES = [
    ("samples/sample.py", "python"),
    ("samples/word_freq.py", "python"),
    ("samples/string_clean.py", "python"),
    ("samples/sample.cpp", "cpp"),
    ("samples/grade.cpp", "cpp"),
]

for sample, language in SAMPLES:
    code = (ROOT / sample).read_text()
    print(f"===== {sample} ({language}) =====")
    print(full_report(code, language))
    print()

print("OK — full pipeline ran on all samples")
