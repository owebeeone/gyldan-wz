#!/bin/sh
# Long history: one instance, 4000 one-property commits, 250-commit windows (segment growth).
cd "$(dirname "$0")"
for v in 0 1; do
  ./bench$v.exe update 1 4000 250 3 >> results/hist.jsonl 2>> results/hist.err
  echo "v=$v exit=$?" >> results/hist.log
done
echo done >> results/hist.log
