#!/bin/sh
# grab.sh <dest>: wait up to 20 s for Gemini's download and move it
for i in $(seq 1 20); do
  f=$(ls -t ~/Downloads/Gemini_Generated_Image*.* 2>/dev/null | head -1)
  [ -n "$f" ] && { mv "$f" "$1"; echo "moved $1"; exit 0; }
  sleep 1
done
echo "none yet"; exit 1
