#!/bin/sh
# Builds one edition in the right order: conditions, main book (it writes pages.json), quick notes, practice book.  Usage: ./quick.sh en
cd "$(dirname "$0")" && export NODE_PATH="${NODE_PATH:-$(npm root -g)}" && node consult/build.js $1 && node cond/build.js $1 && cd ../kit || exit 1
for b in "" -quick -practice; do echo "== $1$b"; node make.js ../lalkitab/$1$b; done
