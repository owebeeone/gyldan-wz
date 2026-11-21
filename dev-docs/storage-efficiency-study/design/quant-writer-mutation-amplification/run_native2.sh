#!/bin/sh
# Repetitions 2-3 of the production-assembly runs; the database folder is removed by the
# shell first (reusing a folder made the exe exit 127 without output).
cd "$(dirname "$0")"
out=results/runs_native.jsonl
# rep-1 lines came from the build without alloc_ms; keep them, new reps carry alloc_ms
grep -v '"r":}' $out > $out.tmp && mv $out.tmp $out
for rep in 2 3; do
  for args in "update 1 200" "update 100 200" "update 1000 200" "bulk 100" "bulk 500" "bulk 2000"; do
    for v in ov_base ov_patch; do
      set -- $args
      rm -rf "dbs/${1}_${2}_$v"
      line=$(./benchn_$v.exe $args)
      echo "{\"variant\":\"$v\",\"rep\":$rep,\"args\":\"$args\",\"r\":$line}" >> $out
    done
  done
done
for rep in 2 3; do
  for v in ov_base ov_patch; do
    rm -rf "dbs/update_10000_$v"
    line=$(./benchn_$v.exe update 10000 200)
    echo "{\"variant\":\"$v\",\"rep\":$rep,\"args\":\"update 10000 200\",\"r\":$line}" >> $out
  done
done
rm -rf dbs/*
echo native2-done
