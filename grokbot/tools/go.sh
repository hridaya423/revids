#!/bin/bash
# go.sh "scripts" "frames batch1" "frames batch2" : regenerate, render two batches at once, compare
for s in $1; do tools/py tools/$s.py || exit 1; done
tools/py tools/pack.py >/dev/null && tools/py tools/mkindex.py >/dev/null
for b in "${@:2}"; do node tools/shot.mjs ref/m $b 2>&1 | grep -v "attribute transform" & done; wait
F=""; for b in "${@:2}"; do for r in $b; do F="$F $(python3 -c "
import sys
r='$r'
if '-' in r:
  a,b=r.split('-');s=1
  if ':' in b: b,s=b.split(':')
  print(*range(int(a),int(b)+1,int(s)))
else: print(r)")"; done; done
tools/py tools/cmp.py ref/z/a.png ${W:-480} $F
