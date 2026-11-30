# Catecismo — tire suas dúvidas

Site estático de busca nos parágrafos do *Catecismo da Igreja Católica* (edição típica latina,
[vatican.va](https://www.vatican.va/archive/catechism_lt/index_lt.htm)), com tradução de estudo em PT-BR.

## Pipeline (Python via uv)

```powershell
uv run --with requests --with beautifulsoup4 python pipeline/fetch.py   # baixa as 109 páginas para pipeline/cache
uv run --with requests --with beautifulsoup4 python pipeline/parse.py   # gera pipeline/ccc_latin.json (2.865 parágrafos)
uv run --with requests python pipeline/translate.py                     # traduz (cache em pipeline/translations.json) -> site/data/ccc.json
```

`parse.py` falha se a numeração 1–2865 tiver buracos. `translate.py` retoma de onde parou.

### Referências bíblicas

`pipeline/refs.py` lê o texto e as notas de rodapé e grava `site/data/refs.json`
(`{ "2357": [{"texto":"Gn 19,1-29","url":"..."}] }`). Cada referência vira link para a
Bíblia Ave Maria (católica), ao lado do link do Vaticano.

O Catecismo escreve as citações de forma irregular (`Mt 28,19`, `1 Cor 15, 28`, `Atos 10:38`,
`Io 1,23`, `Iob 1,5`) e parte delas só existe em rodapé, por isso o script junta as duas fontes.
Ele usa a contagem de capítulos para desfazer ambiguidades (`Jó 42` não é João) e falha se a
extração vier suspeita:

```powershell
uv run python pipeline/refs.py
```

### Temas e sinônimos

`site/data/temas.json` associa palavras populares, gírias e erros de digitação a um tema e aos
parágrafos oficiais. Para adicionar um tema:

```json
{ "tema": "Nome do tema", "palavras": ["palavra", "gíria", "expressão popular"], "paragrafos": [1234, 1235] }
```

Nada mais precisa mudar — o site lê o arquivo no carregamento. Depois de editar, valide:

```powershell
uv run python pipeline/check_temas.py   # falha se algum parágrafo citado não existir
```

O reconhecimento ignora maiúsculas e acentos, trata singular/plural, aceita erros de digitação
(1 letra até 9 caracteres, 2 acima disso) e expressões de várias palavras.

### Papas

`site/papas.html` lista os 267 papas num JSON gerado pela lista do Vaticano. Os
retratos ficam em `site/assets/papas/` e o mapa `página -> arquivo`
(`site/assets/papas/_mapa.tsv`) é gravado pelo baixador:

```powershell
bash pipeline/baixar_papas.sh site/assets/papas   # retratos + _mapa.tsv (pula os que já existem)
uv run --with requests python pipeline/papas.py   # -> site/data/papas.json
```

O baixador cobre os dois formatos de página do Vaticano (`/content/dam/...` e,
para os papas recentes, `/etc/designs/.../images/`).

## Site

```powershell
uv run python -m http.server 8000 --directory site
```

Abra http://localhost:8000. Busca local no navegador (MiniSearch via CDN), sem backend.

Deploy: Cloudflare Pages (ou GitHub Pages) apontando para a pasta `site/`, sem build.

## Avisos

- O texto latino é © Libreria Editrice Vaticana — citado com link para a fonte, sem fins comerciais.
- A tradução PT-BR é automática e **não oficial**; o texto normativo é o latino, exibido em cada resultado.

## Limitações conhecidas

- A busca dos "outros parágrafos" é por palavras (BM25), não semântica: uma pergunta como
  "não tem nada a ver" ainda devolve parágrafos casados por palavra solta. O tema reconhecido
  aparece primeiro e correto; resolver o resto exige embeddings (fase 2).
- Só existem 21 temas com sinônimos. Palavras fora deles caem na busca por texto puro.
- O reconhecimento de erro de digitação é por distância de edição, não por som (fonético).
- Os links da Bíblia abrem o **capítulo** (o site da Ave Maria não tem âncora por versículo);
  o versículo exato aparece escrito no link.
- A tradução automática erra termos teológicos ocasionais; o latim fica sempre à vista.
- `pipeline/cache/` e `pipeline/translations.json` são artefatos de build e podem ser apagados.
