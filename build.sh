#!/bin/bash
export PATH=/Library/TeX/texbin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin
cd "$(dirname "$0")" || exit 1
LOG=build_run.log
rm -f build_run.status
{
  echo "=== build start $(date) ==="
  echo "pwd=$(pwd)"
  which xelatex latexmk bibtex
  xelatex --version | head -1
  echo "=== latexmk -g ==="
} > "$LOG" 2>&1
latexmk -g >> "$LOG" 2>&1
st=$?
echo "$st" > build_run.status
echo "=== build end $(date) rc=$st ===" >> "$LOG"
exit "$st"
