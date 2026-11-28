"""Download the official Latin Catechism pages from vatican.va into cache/."""
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

BASE = "https://www.vatican.va/archive/catechism_lt/"
CACHE = Path(__file__).parent / "cache"
SKIP = {"index_lt.htm", "lettera-apost_lt.htm", "aposcons_lt.htm", "abbrev_lt.htm"}


def get(path: str) -> str:
    r = requests.get(BASE + path, timeout=30)
    r.raise_for_status()
    r.encoding = "cp1252"  # site declares iso-8859-1 but uses cp1252 quotes
    return r.text


def main() -> None:
    CACHE.mkdir(exist_ok=True)
    index = get("index_lt.htm")
    soup = BeautifulSoup(index, "html.parser")
    pages = []
    for a in soup.find_all("a", href=True):
        name = a["href"].split("#")[0].split("/")[-1]
        if name.endswith("_lt.htm") and name not in SKIP and name not in pages:
            pages.append(name)
    if "prologue_lt.htm" in pages:
        pages.remove("prologue_lt.htm")
    pages.insert(0, "prologue_lt.htm")  # paragraphs 1-25 live here

    for i, name in enumerate(pages, 1):
        target = CACHE / name
        if not target.exists():
            target.write_text(get(name), encoding="utf-8")
            time.sleep(0.4)
        print(f"{i}/{len(pages)} {name}")
    print(f"done: {len(pages)} pages in {CACHE}")


if __name__ == "__main__":
    main()
