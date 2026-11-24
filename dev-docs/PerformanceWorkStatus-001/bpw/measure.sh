#!/bin/bash
# Alternate baseline and changed builds so drift and background load affect both equally.
S="$(cd "$(dirname "$0")" && pwd)"; cd "$S"; out="$S/results.jsonl"; : > "$out"
run() { PYTHONIOENCODING=utf-8 python run_lens.py "$(cygpath -m "$S/pkg/$1")" "$1" "$2" 20 >> "$out" 2>>"$S/measure.err"; }
for r in 1 2 3 4 5; do for v in base-rel new-rel; do run $v 4194304; run $v 65536; done; done
for r in 1 2 3; do for v in base-dbg new-dbg; do run $v 4194304; done; done
echo MEASURE_DONE
