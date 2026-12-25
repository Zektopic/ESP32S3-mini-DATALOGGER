#!/bin/sh
# Makes, checks and pictures every case:  ./all.sh [board name ...]
cd "$(dirname "$0")" || exit 1
PY=${PY:-python3}; OUT=${OUT:-out}
[ $# -gt 0 ] || set -- $(ls boards | sed 's/\.json$//')
for b; do $PY case.py "boards/$b.json" "$OUT" & done; wait
echo '
b=$1; k=$2
case $k in
  pictures) xvfb-run -a $PY pictures.py "boards/$b.json" "$OUT" > /dev/null 2>&1 || echo "no pictures for $b";;
  *) $PY check.py "boards/$b.json" "$OUT" --only $k > "$OUT/$b/check-$k.txt" 2>&1;;
esac' > "$OUT/.job.sh"
export PY OUT       # four jobs at a time
for b; do for k in wire model fit pictures; do echo "$b $k"; done; done | xargs -P 4 -L 1 sh "$OUT/.job.sh"
rm "$OUT/.job.sh"
for b; do echo "== $b"; grep -hvE '^ok' "$OUT/$b"/check-*.txt; done
