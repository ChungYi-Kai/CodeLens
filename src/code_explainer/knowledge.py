"""Knowledge base loader (M3): official docs + curated entries.

Data lives in knowledge/*.json (one file per language). Each entry:
  {id, lang, symbol, summary, doc_url, tip}
Lookup is exact-match on (lang, symbol). Unknown symbols return None --
we never invent a doc URL.
"""

import json
from pathlib import Path

_DIR = Path(__file__).resolve().parents[2] / "knowledge"
_CACHE = None


def load_knowledge() -> dict:
    """Load all entries once, keyed by (lang, symbol)."""
    global _CACHE
    if _CACHE is None:
        entries = {}
        for path in sorted(_DIR.glob("*.json")):
            for entry in json.loads(path.read_text(encoding="utf-8")):
                entries[(entry["lang"], entry["symbol"])] = entry
        _CACHE = entries
    return _CACHE


def lookup(lang: str, symbol: str):
    """Return the entry for (lang, symbol), or None if not in the base."""
    return load_knowledge().get((lang, symbol))
