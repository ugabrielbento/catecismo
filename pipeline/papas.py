"""Gera site/data/papas.json a partir da lista de papas do Vaticano.

A lista (uma tabela HTML com 267 linhas) dá nome, pontificado, nome de
nascimento, naturalidade e século. O retrato de cada papa é descoberto pelo
baixar_papas.sh, que grava href -> arquivo em site/assets/papas/_mapa.tsv.

    uv run --with requests python pipeline/papas.py
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

import requests

LISTA = "https://www.vatican.va/content/vatican/pt/holy-father.html"
CACHE = Path("pipeline/cache/holy-father.html")
PASTA = Path("site/assets/papas")
MAPA = PASTA / "_mapa.tsv"
SAIDA = Path("site/data/papas.json")
UA = {"User-Agent": "Mozilla/5.0 (estudo academico; papas.py)"}


def baixar_lista() -> str:
    if CACHE.exists():
        return CACHE.read_text(encoding="utf-8")
    resposta = requests.get(LISTA, headers=UA, timeout=30)
    resposta.raise_for_status()
    texto = resposta.content.decode("utf-8")
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(texto, encoding="utf-8")
    return texto


def celulas(linha: str) -> list[str]:
    # A célula do nome traz <a href ...>Nome</a>; sem limpar, o JSON guarda a tag
    # e o site a exibe como texto.
    limpas = []
    for celula in re.findall(r"<td>(.*?)</td>", linha, re.S):
        texto = html.unescape(re.sub(r"<[^>]+>", " ", celula))
        limpas.append(re.sub(r"\s+", " ", texto.replace("\xa0", " ")).strip())
    return limpas


MESES = {
    "I": "janeiro", "II": "fevereiro", "III": "março", "IV": "abril",
    "V": "maio", "VI": "junho", "VII": "julho", "VIII": "agosto",
    "IX": "setembro", "X": "outubro", "XI": "novembro", "XII": "dezembro",
}
ROMANO = re.compile(r"\b(XII|XI|VIII|VII|III|IX|IV|VI|II|V|X|I)\b")
NUMERO = re.compile(r"(?<!\d)\d{1,4}(?!\d)")

# A lista do Vaticano traz só a cidade (ou o gentílico, ou uma região histórica).
# Este mapa é a única fonte do país; `pais_do_local` aborta se sobrar algum.
# Onde o lugar histórico não corresponde a um país atual, o valor é a região
# (ex.: "África do Norte"), e não um país inventado.
PAISES = {
    # gentílicos e regiões da Itália
    "Romano": "Itália", "romano": "Itália", "Veneziano": "Itália",
    "Florentino": "Itália", "Bolonha": "Itália", "Bolognese": "Itália",
    "Siciliano": "Itália", "Milanês": "Itália", "Sardo": "Itália",
    "Genovês": "Itália", "Lucchese": "Itália", "Tuscia": "Itália",
    "Campânia": "Itália", "Sannio": "Itália", "Sabina": "Itália",
    "Molise": "Itália", "Territorio Marsi": "Itália",
    # cidades italianas
    "Aquileia": "Itália", "Fondi": "Itália", "Luni": "Itália",
    "Albano": "Itália", "Frosinone": "Itália", "Todi": "Itália",
    "Pavia": "Itália", "Gaeta": "Itália", "Città di Castello": "Itália",
    "Pisa": "Itália", "Placência": "Itália", "Treviso": "Itália",
    "Sulmona": "Itália", "Genazzano": "Itália", "Sarzana": "Itália",
    "Montefano": "Itália", "Somma Lombarda": "Itália", "Fano": "Itália",
    "Pistoia": "Itália", "Como": "Itália", "Spinazzola": "Itália",
    "Urbino": "Itália", "Poli": "Itália", "Gravina": "Itália",
    "Sant'Arcangelo di Romagna": "Itália", "Cingoli": "Itália",
    "Beluno": "Itália", "Senigallia": "Itália", "Carpineto Romano": "Itália",
    "Sena": "Itália", "Anagni": "Itália", "Benevento": "Itália",
    "Cesena": "Itália", "Tivoli": "Itália", "Napoli": "Itália",
    "Nápoles": "Itália", "Blera na Tuscia": "Itália",
    "Condes de Tuscolo": "Itália", "Bleda ou Galeata": "Itália",
    "Bosco (Alexandria, Itália)": "Itália", "Segni (Roma)": "Itália",
    "Gallese (Viterbo)": "Itália", "Galese (Viterbo)": "Itália",
    "Ardea (Roma)": "Itália", "Tossignano (Ímola)": "Itália",
    "Fiagnano (Ímola)": "Itália", "Baggio (Milão)": "Itália",
    "Gavignano (Roma)": "Itália", "Lavagna (Gênova)": "Itália",
    "Ienne (Roma)": "Itália", "Lisciano (Ascoli Piceno)": "Itália",
    "Grottammare (Ascoli Piceno)": "Itália",
    "Corsignano (Sena)": "Itália", "Celle (Savona)": "Itália",
    "Albisola (Savona)": "Itália", "Canino (Viterbo)": "Itália",
    "Capriglia (Avellino)": "Itália",
    "Monticelli di Genga (Fabriano)": "Itália", "Riese (Treviso)": "Itália",
    "Désio (Milão)": "Itália", "Sotto il Monte (Bergamo)": "Itália",
    "Concesio (Brescia)": "Itália", "Forno di Canale (Beluno)": "Itália",
    # resto da Europa
    "Grego": "Grécia", "Nicópolis (Epiro)": "Grécia",
    "Sírio": "Síria", "Emesa (Síria)": "Síria",
    "Dalmácia": "Croácia", "Saxônia": "Alemanha", "Svevo": "Alemanha",
    "Marktl am Inn (Baviera)": "Alemanha", "Tirol": "Áustria",
    "Alsaciano": "França", "Francês": "França", "Borgonha": "França",
    "Aquitânia": "França", "Savoia": "França",
    "Châtillon-sur-Marne": "França", "Troyes": "França",
    "Saint-Gilles (França)": "França", "Villandraut (Gironda)": "França",
    "Cahors": "França", "Saverdun (França)": "França",
    "Maumont (Limousin)": "França", "Monts (Limousin)": "França",
    "Grizac (França)": "França",
    "Rosiers d'Egletons (Limousin)": "França",
    "Utrecht": "Países Baixos", "Lisboa": "Portugal",
    "Abbot's Lagnley (Hertfordshire)": "Reino Unido",
    "Wadowice (Cracóvia)": "Polônia",
    "Torre del Canals, Játiva (Valência)": "Espanha",
    "Játiva (Valência)": "Espanha",
    # fora da Europa
    "Betsaida na Galilea": "Israel", "Jerusalém": "Israel",
    "Buenos Aires (Argentina)": "Argentina", "Chicago": "Estados Unidos",
    # sem país determinável
    "Africano": "África do Norte",
    "pátria desconhecida": "",
}


def pais_do_local(local: str) -> str:
    if not local:
        return ""
    if local not in PAISES:
        raise KeyError(f"naturalidade sem país no mapa: {local!r}")
    return PAISES[local]


def cidade_do_local(local: str, pais: str) -> str:
    """Tira o país do fim quando ele já vem entre parênteses no texto do Vaticano.

    'Buenos Aires (Argentina)' -> 'Buenos Aires'; 'Wadowice (Cracóvia)' fica
    inteiro, porque o parêntese é a região, não o país.
    """
    if not local or not pais:
        return local
    achado = re.search(r"\(([^()]*)\)\s*$", local)
    if achado and pais.lower() in achado.group(1).lower():
        return local[: achado.start()].strip()
    return local


def periodo(raw: str) -> str:
    """Texto de data do Vaticano ('22.IX, 1,8.X.1503') -> 'setembro–outubro de 1503'.

    O numeral romano da lista é sempre o mês (577 tokens medidos, todos I..XII),
    e o dia é descartado: o leitor quer o período, não as datas exatas de eleição.
    """
    s = re.sub(r"^[.\s]+", "", (raw or "").strip())
    if not s:
        return ""
    if not ROMANO.search(s):
        return " ou ".join(dict.fromkeys(NUMERO.findall(s)))  # só anos

    blocos, sep, atual = [], None, ""
    for pedaco in re.split(r"(,|\bou\b|\bo\b)", s):
        t = pedaco.strip()
        if t in (",", "ou", "o"):
            if atual.strip():
                blocos.append((atual.strip(), sep))
            sep, atual = t, ""
        else:
            atual += pedaco
    if atual.strip():
        blocos.append((atual.strip(), sep))

    itens: list[list] = []
    for bloco, separador in blocos:
        meses = list(dict.fromkeys(MESES[m] for m in ROMANO.findall(bloco)))
        if meses:
            corte = ROMANO.search(bloco).start()
            antes = [n for n in NUMERO.findall(bloco[:corte]) if int(n) <= 31]
            depois = [n for n in NUMERO.findall(bloco[corte:]) if int(n) <= 31 or n not in antes]
            ano = next((n for n in reversed(depois) if int(n) > 31 or len(n) == 4), None)
            for mes in meses:
                itens.append([mes, ano, separador])
        else:
            grandes = [n for n in NUMERO.findall(bloco) if int(n) > 31 or len(n) == 4]
            if grandes:
                itens.append([None, grandes[-1], separador])
    if not itens:
        return s

    for i, item in enumerate(itens):  # 'julho de 964 ou 965': ano sem mês herda o mês
        if item[0] is None and i and itens[i - 1][0]:
            item[0] = itens[i - 1][0]
    for i in range(len(itens) - 1, -1, -1):  # ano à direita vale para a esquerda
        if itens[i][1] is None:
            itens[i][1] = next((j[1] for j in itens[i + 1:] if j[1]), None)

    frases, grupo = [], []

    def fechar(g: list) -> None:
        if not g:
            return
        corpo = g[0][0]
        for item in g[1:]:
            corpo += (" ou " if item[2] in ("ou", "o") else "–") + item[0]
        anos = {item[1] for item in g if item[1]}
        frases.append(f"{corpo} de {anos.pop()}" if len(anos) == 1 else corpo)

    for item in itens:
        if grupo and item[1] and grupo[-1][1] and item[1] != grupo[-1][1]:
            fechar(grupo)
            grupo = []
        grupo.append(item)
    fechar(grupo)
    return ", ".join(frases)


def ler_mapa() -> dict[str, str]:
    mapa: dict[str, str] = {}
    for linha in MAPA.read_text(encoding="utf-8").splitlines():
        if not linha.strip():
            continue
        href, arquivo = linha.split("\t")
        mapa[href] = Path(arquivo).name
    return mapa


def main() -> int:
    pagina = baixar_lista()
    tabela = pagina[pagina.index('<table id="holy-father"') :]
    tabela = tabela[: tabela.index("</table>")]
    linhas = re.findall(r"<tr>(.*?)</tr>", tabela, re.S)[1:]

    mapa = ler_mapa()
    papas: list[dict] = []
    sem_retrato: list[str] = []

    for linha in linhas:
        c = celulas(linha)
        if len(c) != 7:
            print(f"linha inesperada ({len(c)} células): {c}", file=sys.stderr)
            return 1
        ordem, nome, inicio, fim, nascimento, local, seculo = c
        href = re.search(r'href="([^"]+)"', linha)
        caminho = href.group(1) if href else ""
        arquivo = mapa.get(caminho, "")
        if not arquivo:
            sem_retrato.append(f"{ordem} {nome}")
        papas.append(
            {
                "n": int(ordem),
                "nome": nome,
                "inicio": periodo(inicio),
                "fim": periodo(fim),
                "inicio_original": inicio,
                "fim_original": fim,
                "nascimento": nascimento,
                "local": local,
                "pais": pais_do_local(local),
                "cidade": cidade_do_local(local, pais_do_local(local)),
                "seculo": seculo,
                "img": f"assets/papas/{arquivo}" if arquivo else "",
                "url": "https://www.vatican.va" + caminho,
            }
        )

    numeros = [p["n"] for p in papas]
    if numeros != list(range(1, len(papas) + 1)):
        print("numeração dos papas com buraco ou fora de ordem", file=sys.stderr)
        return 1
    sem_retrato = [p for p in papas if not p["img"]]
    if sem_retrato:
        print("sem retrato no mapa (rode baixar_papas.sh):", file=sys.stderr)
        for p in sem_retrato:
            print(f"  {p['n']} {p['nome']}", file=sys.stderr)
        return 1
    # Nenhuma naturalidade pode ficar sem país: o mapa é fechado, não heurístico.
    sem_pais = [p["n"] for p in papas if "pais" not in p]
    if sem_pais:
        print(f"naturalidade sem país em {sem_pais}: ajuste PAISES", file=sys.stderr)
        return 1
    # Nenhuma data pode voltar com numeral romano: o site mostra isso ao leitor.
    sobrou = [p["n"] for p in papas if ROMANO.search(p["inicio"] + " " + p["fim"])]
    if sobrou:
        print(f"datas com numeral romano em {sobrou}: ajuste periodo()", file=sys.stderr)
        return 1
    perdeu_ano = [
        p["n"] for p in papas
        if set(re.findall(r"\d{3,4}", p["inicio_original"])) - set(re.findall(r"\d{3,4}", p["inicio"]))
        or set(re.findall(r"\d{3,4}", p["fim_original"])) - set(re.findall(r"\d{3,4}", p["fim"]))
    ]
    if perdeu_ano:
        print(f"datas que perderam o ano em {perdeu_ano}: ajuste periodo()", file=sys.stderr)
        return 1

    SAIDA.write_text(json.dumps(papas, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{SAIDA}: {len(papas)} papas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
