"""Monta um medalhão circular com o brasão, do mesmo tamanho do estandarte papal."""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).parent.parent
SRC = ROOT / "Bandeira Dourada com Brasão Religioso.png"
OUT = ROOT / "site" / "assets"

CREAM = (250, 240, 223)
GOLD = (138, 112, 64)


def main() -> None:
    im = Image.open(SRC).convert("RGB")

    # Bounding box do escudo + fita (medido: 850..1448 x 250..786), com folga.
    box = (838, 238, 1460, 800)
    escudo = im.crop(box).convert("RGBA")
    w, h = escudo.size
    px = escudo.load()

    # O tecido branco da bandeira vira transparente: flood fill a partir das
    # bordas, tolerante a sombra, para não comer o dourado do contorno.
    for x in range(w):
        for y in (0, h - 1):
            _flood(escudo, x, y)
    for y in range(h):
        for x in (0, w - 1):
            _flood(escudo, x, y)

    # Recorta o que sobrou de conteúdo.
    bbox = escudo.getbbox()
    escudo = escudo.crop(bbox)

    # Medalhão: círculo creme, aro dourado, brasão centralizado.
    size = 320
    medal = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(medal)
    d.ellipse((0, 0, size - 1, size - 1), fill=CREAM)

    inner = int(size * 0.82)
    escala = inner / max(escudo.size)
    novo = (max(1, round(escudo.width * escala)), max(1, round(escudo.height * escala)))
    esc = escudo.resize(novo, Image.LANCZOS)
    medal.alpha_composite(esc, ((size - novo[0]) // 2, (size - novo[1]) // 2))

    # Aro dourado por último, por cima.
    d.ellipse((1, 1, size - 2, size - 2), outline=GOLD, width=5)

    medal.save(OUT / "brasao-medalhao.webp", quality=90, method=6)
    p = OUT / "brasao-medalhao.webp"
    print("brasao-medalhao.webp", medal.size, round(p.stat().st_size / 1024, 1), "KB")


def _flood(img: Image.Image, x: int, y: int) -> None:
    """Torna transparente a região clara conectada ao ponto (tolerante)."""
    w, h = img.size
    px = img.load()
    alvo = px[x, y]
    if not _claro(alvo):
        return
    pilha = [(x, y)]
    vistos = set()
    while pilha:
        cx, cy = pilha.pop()
        if (cx, cy) in vistos or not (0 <= cx < w and 0 <= cy < h):
            continue
        vistos.add((cx, cy))
        p = px[cx, cy]
        if not _claro(p):
            continue
        px[cx, cy] = (p[0], p[1], p[2], 0)
        pilha.extend(((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)))


def _claro(p) -> bool:
    """Branco/cinza muito claro do tecido — mas não o azul nem o dourado."""
    r, g, b = p[0], p[1], p[2]
    if p[3] == 0:
        return False
    return min(r, g, b) > 168 and (max(r, g, b) - min(r, g, b)) < 30


if __name__ == "__main__":
    main()
