"""Prepara o brasao da bandeira como arte do hero (lado direito)."""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).parent.parent
SRC = ROOT / "Bandeira Dourada com Brasão Religioso.png"
OUT = ROOT / "site" / "assets"


def main() -> None:
    im = Image.open(SRC).convert("RGBA")

    # Bounding box do escudo + fita, medido na imagem.
    # Folga de 18px em volta para nao cortar o contorno dourado.
    box = (833, 226, 1466, 812)
    escudo = im.crop(box)

    # Altura final 560px (o hero tem ~331px de altura; a imagem cobre com folga).
    alt = 560
    larg = round(escudo.width * alt / escudo.height)
    escudo = escudo.resize((larg, alt), Image.LANCZOS)

    escudo.save(OUT / "brasao.webp", quality=88, method=6)
    p = OUT / "brasao.webp"
    print("brasao.webp", escudo.size, round(p.stat().st_size / 1024, 1), "KB")


if __name__ == "__main__":
    main()
