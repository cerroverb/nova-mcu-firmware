#!/bin/sh
# check.sh GROUP [NAME...]: runs the Nova checker on a group's ledger (all lines, or only the named functions).
set -eu
here=$(cd "$(dirname "$0")/.." && pwd)
g=$1; shift
cd "$here/src/$g"
cat "$here"/src/symbols.txt "$here"/src/*/symbols.txt | grep -v '^#' | grep . | sort -u > "$here/build/symbols-all.txt"
ledger=ledger.tsv
if [ $# -gt 0 ]; then
  ledger=.check-ledger.tsv
  for n in "$@"; do grep -P "\t$n\t" ledger.tsv; done > "$ledger"
fi
python3 -I "$here/tools/matchcheck.py" --ledger="$ledger" --symbols="$here/build/symbols-all.txt" --include="$here/src/include" --jobs=4
[ "$ledger" = ledger.tsv ] || rm -f "$ledger"
