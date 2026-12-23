#!/bin/bash
# Build the books: ./build.sh en en-quick en-practice hi hi-quick hi-practice. Writes the pages, runs every check of the kit, and prints the report.
# Build the full book before its quick notes, because the quick guide prints its lines and page numbers (en/pages.json).
export NODE_PATH=${NODE_PATH:-$(npm root -g)}; cd "$(dirname "$0")"
for b in "$@"; do node gen.js $b || exit 1
 r=$(cd ../kit && node make.js ../prashna/$b 2>&1); echo "$r" | cut -c1-${WIDTH:-300} | head -${LINES_MAX:-60}
done
