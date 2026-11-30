#!/usr/bin/env bash
# Baixa os retratos de todos os papas do site do Vaticano (vatican.va).
# Uso: bash baixar_papas.sh [pasta_destino]
# Requer: curl, grep, sed, awk

set -u

BASE="https://www.vatican.va"
LISTA="$BASE/content/vatican/pt/holy-father.html"
DEST="${1:-papas}"
UA="Mozilla/5.0 (X11; Linux x86_64) baixar_papas.sh"
PAUSA=0.5   # segundos entre requisições, para não sobrecarregar o site

mkdir -p "$DEST"
LOG="$DEST/_falhas.txt"
MAPA="$DEST/_mapa.tsv"
: > "$LOG"
: > "$MAPA"

baixar() { curl -fsSL --retry 3 --retry-delay 2 -A "$UA" "$@"; }

# Normaliza uma URL: torna absoluta e troca espaços por %20
absoluta() {
  local u="$1"
  case "$u" in
    http*) ;;
    //*)   u="https:$u" ;;
    /*)    u="$BASE$u" ;;
    *)     u="$BASE/$u" ;;
  esac
  printf '%s\n' "${u// /%20}"
}

echo ">> Lendo a lista de papas: $LISTA"
HTML_LISTA="$(baixar "$LISTA")" || { echo "Erro ao baixar a lista." >&2; exit 1; }

# Links para a página de cada papa. Há dois formatos no site:
#   /content/vatican/pt/holy-father/<nome>.html   (ex.: francesco, papa-lino)
#   /content/<nome-latim>/pt.html                 (ex.: pius-ix, leo-xii)
mapfile -t PAGINAS < <(
  printf '%s' "$HTML_LISTA" \
  | grep -oE 'href="[^"]+"' | sed -E 's/^href="//; s/"$//' \
  | grep -E '(/holy-father/[^/"]+\.html|/content/[a-z0-9-]+/pt\.html)$' \
  | grep -vE '/content/vatican/pt\.html$' \
  | awk '!visto[$0]++'
)

TOTAL=${#PAGINAS[@]}
echo ">> $TOTAL páginas de papas encontradas"
[ "$TOTAL" -eq 0 ] && { echo "Nenhum link encontrado — o layout do site pode ter mudado." >&2; exit 1; }

OK=0; PULOU=0; FALHOU=0; i=0
for p in "${PAGINAS[@]}"; do
  i=$((i+1))
  url_pag="$(absoluta "$p")"
  html="$(baixar "$url_pag")" || { echo "[$i/$TOTAL] falha na página: $url_pag" | tee -a "$LOG"; FALHOU=$((FALHOU+1)); continue; }

  # O retrato fica em /content/dam/vatican/Holy Father/<arquivo>.png (com espaço no caminho)
  # Páginas novas (ex.: leo-xiv) não usam /content/dam; o retrato fica em
  # /etc/designs/.../images/<nome>.png — fallback para não perdê-las.
  img="$(printf '%s' "$html" \
        | grep -oE '(/content/dam/[^"]+|/etc/designs/[^"]+)\.(png|jpe?g|gif|webp)' \
        | grep -v 'logo' | head -n1)"

  if [ -z "$img" ]; then
    echo "[$i/$TOTAL] sem imagem: $url_pag" | tee -a "$LOG"; FALHOU=$((FALHOU+1)); continue
  fi

  url_img="$(absoluta "$img")"
  arquivo="$DEST/$(basename "$img" | tr ' ' '_')"
  printf '%s\t%s\n' "$p" "$arquivo" >> "$MAPA"

  if [ -s "$arquivo" ]; then
    echo "[$i/$TOTAL] já existe: $arquivo"; PULOU=$((PULOU+1)); continue
  fi

  if baixar -o "$arquivo" "$url_img"; then
    echo "[$i/$TOTAL] ok: $arquivo"; OK=$((OK+1))
  else
    rm -f "$arquivo"
    echo "[$i/$TOTAL] falha na imagem: $url_img" | tee -a "$LOG"; FALHOU=$((FALHOU+1))
  fi
  sleep "$PAUSA"
done

echo
echo ">> Concluído: $OK baixadas, $PULOU já existiam, $FALHOU falhas (veja $LOG)"
