"""Limpeza final dos assets: remove órfãos e recomprime o que dá.

Cada arquivo só é apagado se não aparecer em nenhum HTML, CSS ou JS do site.
"""
import re
from pathlib import Path

from PIL import Image

SITE = Path(__file__).parent.parent / "site"


def referenciados() -> set[str]:
    usados = set()
    for f in list(SITE.glob("*.html")) + list(SITE.glob("*.css")) + list(SITE.glob("*.js")):
        texto = f.read_text(encoding="utf-8")
        usados |= set(re.findall(r"assets/([A-Za-z0-9._-]+)", texto))
    return usados


def main() -> None:
    usados = referenciados()
    print("usados no código:", sorted(usados))

    for f in sorted((SITE / "assets").iterdir()):
        if f.name not in usados:
            print(f"removido (órfão): {f.name}  {f.stat().st_size / 1024:.0f} KB")
            f.unlink()

    # Redimensionar para o tamanho real de exibição (com folga para telas retina).
    alvos = {
        "igreja.webp": (720, 900),
        "brasao-medalhao.webp": (148, 148),
    }
    for nome, (w, h) in alvos.items():
        p = SITE / "assets" / nome
        if not p.exists():
            continue
        antes = p.stat().st_size
        im = Image.open(p).convert("RGBA")
        im.thumbnail((w, h), Image.LANCZOS)
        im.save(p, quality=86, method=6)
        print(f"{nome}: {antes / 1024:.0f} KB -> {p.stat().st_size / 1024:.0f} KB ({im.size[0]}x{im.size[1]})")

    print()
    total = sum(f.stat().st_size for f in (SITE / "assets").iterdir())
    print(f"assets: {total / 1024:.0f} KB")


if __name__ == "__main__":
    main()
