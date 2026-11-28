"""Extract Bible references from the PT paragraphs into site/data/refs.json.

The Catechism writes them inconsistently ("Mt 28,19", "1 Cor 15, 28", "João 8:44"),
so we normalise book names, chapter and verse, and link to the Catholic (Ave Maria) Bible.
"""
import json
import re
import unicodedata
from pathlib import Path

BASE = Path(__file__).parent.parent / "site" / "data"
SRC = BASE / "ccc.json"
LATIN = Path(__file__).parent / "ccc_latin.json"
OUT = BASE / "refs.json"
SITE = "https://www.bibliacatolica.com.br/biblia-ave-maria/"

# Chapter counts, used to reject an impossible reading (e.g. "Jó 42" is not João).
CHAPTERS = {
    "genesis": 50, "exodo": 40, "levitico": 27, "numeros": 36, "deuteronomio": 34,
    "josue": 24, "juizes": 21, "rute": 4, "i-samuel": 31, "ii-samuel": 24,
    "i-reis": 22, "ii-reis": 25, "i-cronicas": 29, "ii-cronicas": 36, "esdras": 10,
    "neemias": 13, "tobias": 14, "judite": 16, "ester": 16, "jo": 42, "salmos": 150,
    "i-macabeus": 16, "ii-macabeus": 15, "proverbios": 31, "eclesiastes": 12,
    "cantico-dos-canticos": 8, "sabedoria": 19, "eclesiastico": 51, "isaias": 66,
    "jeremias": 52, "lamentacoes": 5, "baruc": 6, "ezequiel": 48, "daniel": 14,
    "oseias": 14, "joel": 4, "amos": 9, "abdias": 1, "jonas": 4, "miqueias": 7,
    "naum": 3, "habacuc": 3, "sofonias": 3, "ageu": 2, "zacarias": 14, "malaquias": 3,
    "sao-mateus": 28, "sao-marcos": 16, "sao-lucas": 24, "sao-joao": 21,
    "atos-dos-apostolos": 28, "romanos": 16, "i-corintios": 16, "ii-corintios": 13,
    "galatas": 6, "efesios": 6, "filipenses": 4, "colossenses": 4,
    "i-tessalonicenses": 5, "ii-tessalonicenses": 3, "i-timoteo": 6, "ii-timoteo": 4,
    "tito": 3, "filemon": 1, "hebreus": 13, "sao-tiago": 5, "i-sao-pedro": 5,
    "ii-sao-pedro": 3, "i-sao-joao": 5, "ii-sao-joao": 1, "iii-sao-joao": 1,
    "sao-judas": 1, "apocalipse": 22,
}

BOOKS = {
    "gn": "genesis", "gen": "genesis", "genesis": "genesis", "gênesis": "genesis",
    "ex": "exodo", "exodo": "exodo", "êxodo": "exodo",
    "lv": "levitico", "lev": "levitico", "levitico": "levitico", "le I": "levitico",
    "nm": "numeros", "num": "numeros", "numeros": "numeros", "números": "numeros",
    "dt": "deuteronomio", "deut": "deuteronomio", "deuteronomio": "deuteronomio", "deuteronômio": "deuteronomio",
    "js": "josue", "jos": "josue", "josue": "josue", "josué": "josue",
    "jz": "juizes", "juizes": "juizes", "juízes": "juizes",
    "rt": "rute", "rute": "rute",
    "1sm": "i-samuel", "1 sam": "i-samuel", "1 samuel": "i-samuel", "i samuel": "i-samuel",
    "2sm": "ii-samuel", "2 sam": "ii-samuel", "2 samuel": "ii-samuel", "ii samuel": "ii-samuel",
    "1rs": "i-reis", "1 reis": "i-reis", "i reis": "i-reis",
    "2rs": "ii-reis", "2 reis": "ii-reis", "ii reis": "ii-reis",
    "1cr": "i-cronicas", "1 cron": "i-cronicas", "1 cronicas": "i-cronicas", "i cronicas": "i-cronicas",
    "2cr": "ii-cronicas", "2 cron": "ii-cronicas", "2 cronicas": "ii-cronicas", "ii cronicas": "ii-cronicas",
    "esd": "esdras", "esdras": "esdras",
    "ne": "neemias", "nee": "neemias", "neemias": "neemias",
    "tb": "tobias", "tob": "tobias", "tobias": "tobias",
    "jt": "judite", "jdt": "judite", "judite": "judite",
    "est": "ester", "ester": "ester",
    "1mc": "i-macabeus", "1 mac": "i-macabeus", "1 macabeus": "i-macabeus", "i macabeus": "i-macabeus",
    "2mc": "ii-macabeus", "2 mac": "ii-macabeus", "2 macabeus": "ii-macabeus", "ii macabeus": "ii-macabeus",
    "jó": "jo", "job": "jo",
    "sl": "salmos", "sal": "salmos", "salmo": "salmos", "salmos": "salmos",
    "pv": "proverbios", "prov": "proverbios", "proverbios": "proverbios", "provérbios": "proverbios",
    "ecl": "eclesiastes", "eclesiastes": "eclesiastes", "coélet": "eclesiastes",
    "ct": "cantico-dos-canticos", "cant": "cantico-dos-canticos", "canticos": "cantico-dos-canticos",
    "sb": "sabedoria", "sab": "sabedoria", "sabedoria": "sabedoria",
    "eclo": "eclesiastico", "ecli": "eclesiastico", "eclesiástico": "eclesiastico", "eclesiastico": "eclesiastico", "sirac": "eclesiastico",
    "is": "isaias", "isa": "isaias", "isaias": "isaias", "isaías": "isaias",
    "jr": "jeremias", "jer": "jeremias", "jeremias": "jeremias",
    "lm": "lamentacoes", "lam": "lamentacoes", "lamentacoes": "lamentacoes", "lamentações": "lamentacoes",
    "br": "baruc", "bar": "baruc", "baruc": "baruc", "baruque": "baruc",
    "ez": "ezequiel", "eze": "ezequiel", "ezequiel": "ezequiel",
    "dn": "daniel", "dan": "daniel", "daniel": "daniel",
    "os": "oseias", "ose": "oseias", "oseias": "oseias", "oséias": "oseias",
    "jl": "joel", "joel": "joel",
    "am": "amos", "amos": "amos", "amós": "amos",
    "ab": "abdias", "abd": "abdias", "abdias": "abdias",
    "jn": "jonas", "jon": "jonas", "jonas": "jonas",
    "mq": "miqueias", "miq": "miqueias", "miqueias": "miqueias", "miquéias": "miqueias",
    "na": "naum", "naum": "naum",
    "hab": "habacuc", "habacuc": "habacuc",
    "sf": "sofonias", "sof": "sofonias", "sofonias": "sofonias",
    "ag": "ageu", "ageu": "ageu",
    "zc": "zacarias", "zac": "zacarias", "zacarias": "zacarias",
    "ml": "malaquias", "mal": "malaquias", "malaquias": "malaquias",
    "mt": "sao-mateus", "mateus": "sao-mateus", "mat": "sao-mateus",
    "mc": "sao-marcos", "marcos": "sao-marcos", "mar": "sao-marcos",
    "lc": "sao-lucas", "lucas": "sao-lucas", "luk": "sao-lucas", "luke": "sao-lucas",
    "jo": "sao-joao", "joão": "sao-joao", "joao": "sao-joao", "john": "sao-joao",
    "act": "atos-dos-apostolos", "at": "atos-dos-apostolos", "atos": "atos-dos-apostolos", "atos dos apóstolos": "atos-dos-apostolos",
    "rm": "romanos", "rom": "romanos", "romanos": "romanos",
    "1co": "i-corintios", "1cor": "i-corintios", "1 cor": "i-corintios", "1 coríntios": "i-corintios", "1 corintios": "i-corintios",
    "2co": "ii-corintios", "2cor": "ii-corintios", "2 cor": "ii-corintios", "2 coríntios": "ii-corintios", "2 corintios": "ii-corintios",
    "gl": "galatas", "gal": "galatas", "galatas": "galatas", "gálatas": "galatas",
    "ef": "efesios", "efe": "efesios", "efesios": "efesios", "efésios": "efesios",
    "fl": "filipenses", "fil": "filipenses", "fpl": "filipenses", "fp": "filipenses", "filipenses": "filipenses",
    "cl": "colossenses", "col": "colossenses", "colossenses": "colossenses",
    "1ts": "i-tessalonicenses", "1 tes": "i-tessalonicenses", "1 tessalonicenses": "i-tessalonicenses",
    "2ts": "ii-tessalonicenses", "2 tes": "ii-tessalonicenses", "2 tessalonicenses": "ii-tessalonicenses",
    "1tm": "i-timoteo", "1 tim": "i-timoteo", "1 timóteo": "i-timoteo", "1 timoteo": "i-timoteo",
    "2tm": "ii-timoteo", "2 tim": "ii-timoteo", "2 timóteo": "ii-timoteo", "2 timoteo": "ii-timoteo",
    "tt": "tito", "tito": "tito",
    "fm": "filemon", "flm": "filemon", "filemon": "filemon", "filêmon": "filemon",
    "hb": "hebreus", "heb": "hebreus", "hebreus": "hebreus",
    "tg": "sao-tiago", "tiago": "sao-tiago", "são tiago": "sao-tiago",
    "1pe": "i-sao-pedro", "1 pe": "i-sao-pedro", "1 pedro": "i-sao-pedro", "1 são pedro": "i-sao-pedro",
    "2pe": "ii-sao-pedro", "2 pe": "ii-sao-pedro", "2 pedro": "ii-sao-pedro", "2 são pedro": "ii-sao-pedro",
    "1jo": "i-sao-joao", "1 jo": "i-sao-joao", "1 joão": "i-sao-joao", "1 são joão": "i-sao-joao",
    "2jo": "ii-sao-joao", "2 jo": "ii-sao-joao", "2 joão": "ii-sao-joao", "2 são joão": "ii-sao-joao",
    "3jo": "iii-sao-joao", "3 jo": "iii-sao-joao", "3 joão": "iii-sao-joao", "3 são joão": "iii-sao-joao",
    "jd": "sao-judas", "judas": "sao-judas", "são judas": "sao-judas",
    "ap": "apocalipse", "apc": "apocalipse", "apoc": "apocalipse", "apocalipse": "apocalipse",
    # Latin spellings used in the footnotes.
    "ps": "salmos", "psalmus": "salmos", "psalmi": "salmos",
    "io": "sao-joao", "ioh": "sao-joao", "ioann": "sao-joao", "ioannes": "sao-joao",
    "iob": "jo", "ios": "josue", "iosue": "josue", "idc": "juizes", "ids": "juizes",
    "idt": "judite", "thob": "tobias", "thobias": "tobias",
    "ier": "jeremias", "ieremias": "jeremias", "is": "isaias", "isa": "isaias",
    "mich": "miqueias", "michaea": "miqueias", "soph": "sofonias", "zach": "zacarias",
    "zacharias": "zacarias", "aggaeus": "ageu", "malachias": "malaquias",
    "matth": "sao-mateus", "matthaeus": "sao-mateus", "marc": "sao-marcos",
    "marcus": "sao-marcos", "luc": "sao-lucas", "lucas": "sao-lucas",
    "act": "atos-dos-apostolos", "acta": "atos-dos-apostolos",
    "rom": "romanos", "ad romanos": "romanos",
    "1 cor": "i-corintios", "1cor": "i-corintios", "2 cor": "ii-corintios", "2cor": "ii-corintios",
    "cor": "i-corintios", "ad corinthios": "i-corintios",
    "eph": "efesios", "ad ephesios": "efesios", "phil": "filipenses", "ad philippenses": "filipenses",
    "col": "colossenses", "ad colossenses": "colossenses",
    "1 thess": "i-tessalonicenses", "2 thess": "ii-tessalonicenses",
    "1 tim": "i-timoteo", "2 tim": "ii-timoteo", "tit": "tito", "ad titum": "tito",
    "philem": "filemon", "ad philemonem": "filemon",
    "heb": "hebreus", "ad hebraeos": "hebreus", "iac": "sao-tiago", "iacobus": "sao-tiago",
    "1 petr": "i-sao-pedro", "2 petr": "ii-sao-pedro", "1 io": "i-sao-joao", "2 io": "ii-sao-joao",
    "3 io": "iii-sao-joao", "iudae": "sao-judas", "iudas": "sao-judas",
    "apoc": "apocalipse", "apocalypsis": "apocalipse", "eccli": "eclesiastico",
    "eccle": "eclesiastes", "sap": "sabedoria", "sapientia": "sabedoria",
    "prov": "proverbios", "prv": "proverbios", "proverbia": "proverbios",
    "1 par": "i-cronicas", "2 par": "ii-cronicas", "1 reg": "i-reis", "2 reg": "ii-reis",
    "1 sm": "i-samuel", "2 sm": "ii-samuel", "1 mcc": "i-macabeus", "2 mcc": "ii-macabeus",
}

# "(Mt 28,19)", "(1 Cor 15, 28)", "(cf. Jo 19, 26-27)", "(Atos 10:38)".
REF = re.compile(
    r"(?:\b[Cc]f\.?\s*)?"
    r"(?P<book>(?:[123]\s?)?[^\W\d_]{2,18}(?:\s(?:dos\s)?[^\W\d_]{2,18})?\.?)\s*"
    r"(?P<chap>\d{1,3})\s*[,:]\s*(?P<verse>\d{1,3}(?:\s*[-,.]\s*\d{1,3})*)"
)
PAREN = re.compile(r"\(([^()]{2,80})\)")
# Words that introduce a citation but are not the book name.
LEAD = ("cf", "cf.", "conforme", "segundo", "citando", "ver", "vide", "cfr")


def fold(s: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn"
    ).lower()


FOLDED = {fold(k): v for k, v in BOOKS.items()}
LOWER = {k.lower(): v for k, v in BOOKS.items()}  # keeps "jó" (Jó) apart from "jo" (João)


def resolve(book: str) -> str | None:
    key = re.sub(r"\s+", " ", book).strip().rstrip(".").lower()
    for lead in LEAD:
        if key.startswith(lead + " "):
            key = key[len(lead) + 1 :]
    if key in LOWER:
        return LOWER[key]
    key = re.sub(r"^i\b", "1", key)
    key = re.sub(r"^ii\b", "2", key)
    key = re.sub(r"^iii\b", "3", key)
    key = re.sub(r"^([123])\s*", r"\1 ", key)
    return LOWER.get(key) or FOLDED.get(key) or FOLDED.get(fold(key))


def extract(text: str, unknown: set[str], whole: bool = False) -> list[dict]:
    out, seen = [], set()
    # Body text is scanned inside parentheses only; footnote lines are scanned whole.
    for body in [text] if whole else [m.group(1) for m in PAREN.finditer(text)]:
        if not REF.search(body):
            continue
        for r in REF.finditer(body):
            raw = re.sub(r"\s+", " ", r.group("book")).strip()
            chap = int(r.group("chap"))
            slug = resolve(raw)
            # A parenthetical like "Eclesiastes 48,1" is really Eclesiástico
            # (Eclesiastes has 12 chapters), so decide that before the range check.
            if slug == "eclesiastes" and chap > CHAPTERS["eclesiastes"]:
                slug = "eclesiastico"
            if not slug or chap > CHAPTERS[slug]:
                # Otherwise keep the reading only if another book fits the chapter.
                alt = LOWER.get(raw.lower())
                slug = alt if alt and chap <= CHAPTERS[alt] else None
            if not slug:
                unknown.add(raw)
                continue
            label = f"{r.group('book').strip()} {chap},{r.group('verse').strip()}"
            label = re.sub(r"\s+", " ", label)
            if label in seen:
                continue
            seen.add(label)
            out.append({"texto": label, "url": f"{SITE}{slug}/{chap}/"})
    return out


def main() -> None:
    paras = json.loads(SRC.read_text(encoding="utf-8"))
    inline = {str(p["n"]): p for p in paras}
    lating = {str(p["n"]): p for p in json.loads(LATIN.read_text(encoding="utf-8"))}
    unknown: set[str] = set()
    refs = {}

    for n, p in lating.items():
        # The Latin page keeps the original footnotes; the PT text dropped them.
        found = extract(inline[n]["pt"], unknown)
        for nt in p.get("notas", []):
            for r in extract(nt, unknown, whole=True):
                if r not in found:
                    found.append(r)
        if found:
            refs[n] = found

    if unknown:
        print(f"AVISO: livros não reconhecidos: {sorted(unknown)}")

    total = sum(len(v) for v in refs.values())
    if not refs or total < 1000:
        raise SystemExit(f"extração suspeita: {len(refs)} parágrafos, {total} referências")
    bad = [r["url"] for v in refs.values() for r in v if not r["url"].startswith(SITE)]
    if bad:
        raise SystemExit(f"url inválida: {bad[:3]}")

    OUT.write_text(json.dumps(refs, ensure_ascii=False), encoding="utf-8")
    print(f"ok: {total} referências em {len(refs)} parágrafos -> {OUT}")


if __name__ == "__main__":
    main()
