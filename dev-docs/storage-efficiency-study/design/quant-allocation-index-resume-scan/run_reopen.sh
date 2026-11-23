#!/bin/sh
# Close + reopen in-process after a workload; cold reader reads and first commits.
cd "$(dirname "$0")"
for args in "update 1000 20 0 0 300" "update 10000 20 0 0 300"; do
  for v in 0 1; do
    ./reopen$v.exe $args >> results/reopen.jsonl 2>> results/reopen.err
    echo "v=$v args=$args exit=$?" >> results/reopen.log
  done
done
echo done >> results/reopen.log
