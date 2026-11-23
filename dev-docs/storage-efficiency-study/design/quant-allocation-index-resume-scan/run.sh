#!/bin/sh
# Alternates base (bench0) and resume (bench1) on the production native assembly.
cd "$(dirname "$0")"
out=results/runs.jsonl
for rep in 1 2; do
  for args in "update 1 200 50 3" "update 100 200 50 3" "update 1000 200 50 3" "update 10000 200 50 3" "bulk 100" "bulk 1000" "bulk 2000"; do
    for v in 0 1; do
      ./bench$v.exe $args >> $out 2>> results/runs.err
      echo "rep=$rep v=$v args=$args exit=$?" >> results/runs.log
    done
  done
done
echo done >> results/runs.log
