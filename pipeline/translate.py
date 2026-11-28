"""Translate the Latin paragraphs to PT-BR with the free Google endpoint.

Paragraphs are sent in batches separated by an "@@@" marker (10x fewer requests).
Results are cached in translations.json, so reruns only translate what is missing.
"""
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests

BASE = Path(__file__).parent
SRC = BASE / "ccc_latin.json"
CACHE = BASE / "translations.json"
OUT = BASE.parent / "site" / "data" / "ccc.json"
URL = "https://translate.googleapis.com/translate_a/single"
SEP = "\n@@@\n"
MAX_CHARS = 3500  # endpoint limit is ~5k

# Google translates Latin into European Portuguese; normalise the spellings
# that differ in Brazil (the official Brazilian Catechism uses these forms).
PT_BR = {
    "facto": "fato", "factos": "fatos",
    "actual": "atual", "actuais": "atuais", "actualmente": "atualmente", "actualizar": "atualizar",
    "actua": "atua", "actuar": "atuar", "actuam": "atuam",
    "acto": "ato", "actos": "atos", "activa": "ativa", "activo": "ativo",
    "actividade": "atividade", "actividades": "atividades",
    "acção": "ação", "acções": "ações",
    "afecta": "afeta", "afectam": "afetam",
    "colectiva": "coletiva", "colectivo": "coletivo",
    "directa": "direta", "directo": "direto", "directamente": "diretamente",
    "efectiva": "efetiva", "efectivo": "efetivo",
    "objecto": "objeto", "objectos": "objetos", "objectiva": "objetiva",
    "objectivamente": "objetivamente", "objectivo": "objetivo", "objectivos": "objetivos",
    "protecção": "proteção", "recta": "reta", "recto": "reto",
    "reflecte": "reflete", "reflectem": "refletem", "reflectir": "refletir",
    "reflectiam": "refletiam", "secção": "seção",
    "excepção": "exceção", "excepto": "exceto",
    "baptismo": "batismo", "baptismos": "batismos", "baptismal": "batismal",
    "baptismais": "batismais", "baptista": "batista", "baptizado": "batizado",
    "baptizada": "batizada", "baptizados": "batizados", "baptizadas": "batizadas",
    "baptizar": "batizar", "ecuménico": "ecumênico", "ecuménica": "ecumênica",
    "ecuménicos": "ecumênicos", "connosco": "conosco", "óptimo": "ótimo",
    "óptima": "ótima", "carácter": "caráter", "egipto": "Egito",
}
PT_BR_RE = re.compile(r"\b(" + "|".join(map(re.escape, PT_BR)) + r")\b", re.IGNORECASE)


def to_br(text: str) -> str:
    def repl(m: re.Match) -> str:
        word = m.group(0)
        fixed = PT_BR[word.lower()]
        return fixed[0].upper() + fixed[1:] if word[0].isupper() else fixed

    # Brazilian editions use curly quotes, not the Latin guillemets.
    return PT_BR_RE.sub(repl, text).replace("«", "“").replace("»", "”")


def request(text: str) -> str:
    r = requests.get(
        URL,
        params={"client": "gtx", "sl": "la", "tl": "pt-BR", "dt": "t", "q": text},
        timeout=60,
    )
    r.raise_for_status()
    return "".join(seg[0] for seg in r.json()[0] if seg and seg[0]).strip()


def one(text: str) -> str:
    for attempt in range(5):
        try:
            pt = request(text)
            if pt:
                time.sleep(0.2)
                return pt
        except (requests.RequestException, ValueError, TypeError, IndexError):
            pass
        time.sleep(2**attempt)
    raise RuntimeError(f"translation failed: {text[:60]}")


def translate_batch(items: list[dict]) -> list[str]:
    if len(items) == 1:
        return [one(items[0]["la"])]
    joined = SEP.join(p["la"] for p in items)
    for attempt in range(3):
        try:
            parts = re.split(r"\s*@@@\s*", request(joined))
            if len(parts) == len(items) and all(p.strip() for p in parts):
                time.sleep(0.2)
                return [p.strip() for p in parts]
        except (requests.RequestException, ValueError, TypeError, IndexError):
            pass
        time.sleep(2**attempt)
    return [one(p["la"]) for p in items]  # marker lost: retry one by one


def batches(items: list[dict]) -> list[list[dict]]:
    out, buf, size = [], [], 0
    for p in items:
        if buf and size + len(p["la"]) > MAX_CHARS:
            out.append(buf)
            buf, size = [], 0
        buf.append(p)
        size += len(p["la"]) + len(SEP)
    if buf:
        out.append(buf)
    return out


def save(cache: dict) -> None:
    CACHE.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    src = json.loads(SRC.read_text(encoding="utf-8"))
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    todo = [p for p in src if str(p["n"]) not in cache]
    work = batches(todo)
    print(f"{len(src)} paragraphs, {len(todo)} to translate in {len(work)} batches")

    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = {pool.submit(translate_batch, b): b for b in work}
            for i, fut in enumerate(as_completed(futures), 1):
                for p, pt in zip(futures[fut], fut.result()):
                    cache[str(p["n"])] = pt
                if i % 10 == 0:
                    save(cache)
                    print(f"{i}/{len(work)} batches")
    finally:
        save(cache)

    missing = [p["n"] for p in src if str(p["n"]) not in cache]
    if missing:
        raise SystemExit(f"still missing: {missing[:20]}")

    data = [
        {
            "n": p["n"],
            "pt": to_br(cache[str(p["n"])]),
            "la": p["la"],
            "page": p["page"],
            "notas": p.get("notas", []),
        }
        for p in src
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print(f"ok: {len(data)} paragraphs -> {OUT}")


if __name__ == "__main__":
    main()
