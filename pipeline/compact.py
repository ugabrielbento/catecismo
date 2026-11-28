"""Compacta os dados do site sem mudar nada do que o visitante vê.

- ccc.json: remove `notas` (o app nunca leu) e separa o latim em latim.json,
  que só é baixado quando o visitante abre o bloco de texto original.
- refs.json: troca objetos {texto,url} por arrays [texto,url].
"""
import json
from pathlib import Path

BASE = Path(__file__).parent.parent / "site" / "data"


def kb(n: int) -> str:
    return f"{n / 1024:.0f} KB"


def main() -> None:
    ccc = json.loads((BASE / "ccc.json").read_text(encoding="utf-8"))
    refs = json.loads((BASE / "refs.json").read_text(encoding="utf-8"))

    antes_ccc = (BASE / "ccc.json").stat().st_size
    antes_refs = (BASE / "refs.json").stat().st_size

    # 1. ccc.json enxuto: o latim vai para um arquivo próprio.
    enxuto = [{"n": p["n"], "pt": p["pt"], "page": p["page"]} for p in ccc]
    latim = {str(p["n"]): p["la"] for p in ccc}

    (BASE / "ccc.json").write_text(
        json.dumps(enxuto, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    (BASE / "latim.json").write_text(
        json.dumps(latim, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )

    # 2. refs.json em arrays: mesma informação, sem chaves repetidas.
    refs_enxuto = {n: [[r["texto"], r["url"]] for r in lst] for n, lst in refs.items()}
    (BASE / "refs.json").write_text(
        json.dumps(refs_enxuto, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )

    depois_ccc = (BASE / "ccc.json").stat().st_size
    depois_latim = (BASE / "latim.json").stat().st_size
    depois_refs = (BASE / "refs.json").stat().st_size

    print(f"ccc.json   {kb(antes_ccc)} -> {kb(depois_ccc)}  (latim separado: {kb(depois_latim)})")
    print(f"refs.json  {kb(antes_refs)} -> {kb(depois_refs)}")
    print()
    print(f"carregamento inicial: {kb(antes_ccc + antes_refs)} -> {kb(depois_ccc + depois_refs)}")
    print(f"parágrafos: {len(enxuto)} | latim: {len(latim)} | refs: {len(refs_enxuto)}")

    # Guarda de integridade: nada pode ter se perdido.
    assert len(enxuto) == 2865, len(enxuto)
    assert len(latim) == 2865, len(latim)
    assert all(len(p) == 3 for p in enxuto)
    assert sum(len(v) for v in refs_enxuto.values()) == 3560
    assert all(len(r) == 2 for v in refs_enxuto.values() for r in v)
    print("integridade: ok")


if __name__ == "__main__":
    main()
