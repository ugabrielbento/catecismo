"""Gera miniaturas dos retratos dos papas para a timeline.

Os originais em site/assets/papas/ somam ~35 MB; num círculo de 84 px isso é
desperdício. Aqui cada retrato vira um WebP de 128 px em site/assets/papas/thumbs/,
com o mesmo nome. Os originais não são tocados.

    uv run --with pillow python pipeline/thumbs.py
"""

from pathlib import Path

from PIL import Image

BASE = Path(__file__).parent.parent / "site" / "assets" / "papas"
SAIDA = BASE / "thumbs"
LADO = 128
EXTENSOES = {".png", ".jpg", ".jpeg", ".webp"}


def main() -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)

    originais = [f for f in BASE.iterdir() if f.is_file() and f.suffix.lower() in EXTENSOES]
    if not originais:
        raise SystemExit(f"nenhuma imagem em {BASE}")

    antes = depois = 0
    for arquivo in sorted(originais):
        destino = SAIDA / (arquivo.stem + ".webp")
        antes += arquivo.stat().st_size
        imagem = Image.open(arquivo)
        # WebP não aceita paleta/transparência indexada como o PNG do Vaticano.
        imagem = imagem.convert("RGB")
        imagem.thumbnail((LADO, LADO), Image.LANCZOS)
        imagem.save(destino, "WEBP", quality=82, method=6)
        depois += destino.stat().st_size

    print(f"{len(originais)} retratos: {antes / 1024 / 1024:.1f} MB -> {depois / 1024:.0f} KB")
    print(f"saída: {SAIDA}")


if __name__ == "__main__":
    main()
