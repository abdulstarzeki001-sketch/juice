#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
umask 077
cc -g -O0 -Wall -Wextra -o reverse-lab/training-debug reverse-lab/sample.c
cc -O2 -s -Wall -Wextra -o reverse-lab/training-stripped reverse-lab/sample.c
if command -v x86_64-w64-mingw32-gcc >/dev/null; then
  mkdir -p v8-analysis
  x86_64-w64-mingw32-gcc -O2 -Wall -Wextra reverse-lab/sample.c -o v8-analysis/training-windows.exe
fi
printf 'Built local benign training samples. Historical fixture hashes describe the original build.\n'
