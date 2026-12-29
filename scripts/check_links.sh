#!/usr/bin/env bash
# Verifica cada URL "web" de candidates.tsv con una sola petición (pausa entre peticiones).
# Salida: url<TAB>codigo_final<TAB>url_final
IN="${1:-candidates.tsv}"; OUT="${2:-checked.tsv}"
: > "$OUT"
grep -v '^#' "$IN" | awk -F'\t' '$6=="web"{print $3}' | sort -u | while read -r u; do
  r=$(curl -s -L -o /dev/null -m 20 --max-redirs 5 -A "curl/8.0 (ticos-awesome-list link check)" -w '%{http_code}\t%{url_effective}' "$u" 2>/dev/null || printf '000\t-')
  printf '%s\t%s\n' "$u" "$r" >> "$OUT"
  sleep 1.5
done
