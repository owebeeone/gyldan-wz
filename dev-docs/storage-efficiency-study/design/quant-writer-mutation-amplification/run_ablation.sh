#!/bin/sh
# Heap provider, four builds interleaved, three repetitions.
cd "$(dirname "$0")"
out=results/runs_ablation.jsonl
for rep in 1 2 3; do
  for args in "update 1 300" "update 1000 300" "bulk 2000"; do
    for v in ov_base ov_bonly ov_ronly ov_patch; do
      line=$(./bench_$v.exe $args)
      echo "{\"variant\":\"$v\",\"rep\":$rep,\"args\":\"$args\",\"r\":$line}" >> $out
    done
  done
done
echo ablation-done
