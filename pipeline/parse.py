"""Parse cached pages into numbered Latin paragraphs and validate 1..2865."""
import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

CACHE = Path(__file__).parent / "cache"
OUT = Path(__file__).parent / "ccc_latin.json"
FOOTNOTE = re.compile(r"^\((\d+)\)\s*(.*)$", re.S)


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def parse_page(html: str, page: str) -> dict[int, dict]:
    soup = BeautifulSoup(html, "html.parser")
    body = soup.body or soup
    found: dict[int, dict] = {}
    notes: dict[int, str] = {}
    current: int | None = None

    for p in body.find_all("p"):
        # Footnote markers identify the notes that belong to this paragraph.
        marks = []
        for sup in p.find_all("sup"):
            marks += [int(x) for x in re.findall(r"\d+", sup.get_text())]
            sup.decompose()
        text = clean(p.get_text(" ", strip=True))
        if not text or text == "Compendium":
            continue
        if text.startswith("Copyright") or "Libreria Editrice Vaticana" in text:
            continue

        note = FOOTNOTE.match(text)
        if note:
            notes.setdefault(int(note.group(1)), note.group(2))
            continue

        # A few paragraphs (e.g. 1244) start with a bare number, no <b>.
        plain = re.match(r"^(\d{1,4})\s+(.+)$", text)
        if plain and current is not None and int(plain.group(1)) == current + 1:
            num = int(plain.group(1))
            found[num] = {"la": plain.group(2), "page": page, "notes": marks}
            current = num
            continue

        bold = p.find("b")
        if bold is not None:
            label = clean(bold.get_text(" ", strip=True))
            if re.fullmatch(r"\d{1,4}", label):
                num = int(label)
                if num in found:
                    # Page footers repeat superseded text (e.g. pre-2018 §2267).
                    continue
                found[num] = {
                    "la": re.sub(r"^\d{1,4}[\.\s]*", "", text), "page": page, "notes": marks
                }
                current = num
                continue
            # Any other bold paragraph is a heading, not body text.
            current = None
            continue

        if current is not None:
            found[current]["la"] += " " + text
            found[current]["notes"] += marks

    for para in found.values():
        para["notas"] = [notes[m] for m in para.pop("notes") if m in notes]

    return found


def main() -> None:
    paragraphs: dict[int, dict] = {}
    for page in sorted(CACHE.glob("*_lt.htm")):
        paragraphs.update(parse_page(page.read_text(encoding="utf-8"), page.name))

    nums = sorted(paragraphs)
    expected = list(range(1, 2866))
    missing = sorted(set(expected) - set(nums))
    extra = sorted(set(nums) - set(expected))
    if missing or extra:
        raise SystemExit(f"numbering broken: missing={missing[:20]} extra={extra[:20]}")
    if nums != expected:
        raise SystemExit("paragraphs out of order")

    OUT.write_text(
        json.dumps([{"n": n, **paragraphs[n]} for n in nums], ensure_ascii=False, indent=0),
        encoding="utf-8",
    )
    print(f"ok: {len(nums)} paragraphs -> {OUT}")


if __name__ == "__main__":
    main()
