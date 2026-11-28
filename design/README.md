# Design — Catecismo (Pencil/pen.dev)

Layout do redesign em `catecismo.pen`. Três telas no mesmo canvas, na página `Catecismo`:

- **Home — Desktop** (1440 px)
- **Home — Mobile** (390 px)
- **Resultado — Desktop** (1440 px)

O arquivo é gerado por script, não editado à mão. Depois de mudar o layout no
script, regenere e abra de novo no Pencil:

```powershell
uv run python design/build_design.py
```

## Assets

O formato `.pen` não decodifica WebP, então `prep_assets.py` converte as imagens
de `site/assets/` para PNG e recorta a igreja da arte original:

```powershell
uv run --with pillow python design/prep_assets.py
```

As cores são variáveis do documento (`marfim`, `branco`, `dourado`, …), então
trocar a paleta é editar o dicionário `VARIABLES` em `build_design.py`.

## Limitações do formato

- Um documento `.pen` importado mantém apenas uma página; as telas ficam lado a
  lado no canvas.
- Imagens em `.pen` só resolvem em PNG/JPEG, e o caminho é relativo ao `.pen`.
- A bandeira do Vaticano é desenhada (retângulos + ícone), porque o `.pen` só
  aceita ícones de lucide, feather, phosphor e Material Symbols.
