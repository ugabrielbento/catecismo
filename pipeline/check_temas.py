"""Check that every theme in site/data/temas.json points to real paragraphs."""
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

BASE = Path(__file__).parent.parent / "site" / "data"
temas = json.loads((BASE / "temas.json").read_text(encoding="utf-8"))
nums = {p["n"] for p in json.loads((BASE / "ccc.json").read_text(encoding="utf-8"))}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


missing = [(t["tema"], n) for t in temas for n in t["paragrafos"] if n not in nums]
words = [norm(w) for t in temas for w in t["palavras"]]
dups = [w for w, c in Counter(words).items() if c > 1]
empty = [(t["tema"], w) for t in temas for w in t["palavras"] if not norm(w)]

for label, problems in (
    ("parágrafos inexistentes", missing),
    ("palavras duplicadas", dups),
    ("palavras vazias", empty),
):
    if problems:
        raise SystemExit(f"{label}: {problems[:10]}")

print(f"ok: {len(temas)} temas, {len(words)} palavras, todas as referências existem")
