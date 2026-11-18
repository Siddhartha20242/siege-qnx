#!/bin/sh
# A no-QNX sanity check of the C programs: clang -fsyntax-only against stand-in QNX headers (tools/qnx-stubs).
# It catches typos, scope errors and bad types in code you cannot build right now. It is NOT a build: the stubs are
# loose, and clang on a Mac lacks some POSIX calls, so a few unrelated errors are expected in other files.
#   tools/syntax_check.sh              checks detector.c and controller.c
#   tools/syntax_check.sh attacker     checks one file
cd "$(dirname "$0")/.." || exit 1
FILES=${*:-"detector controller"}
rc=0
for f in $FILES; do
    out=$(clang -fsyntax-only -Wall -Wextra -Itools/qnx-stubs -Ipipeline "pipeline/$f.c" 2>&1 | grep -E "error|warning")
    if [ -n "$out" ]; then echo "== $f"; echo "$out"; rc=1; else echo "ok  $f"; fi
done
exit $rc
