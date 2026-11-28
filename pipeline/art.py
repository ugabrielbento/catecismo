"""Prepare generated art for the site: line-art logo and a discreet paper texture."""
from pathlib import Path

from PIL import Image, ImageEnhance

ASSETS = Path(__file__).parent.parent / "site" / "assets"


def logo() -> None:
    """Keep the wine/gold line art, drop the near-white fills so the page shows through."""
    im = Image.open(ASSETS / "logo-raw.png").convert("RGBA")
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            # whiteness: high lightness and low saturation
            lo, hi = min(r, g, b), max(r, g, b)
            if lo > 190 or (hi - lo) < 22 and lo > 165:
                px[x, y] = (r, g, b, 0)
            elif lo > 150:  # antialiased edge: fade instead of hard cut
                px[x, y] = (r, g, b, int(a * (1 - (lo - 150) / 90)))

    bbox = im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
    im = im.crop(bbox)
    side = max(im.size)
    pad = int(side * 0.06)
    canvas = Image.new("RGBA", (side + pad * 2, side + pad * 2), (0, 0, 0, 0))
    canvas.paste(im, ((canvas.width - im.width) // 2, (canvas.height - im.height) // 2))
    canvas.resize((512, 512), Image.LANCZOS).save(
        ASSETS / "logo.png", optimize=True
    )
    print("logo.png", round((ASSETS / "logo.png").stat().st_size / 1024, 1), "KB")


def paper() -> None:
    """Match the palette (warm sand) and compress; the site shows it at low opacity."""
    im = Image.open(ASSETS / "paper-raw.png").convert("RGB")
    w, h = im.size
    # centre crop to 3:2 to keep the even middle area
    target = (int(h * 1.5), h)
    left = (w - target[0]) // 2
    im = im.crop((left, 0, left + target[0], h)).resize((1200, 800), Image.LANCZOS)
    # pull it toward the page tone so it reads as paper, not cardboard
    im = ImageEnhance.Brightness(im).enhance(1.14)
    im = ImageEnhance.Color(im).enhance(0.72)
    im.save(ASSETS / "papel.webp", quality=82, method=6)
    print("papel.webp", round((ASSETS / "papel.webp").stat().st_size / 1024, 1), "KB")


if __name__ == "__main__":
    logo()
    paper()
