#!/bin/bash
# build.sh en | hi | en-quick | hi-quick | en-practice | hi-practice   [chapters name]     KIT=<folder of the course kit> if it is not ../kit
cd "$(dirname "$0")"; export NODE_PATH=${NODE_PATH:-$(npm root -g)}; K=${KIT:-../kit}   # while the kit of this branch is older, point KIT to the newest copy
node src/numbers.js; node src/compounds.js; cp book.css $1/book.css
node $K/make.js "$@"
