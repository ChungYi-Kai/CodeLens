"""M0 acceptance test: run both samples and print the unified report.

Run from the project root:  python check_m0.py

M0 is done when this runs without errors and both reports list the
right functions, calls, variables and imports (see plan-m0.md).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from code_explainer.analyze import analyze, print_report

ROOT = Path(__file__).parent

for sample, language in [("samples/sample.py", "python"), ("samples/sample.cpp", "cpp")]:
    code = (ROOT / sample).read_text()
    print(f"===== {sample} ({language}) =====")
    print_report(analyze(code, language))
    print()
