"""Prepara os assets do design (PNG, porque o .pen não decodifica webp).

Uso: uv run --with pillow python design/prep_assets.py
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parent / "site" / "assets"
OUT = ROOT / "assets"

# Recorte da igreja da arte original (o templo fica à direita da imagem).
IGREJA = (720, 0, 1600, 685)


def main():
    OUT.mkdir(exist_ok=True)

    igreja = Image.open(SRC / "hero.webp").convert("RGB").crop(IGREJA)
    igreja = igreja.resize((880, round(880 * igreja.height / igreja.width)), Image.LANCZOS)
    igreja.save(OUT / "igreja.png", optimize=True)

    brasao = Image.open(SRC / "brasao-medalhao.webp").convert("RGBA")
    brasao.save(OUT / "brasao.png", optimize=True)

    print("assets:", jsonsorted(OUT))


def jsonsorted(path):
    return sorted(p.name for p in path.iterdir())


if __name__ == "__main__":
    main()
