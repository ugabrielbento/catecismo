"""Gera design/catecismo.pen (formato .pen 2.26) a partir da referência em design/referencia.

Uso: uv run python design/build_design.py
"""
import json
import os

MARFIM = "#F8F5EF"
BRANCO = "#FFFCF8"
DOURADO = "#B58A50"
DOURADO_CLARO = "#D8BD91"
DOURADO_SUAVE = "#EDE2CD"
VINHO = "#7D1E2D"
AZUL = "#253343"
CINZA = "#6C6C70"
DOURADO_TEXTO = "#8A6535"
PLACEHOLDER = "#6E6C68"
LINHA = "#E6DDCD"
LINHA_SUAVE = "#F0E8DA"
CREME = "#F6EFE3"
TEXTO_MEDIO = "#3B4757"
DISPLAY = "Cormorant Garamond"
SANS = "Inter"
ASSETS = "assets/"

VARIABLES = {
    "marfim": {"type": "color", "value": MARFIM},
    "branco": {"type": "color", "value": BRANCO},
    "dourado": {"type": "color", "value": DOURADO},
    "douradoClaro": {"type": "color", "value": DOURADO_CLARO},
    "douradoSuave": {"type": "color", "value": DOURADO_SUAVE},
    "vinho": {"type": "color", "value": VINHO},
    "azul": {"type": "color", "value": AZUL},
    "cinza": {"type": "color", "value": CINZA},
    "linha": {"type": "color", "value": LINHA},
    "creme": {"type": "color", "value": CREME},
}
V = "$"

_counter = [0]


def uid(prefix):
    _counter[0] += 1
    safe = "".join(c if c.isalnum() else "-" for c in prefix.lower())
    return "n%d-%s" % (_counter[0], safe)


def shadow(y=18, blur=44, color="#25334318"):
    return [{"type": "shadow", "shadowType": "outer",
             "offset": {"x": 0, "y": y}, "blur": blur, "color": color}]


def text(name, content, size=15, family=SANS, weight="400", color=V + "azul",
         ls=0, lh=None, w=None, align=None, italic=False):
    node = {"type": "text", "id": uid(name), "name": name, "content": content,
            "fontFamily": family, "fontSize": size, "fontWeight": weight,
            "fill": color, "textGrowth": "auto"}
    if ls:
        node["letterSpacing"] = ls
    if lh is not None:
        node["lineHeight"] = lh
    if w is not None:
        node["width"] = w
        node["textGrowth"] = "fixed-width"
    if align:
        node["textAlign"] = align
    if italic:
        node["fontStyle"] = "italic"
    return node


def frame(name, x=None, y=None, w=None, h=None, bg=None, rounded=None,
          layout=None, gap=None, padding=None, justify=None, items=None,
          stroke=None, stroke_width=1, effect=None, clip=False, children=None,
          opacity=None, absolute=False):
    # Sem layout explícito, um frame com filhos empilha na vertical; sem filhos,
    # posiciona livremente.
    if layout is None:
        layout = "vertical" if children else "none"
    node = {"type": "frame", "id": uid(name), "name": name, "layout": layout}
    if absolute:
        node["layoutPosition"] = "absolute"
    if x is not None:
        node["x"] = x
    if y is not None:
        node["y"] = y
    if w is not None:
        node["width"] = w
    if h is not None:
        node["height"] = h
    if bg:
        node["fill"] = bg
    if rounded is not None:
        node["cornerRadius"] = rounded
    if gap is not None:
        node["gap"] = gap
    if padding is not None:
        node["padding"] = padding
    if justify:
        node["justifyContent"] = justify
    if items:
        node["alignItems"] = items
    if stroke:
        node["stroke"] = stroke
        if stroke_width is not None:
            node["strokeWidth"] = stroke_width
        node["strokeAlignment"] = "inner"
    if effect:
        node["effect"] = effect
    if clip:
        node["clip"] = True
    if opacity is not None:
        node["opacity"] = opacity
    node["children"] = children or []
    return node


def rect(name, x=None, y=None, w=None, h=None, bg=None, rounded=None,
         stroke=None, opacity=None):
    node = {"type": "rectangle", "id": uid(name), "name": name,
            "width": w, "height": h}
    if x is not None:
        node["x"] = x
    if y is not None:
        node["y"] = y
    if bg:
        node["fill"] = bg
    if rounded is not None:
        node["cornerRadius"] = rounded
    if stroke:
        node["stroke"] = stroke
        node["strokeWidth"] = 1
    if opacity is not None:
        node["opacity"] = opacity
    return node


def ellipse(name, x, y, w, h, bg, opacity=None):
    node = {"type": "ellipse", "id": uid(name), "name": name, "x": x, "y": y,
            "width": w, "height": h, "fill": bg}
    if opacity is not None:
        node["opacity"] = opacity
    return node


def icon(name, icon_name, size=18, color=V + "dourado", library="lucide",
         x=None, y=None):
    node = {"type": "icon", "id": uid(name), "name": name, "library": library,
            "icon": icon_name, "width": size, "height": size}
    if color:
        node["fill"] = color
    if x is not None:
        node["x"] = x
    if y is not None:
        node["y"] = y
    return node


def image(name, file, w, h, x=None, y=None, rounded=None, opacity=None):
    node = frame(name, x=x, y=y, w=w, h=h, rounded=rounded,
                 clip=bool(rounded), opacity=opacity)
    node["fill"] = [{"type": "image", "url": ASSETS + file, "mode": "cover"}]
    return node


# ------------------------------------------------------------ peças reutilizadas
def brasao(size=40):
    return image("Brasão", "brasao.png", size, size, rounded=size // 8)


def bandeira(size=30):
    """Bandeira do Vaticano desenhada — o formato .pen só aceita ícones de
    lucide/feather/phosphor/Material Symbols, não o emoji do Vaticano."""
    metade = size // 2
    return frame("Bandeira", w=size, h=size, rounded=3, clip=True,
                 layout="horizontal", children=[
                     rect("Faixa amarela", w=metade, h=size, bg="#F2CD3E"),
                     frame("Faixa branca", w=size - metade, h=size, bg="#FFFFFF",
                           layout="horizontal", justify="center", items="center",
                           children=[icon("Brasão papal", "crown",
                                          size=round(size * 0.42),
                                          color="#C8A02C")])])


def ornamento_brasao(size=30):
    return brasao(size)




def marca(nome=21, sub=12, selo=42):
    return frame("Marca", layout="horizontal", gap=13, items="center",
                 children=[brasao(selo),
                           frame("Marca texto", layout="vertical", gap=1,
                                 children=[
                                     text("Nome", "CATECISMO", size=nome,
                                          family=DISPLAY, weight="500",
                                          color=V + "azul", ls=round(nome * 0.16, 1)),
                                     text("Sub nome", "DA IGREJA CATÓLICA", size=sub,
                                          color=DOURADO_TEXTO,
                                          ls=round(sub * 0.27, 1))])])


CATEGORIAS = [("Batismo", "droplet"), ("Eucaristia", "wine"),
              ("Confissão", "cross"), ("Matrimônio", "heart"),
              ("Orações", "hand-heart"), ("Purgatório", "flame")]


def chip(label, icon_name, largura=None, size_label=12, size_icone=16):
    return frame("Chip %s" % label, w=largura or "fit_content", h=48,
                 bg=V + "branco", rounded=999, layout="horizontal", gap=9,
                 padding=[0, 18, 0, 18], items="center", stroke=V + "linha",
                 children=[icon("Icone %s" % label, icon_name, size=size_icone),
                           text("Rotulo %s" % label, label.upper(), size=size_label,
                                weight="500", color=V + "azul", ls=1.2)])


def chip_faixa(nomes, largura, prefixo, compacto=False):
    """Chips dividindo a largura disponível em partes iguais."""
    sobra = 10 * (len(nomes) - 1)
    cada = (largura - sobra) // len(nomes)
    return frame("Faixa %s" % prefixo, w=largura, layout="horizontal", gap=10,
                 children=[chip(n, ic, cada,
                                12,
                                15 if compacto else 16) for n, ic in nomes])


def categorias(largura):
    if largura >= 700:
        return chip_faixa(CATEGORIAS, largura, "única")
    # No celular, duas colunas por linha: o rótulo completo cabe sem corte.
    metade = (largura - 10) // 2
    pares = [CATEGORIAS[i:i + 2] for i in range(0, len(CATEGORIAS), 2)]
    return frame("Categorias", w=largura, layout="vertical", gap=8,
                 children=[
                     frame("Faixa %d" % i, w=largura, layout="horizontal", gap=10,
                           children=[chip(n, ic, metade, 12, 15) for n, ic in par])
                     for i, par in enumerate(pares)])


def valor(titulo, corpo, icon_name, largura, borda=False):
    return frame("Valor %s" % titulo, w=largura, layout="horizontal", gap=16,
                 padding=[24, 26, 24, 26], items="start",
                 stroke=LINHA_SUAVE if borda else None,
                 stroke_width={"left": 1} if borda else None,
                 children=[
                     frame("Circulo %s" % titulo, w=58, h=58, bg=V + "creme",
                           rounded=999, layout="horizontal", justify="center",
                           items="center",
                           children=[icon("Icone %s" % titulo, icon_name, size=24)]),
                     frame("Texto %s" % titulo, w=largura - 58 - 16 - 52,
                           layout="vertical", gap=6,
                           children=[
                               text("Titulo %s" % titulo, titulo, size=21,
                                    family=DISPLAY, weight="500", color=V + "azul"),
                               text("Corpo %s" % titulo, corpo, size=13.5,
                                    color=V + "cinza", lh=1.6,
                                    w=largura - 58 - 16 - 52)])])


def social(icon_name, label, size=38):
    return frame("Social %s" % label, w=size, h=size, bg="#F3EDE2", rounded=999,
                 layout="horizontal", justify="center", items="center",
                 children=[icon("Icone %s" % label, icon_name, size=16,
                                color="#5A6472")])


def busca(w, altura=64, tam_placeholder=16, tam_botao=19, placeholder=None):
    ref = w - 9 - 26 - 21 - 16 - (altura - 18) - 9 - 16
    return frame("Campo de pesquisa", w=w, h=altura, bg=V + "branco", rounded=999,
                 layout="horizontal", gap=16, padding=[0, 9, 0, 26],
                 items="center", stroke=V + "linha",
                 effect=shadow(14, 34, "#25334312"),
                 children=[
                     icon("Lupa campo", "search", size=21, color="#8A8F98"),
                     text("Placeholder",
                          placeholder or "Digite sua dúvida sobre a fé...",
                          size=tam_placeholder, color=PLACEHOLDER, w=ref),
                     frame("Enviar", w=altura - 18, h=altura - 18, bg=V + "dourado",
                           rounded=999, layout="horizontal", justify="center",
                           items="center",
                           children=[icon("Seta", "arrow-right", size=tam_botao,
                                          color="#FFFFFF")])])


def aviso(w):
    return frame("Aviso", w=w, bg="#FDF9F1", rounded=14, stroke=DOURADO_SUAVE,
                 layout="horizontal", gap=16, padding=[18, 24, 18, 24],
                 items="center",
                 children=[
                     frame("Circulo info", w=34, h=34, bg="#F1E7D4", rounded=999,
                           layout="horizontal", justify="center", items="center",
                           children=[icon("Info", "info", size=17)]),
                     text("Aviso texto",
                          "Tradução de estudo, não oficial. O texto normativo é o latino, "
                          "disponível em cada resultado. Em caso de dúvida doutrinal, "
                          "procure um sacerdote.", size=14, color="#414B58",
                          lh=1.55, w=w - 34 - 16 - 48 - 8)])


def citacao(w, tamanho=18):
    return frame("Citação", w=w, layout="vertical", gap=10,
                 padding=[24, 24, 24, 24], bg=V + "branco", rounded=16,
                 stroke=LINHA_SUAVE, effect=shadow(22, 46, "#2533431a"),
                 children=[icon("Aspas", "quote", size=22),
                           text("Citação texto",
                                "“Meu povo é destruído por falta de conhecimento.”",
                                size=tamanho, family=DISPLAY, italic=True,
                                color="#2C3A4A", lh=1.45, w=w - 48),
                           text("Citação fonte", "OSÉIAS 4,6", size=12,
                                color=DOURADO_TEXTO, ls=1.6)])


def ornamento(largura_linha, gap=14):
    return frame("Ornamento", layout="horizontal", gap=gap, items="center",
                 children=[rect("Linha esq", w=largura_linha, h=1,
                                bg=V + "douradoClaro"),
                           icon("Cruz", "cross", size=17),
                           rect("Linha dir", w=largura_linha, h=1,
                                bg=V + "douradoClaro")])


def hero_texto(largura, titulo, sub, escala, intro_w=None):
    intro_w = intro_w or largura
    return frame("Hero texto", w=largura, layout="vertical", gap=0, items="start",
                 children=[
                     frame("Marcas", layout="horizontal", gap=10, items="center",
                           children=[bandeira(round(30 * escala)),
                                     brasao(round(30 * escala))]),
                     frame("Titulo bloco", layout="vertical", gap=6,
                           padding=[22, 0, 0, 0],
                           children=[
                               text("Titulo", "CATECISMO", size=titulo,
                                    family=DISPLAY, weight="300", color=V + "azul"),
                               text("Subtitulo", "DA IGREJA CATÓLICA", size=sub,
                                    family=DISPLAY, weight="500",
                                    color=V + "dourado", ls=round(escala * 9, 1))]),
                     frame("Ornamento holder", padding=[26, 0, 26, 0],
                           children=[ornamento(round(186 * escala))]),
                     text("Intro",
                          "Tire suas dúvidas sobre a fé católica. As respostas são os "
                          "parágrafos do Catecismo da Igreja Católica, na edição típica "
                          "latina.", size=max(13, round(18 * escala)),
                          color="#38465A",
                          lh=1.62, w=intro_w)])


def header(w=1440, compacto=False):
    if compacto:
        return frame("Header", w=w, h=72, bg=V + "marfim", layout="horizontal",
                     padding=[0, 20, 0, 20], items="center",
                     justify="space_between",
                     children=[marca(14, 12, 32),
                               frame("Acoes", layout="horizontal", gap=16,
                                     items="center",
                                     children=[icon("Tema", "sun", size=18,
                                                    color="#5A6472"),
                                               icon("Lupa", "search", size=18,
                                                    color="#5A6472")])])

    menu = frame("Menu", h=44, layout="horizontal", gap=38, items="center",
                 children=[
                     frame("Inicio", layout="vertical", gap=7, items="center",
                           children=[text("Inicio rotulo", "Início", size=14.5,
                                          color="#1D2836"),
                                     rect("Inicio linha", w=44, h=2,
                                          bg=V + "dourado")]),
                     text("Sobre", "Sobre", size=14.5, color=TEXTO_MEDIO),
                     text("Categorias", "Categorias", size=14.5, color=TEXTO_MEDIO),
                     text("Favoritos", "Favoritos", size=14.5, color=TEXTO_MEDIO),
                     text("Ajuda", "Ajuda", size=14.5, color=TEXTO_MEDIO)])

    acoes = frame("Acoes", layout="horizontal", gap=22, items="center",
                  children=[
                      frame("Idioma", layout="horizontal", gap=6, items="center",
                            children=[icon("Globo", "globe", size=17,
                                           color="#5A6472"),
                                      text("Idioma sigla", "PT", size=14,
                                           color=TEXTO_MEDIO),
                                      icon("Chevron", "chevron-down", size=14,
                                           color="#8A8F98")]),
                      icon("Tema", "sun", size=18, color="#5A6472"),
                      frame("Botao busca", w=42, h=42, bg=V + "dourado",
                            rounded=10, layout="horizontal", justify="center",
                            items="center",
                            children=[icon("Lupa", "search", size=18,
                                           color="#FFFFFF")])])

    return frame("Header", w=w, h=96, bg=V + "marfim", layout="horizontal",
                 padding=[26, 88, 26, 88], items="center",
                 justify="space_between",
                 children=[marca(), frame("Acoes", layout="horizontal", gap=28,
                                          items="center",
                                          children=[menu, acoes])])


def footer(w=1440, compacto=False):
    largura_texto = w - 48 if compacto else None
    linhas = frame("Footer texto", layout="vertical", gap=4, children=[
        text("Linha 1",
             "Texto latino: Catechismus Catholicae Ecclesiae © Libreria Editrice "
             "Vaticana.", size=12.5, color=V + "cinza", w=largura_texto, lh=1.5),
        text("Linha 2", "Site de estudo, sem vínculo oficial com a Santa Sé.",
             size=12.5, color=V + "cinza", w=largura_texto),
        text("Linha 3", "Bandeira: domínio público (Goran tek-en, Wikimedia Commons).",
             size=12.5, color=V + "cinza", w=largura_texto)])
    redes = frame("Sociais", layout="horizontal", gap=12, children=[
        social("facebook", "Facebook"), social("instagram", "Instagram"),
        social("youtube", "YouTube"), social("mail", "Contato")])
    if compacto:
        return frame("Footer", w=w, layout="vertical", gap=10,
                     padding=[26, 24, 26, 24], stroke="#E9E1D2",
                     stroke_width={"top": 1}, children=[linhas, redes])
    return frame("Footer", w=w, h=150, bg=V + "marfim", stroke="#E9E1D2",
                 stroke_width={"top": 1}, layout="horizontal",
                 padding=[42, 88, 42, 88], items="start",
                 justify="space_between", children=[linhas, redes])


def gradiente(nome, w, h, x, y, cores, rotation=180):
    node = rect(nome, x=x, y=y, w=w, h=h)
    node["fill"] = [{"type": "gradient", "gradientType": "linear",
                     "rotation": rotation,
                     "colors": [{"color": c, "position": p} for c, p in cores]}]
    return node


# ------------------------------------------------------------------ Home desktop
def home_desktop():
    fundo = frame("Fundo", w=1440, h=1240, layout="none", clip=True,
                  absolute=True, x=0, y=0,
                  children=[ellipse("Curva canto sup", 1000, -240, 820, 760,
                                    "#B58A5009"),
                            ellipse("Curva lateral", -260, 520, 620, 620,
                                    "#B58A5007"),
                            image("Igreja", "igreja.png", 780, 620, x=690, y=26,
                                  opacity=0.92),
                            # suaviza as bordas duras da arte
                            gradiente("Fade esquerda", 320, 620, 690, 26,
                                      [("#F8F5EF", 0), ("#F8F5EF00", 1)], 270),
                            gradiente("Fade base", 780, 240, 690, 406,
                                      [("#F8F5EF00", 0), ("#F8F5EF", 1)], 180),
                            ellipse("Curva rodapé", 940, 880, 700, 520,
                                    "#B58A5008")])
    return frame(
        "Home — Desktop", x=0, y=0, w=1440, bg=V + "marfim", clip=True,
        layout="vertical", gap=0,
        children=[
            fundo,
            header(),

            frame("Hero", padding=[54, 88, 34, 88], layout="horizontal",
                  justify="space_between", items="start",
                  children=[hero_texto(620, 84, 20, 1.0, 540),
                            frame("Citacao holder", padding=[190, 0, 0, 0],
                                  children=[citacao(254)])]),

            frame("Faixa busca", padding=[0, 88, 0, 88], layout="vertical",
                  gap=34, children=[busca(1010), categorias(1010)]),

            frame("Valores", padding=[44, 88, 0, 88], children=[
                frame("Cartao valores", w=1264, layout="horizontal",
                      items="start", bg=V + "branco", rounded=18,
                      stroke="#EFE7D8", effect=shadow(16, 40, "#25334312"),
                      children=[
                          valor("Fiel à Tradição",
                                "Conteúdo baseado na tradição e no Catecismo "
                                "da Igreja Católica, em fidelidade ao "
                                "Magistério.", "book-open", 421),
                          valor("Fonte Oficial",
                                "Texto oficial da Igreja Católica, com "
                                "referência aos parágrafos do Catecismo.",
                                "shield-check", 421, True),
                          valor("Para sua Jornada",
                                "Aprofunde sua fé com clareza e segurança "
                                "doutrinária.", "heart", 422, True)])]),

            frame("Faixa aviso", padding=[44, 336, 44, 336], children=[
                aviso(768)]),

            footer(),
        ])


# ------------------------------------------------------------------- Home mobile
def home_mobile():
    fundo = frame("Fundo", w=390, h=1000, layout="none", clip=True,
                  absolute=True, x=0, y=0,
                  children=[ellipse("Curva topo", 150, -160, 460, 420, "#B58A5010"),
                            image("Igreja", "igreja.png", 340, 240, x=70, y=56,
                                  opacity=0.35)])
    return frame(
        "Home — Mobile", x=1520, y=0, w=390, bg=V + "marfim", clip=True,
        layout="vertical", gap=0,
        children=[
            fundo,
            header(w=390, compacto=True),
            frame("Conteudo", layout="vertical", gap=26, padding=[16, 24, 0, 24],
                  children=[
                      hero_texto(342, 52, 13.5, 0.62),
                      busca(342, 58, 15, 18, "Digite sua dúvida..."),
                      categorias(342),
                      citacao(342),
                      frame("Cartao valores", layout="vertical", bg=V + "branco",
                            rounded=16, stroke="#EFE7D8",
                            effect=shadow(14, 34, "#25334310"),
                            children=[
                                valor_mobile("Fiel à Tradição",
                                             "Conteúdo baseado na tradição e no "
                                             "Catecismo, fiel ao Magistério.",
                                             "book-open"),
                                valor_mobile("Fonte Oficial",
                                             "Texto oficial da Igreja, com referência "
                                             "aos parágrafos do Catecismo.",
                                             "shield-check", True),
                                valor_mobile("Para sua Jornada",
                                             "Aprofunde sua fé com clareza e segurança "
                                             "doutrinária.", "heart", True)]),
                      aviso(342),
                  ]),
            frame("Faixa rodape", padding=[24, 0, 0, 0], children=[
                footer(w=390, compacto=True)]),
        ])


def valor_mobile(titulo, corpo, icon_name, borda=False):
    return frame("Valor %s" % titulo, w=342, layout="horizontal", gap=14,
                 padding=[20, 20, 20, 20], items="start",
                 stroke=LINHA_SUAVE if borda else None,
                 stroke_width={"top": 1} if borda else None,
                 children=[
                     frame("Circulo %s" % titulo, w=46, h=46, bg=V + "creme",
                           rounded=999, layout="horizontal", justify="center",
                           items="center",
                           children=[icon("Icone %s" % titulo, icon_name, size=20)]),
                     frame("Texto %s" % titulo, w=342 - 46 - 14 - 40,
                           layout="vertical", gap=4,
                           children=[
                               text("Titulo %s" % titulo, titulo, size=18,
                                    family=DISPLAY, weight="500", color=V + "azul"),
                               text("Corpo %s" % titulo, corpo, size=12.5,
                                    color=V + "cinza", lh=1.55,
                                    w=342 - 46 - 14 - 40)])])


# ---------------------------------------------------------------- Resultado
def referencia(num, corpo, latim):
    return frame("Referencia %s" % num, w=898, layout="horizontal", gap=14,
                 padding=[16, 0, 16, 0], items="start",
                 stroke=V + "linha", stroke_width={"bottom": 1},
                 children=[
                     frame("Paragrafo %s" % num, w=48, h=26, bg=V + "creme",
                           rounded=6, layout="horizontal", justify="center",
                           items="center",
                           children=[text("Num %s" % num, num, size=12.5,
                                          weight="600", color="#7A5730")]),
                     frame("Texto ref %s" % num, w=836, layout="vertical", gap=5,
                           children=[
                               text("Ref titulo %s" % num, corpo, size=14.5,
                                    color=V + "azul", lh=1.6, w=836),
                               text("Ref latim %s" % num, latim, size=12.5,
                                    family=DISPLAY, italic=True, color=V + "cinza",
                                    w=836)])])


def acao(label, icon_name, largura, destaque=False):
    return frame("Acao %s" % label, w=largura, h=42, layout="horizontal", gap=8,
                 items="center", justify="center",
                 bg=V + "vinho" if destaque else V + "marfim", rounded=999,
                 stroke=None if destaque else V + "linha",
                 children=[icon("Icone %s" % label, icon_name, size=15,
                                color="#FFFFFF" if destaque else V + "azul"),
                           text("Rotulo %s" % label, label, size=13, weight="500",
                                color="#FFFFFF" if destaque else V + "azul")])


def resultado():
    fundo = frame("Fundo", w=1440, h=700, layout="none", clip=True,
                  absolute=True, x=0, y=0,
                  children=[ellipse("Curva resultado", 1040, -260, 760, 620,
                                    "#B58A5008")])
    return frame(
        "Resultado — Desktop", x=2000, y=0, w=1440, bg=V + "marfim",
        clip=True, layout="vertical", gap=0,
        children=[
            fundo,
            header(),
                      frame("Voltar", padding=[22, 88, 0, 88], children=[
                          frame("Botao voltar", layout="horizontal", gap=8,
                                items="center",
                                children=[icon("Seta voltar", "arrow-left", size=16),
                                          text("Voltar rotulo", "Voltar à pesquisa",
                                               size=13, weight="500",
                                               color=DOURADO_TEXTO)])]),
                      frame("Corpo", padding=[24, 88, 0, 88], layout="horizontal",
                            gap=28, items="start",
                            children=[
                                frame("Documento", w=1010, layout="vertical",
                                      gap=0, bg=V + "branco", rounded=18,
                                      stroke="#EFE7D8",
                                      effect=shadow(20, 50, "#25334312"),
                                      padding=[48, 56, 48, 56],
                                      children=[
                                          frame("Kicker", layout="horizontal",
                                                gap=10, items="center",
                                                children=[
                                                    icon("Selo", "shield-check",
                                                         size=15),
                                                    text("Kicker texto",
                                                         "RESPOSTA FUNDAMENTADA",
                                                         size=12, weight="500",
                                                         color=DOURADO_TEXTO,
                                                         ls=1.8)]),
                                          text("Pergunta",
                                               "O que é o Batismo e por que é necessário?",
                                               size=38, family=DISPLAY, weight="500",
                                               color=V + "azul", lh=1.2, w=898),
                                          frame("Ornamento holder",
                                                padding=[22, 0, 22, 0],
                                                children=[ornamento(64, 12)]),
                                          text("Resposta",
                                               "O Batismo é o fundamento de toda a vida "
                                               "cristã, o pórtico da vida no Espírito e a "
                                               "porta que abre acesso a todos os outros "
                                               "sacramentos. Pelo Batismo somos libertados "
                                               "do pecado original e renascemos como "
                                               "filhos de Deus.",
                                               size=16.5, color="#33414F", lh=1.75,
                                               w=898),
                                          frame("Referencias", w=898,
                                                layout="vertical", gap=10,
                                                padding=[28, 0, 0, 0],
                                                children=[
                                                    text("Refs titulo",
                                                         "PARÁGRAFOS DO CATECISMO",
                                                         size=12, weight="500",
                                                         color="#5A5A60", ls=1.6),
                                                    referencia(
                                                        "1213",
                                                        "O Batismo é o fundamento de toda "
                                                        "a vida cristã, o pórtico da vida "
                                                        "no Espírito e a porta que abre "
                                                        "acesso a todos os outros sacramentos.",
                                                        "Catechismus Catholicae Ecclesiae, "
                                                        "§ 1213"),
                                                    referencia(
                                                        "1257",
                                                        "O Batismo é necessário para a "
                                                        "salvação para aqueles a quem o "
                                                        "Evangelho foi anunciado.",
                                                        "Catechismus Catholicae Ecclesiae, "
                                                        "§ 1257")]),
                                          frame("Acoes resultado",
                                                layout="horizontal", gap=12,
                                                padding=[32, 0, 0, 0],
                                                children=[
                                                    acao("Copiar", "copy", 118),
                                                    acao("Compartilhar", "share-2", 158),
                                                    acao("Favoritar", "heart", 138,
                                                         True)])]),
                                frame("Laterais", w=226, layout="vertical", gap=18,
                                      children=[
                                          citacao(226, 17),
                                          frame("Sugeridos", w=226, layout="vertical",
                                                gap=10, padding=[22, 22, 22, 22],
                                                bg=V + "branco", rounded=16,
                                                stroke=LINHA_SUAVE,
                                                children=[
                                                    text("Sugeridos titulo",
                                                         "TAMBÉM PERTINENTE", size=12,
                                                         weight="500",
                                                         color="#5A5A60", ls=1.5),
                                                    text("Sugerido 1",
                                                         "Sacramentos da iniciação",
                                                         size=14, family=DISPLAY,
                                                         color=V + "azul"),
                                                    text("Sugerido 2",
                                                         "Batismo de crianças",
                                                         size=14, family=DISPLAY,
                                                         color=V + "azul"),
                                                    text("Sugerido 3",
                                                         "Efeitos do Batismo",
                                                         size=14, family=DISPLAY,
                                                         color=V + "azul")])])]),
                      frame("Faixa aviso", padding=[34, 336, 34, 336], children=[
                          aviso(768)]),
                      footer(),
                  ])


def build():
    # O importador .pen do OpenPencil mantém uma única página, por isso as três
    # telas vivem lado a lado no mesmo canvas.
    doc = {
        "version": "2.26",
        "variables": VARIABLES,
        "children": [
            {"type": "page", "id": "page-catecismo", "name": "Catecismo",
             "children": [home_desktop(), home_mobile(), resultado()]},
        ],
    }
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "catecismo.pen")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print("escrito:", out)


if __name__ == "__main__":
    build()
