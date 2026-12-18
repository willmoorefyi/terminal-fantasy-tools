#!/bin/sh
# cgrab.sh <dest>: move the newest png downloaded in the last 2 min
for i in $(seq 1 20); do
  f=$(find ~/Downloads -maxdepth 1 -name '*.png' -mmin -2 -print0 | xargs -0 ls -t 2>/dev/null | head -1)
  [ -n "$f" ] && { mv "$f" "$1"; echo "moved $f -> $1"; exit 0; }
  sleep 1
done; echo none; exit 1
