#!/bin/bash
# build.sh en | en-guide | en-practice | hi | hi-guide | hi-practice   [chapters name]     KIT=<folder of the course kit> if it is not ../kit
# en is written from the short source in src/text. The main book is built before its guide, because the guide reads its page numbers.
cd "$(dirname "$0")"; export NODE_PATH=${NODE_PATH:-$(npm root -g)}; K=${KIT:-../kit}
[ "$1" = en ] && python3 src/write.py
cp book.css $1/book.css
node $K/make.js "$@"
