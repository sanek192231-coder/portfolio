#!/bin/bash
# pinfetch.sh <outdir> <id...> : download pin pages + their og:image thumbnails
out=$1; shift; UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
one() { id=$1; [ -s "$out/$id.jpg" ] && return; curl -sS -m 40 -L -A "$UA" -o "$out/$id.html" "https://www.pinterest.com/pin/$id/" 2>/dev/null
  u=$(grep -o '<meta content="[^"]*"[^>]*property="og:image"' "$out/$id.html" | head -1 | sed 's/<meta content="\([^"]*\)".*/\1/'); [ -n "$u" ] && curl -sS -m 40 -o "$out/$id.jpg" "$u" 2>/dev/null
  t=$(grep -o '<meta content="[^"]*"[^>]*property="og:title"' "$out/$id.html" | head -1 | sed 's/<meta content="\([^"]*\)".*/\1/' | cut -c1-70); echo "$id $t" >> "$out/titles.txt"; rm -f "$out/$id.html"; }
export -f one; export out UA; printf '%s\n' "$@" | xargs -P 6 -I{} bash -c 'one {}'
