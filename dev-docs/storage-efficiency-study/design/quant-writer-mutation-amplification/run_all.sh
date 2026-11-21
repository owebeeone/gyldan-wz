#!/bin/sh
# Runs both builds alternately; JSON lines into results/runs.jsonl
cd "$(dirname "$0")"
out=results/runs.jsonl
for rep in 1 2; do
  for args in "update 1 300" "update 100 300" "update 1000 300" "bulk 100" "bulk 500" "bulk 2000"; do
    for v in ov_base ov_patch; do
      line=$(./bench_$v.exe $args)
      echo "{\"variant\":\"$v\",\"rep\":$rep,\"args\":\"$args\",\"r\":$line}" >> $out
    done
  done
done
echo done
