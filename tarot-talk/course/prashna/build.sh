#!/bin/bash
# Build the books: ./build.sh en en-quick en-practice hi hi-quick hi-practice. Writes the pages, runs every check of the kit, and prints the report.
# Build the full book before its quick notes, because the quick notes print its page numbers.
export NODE_PATH=${NODE_PATH:-$(npm root -g)}; cd "$(dirname "$0")"
for b in "$@"; do node gen.js $b || exit 1
 r=$(cd ../kit && node make.js ../prashna/$b 2>&1); echo "$r" | cut -c1-${WIDTH:-300} | head -${LINES_MAX:-60}
 case $b in en|hi) echo "$r" | sed -n 's/.*chapters start //p' | head -1 | node -e 'const s=require("fs").readFileSync(0,"utf8"),o={};for(const m of s.matchAll(/(\d+):(\d+)/g))o[m[1]]=+m[2];require("fs").writeFileSync(process.argv[1],JSON.stringify(o)+"\n")' pages-$b.json;; esac
done
