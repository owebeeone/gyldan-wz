#!/bin/sh
# Production assembly (mapped segment files + journal), both builds alternating.
cd "$(dirname "$0")"
out=results/runs_native.jsonl
for rep in 1 2; do
  for args in "update 1 200" "update 100 200" "update 1000 200" "bulk 100" "bulk 500" "bulk 2000"; do
    for v in ov_base ov_patch; do
      line=$(./benchn_$v.exe $args)
      echo "{\"variant\":\"$v\",\"rep\":$rep,\"args\":\"$args\",\"r\":$line}" >> $out
    done
  done
done
for v in ov_base ov_patch; do
  line=$(./benchn_$v.exe update 10000 200)
  echo "{\"variant\":\"$v\",\"rep\":1,\"args\":\"update 10000 200\",\"r\":$line}" >> $out
done
rm -rf dbs/*
echo native-done
