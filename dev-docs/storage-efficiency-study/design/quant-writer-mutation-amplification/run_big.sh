#!/bin/sh
cd "$(dirname "$0")"
out=results/runs_big.jsonl
for rep in 1 2; do
  for args in "update 10000 300" "bulk 5000"; do
    for v in ov_base ov_patch; do
      line=$(./bench_$v.exe $args)
      echo "{\"variant\":\"$v\",\"rep\":$rep,\"args\":\"$args\",\"r\":$line}" >> $out
    done
  done
done
echo done
