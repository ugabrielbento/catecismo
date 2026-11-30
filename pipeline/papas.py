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
                "inicio": inicio,
                "fim": fim,
                "nascimento": nascimento,
                "local": local,
                "seculo": seculo,
                "img": f"assets/papas/{arquivo}" if arquivo else "",
                "url": "https://www.vatican.va" + caminho,
            }
        )

    numeros = [p["n"] for p in papas]
    if numeros != list(range(1, len(papas) + 1)):
        print("numeração dos papas com buraco ou fora de ordem", file=sys.stderr)
        return 1
    if sem_retrato:
        print("sem retrato no mapa (rode baixar_papas.sh):", file=sys.stderr)
        for item in sem_retrato:
            print("  " + item, file=sys.stderr)
        return 1

    SAIDA.write_text(json.dumps(papas, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{SAIDA}: {len(papas)} papas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
