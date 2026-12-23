#!/bin/sh
# Writes the page numbers of the full book (en or hi) for the quick notes: en/pages.json, chapter -> first page.  Usage: ./quick.sh en
cd "$(dirname "$0")/../kit" && export NODE_PATH="${NODE_PATH:-$(npm root -g)}" && node make.js ../lalkitab/$1 | node -e '
const t=require("fs").readFileSync(0,"utf8"),m=t.match(/chapters start (.*)/)[1];
require("fs").writeFileSync("../lalkitab/'$1'/pages.json",JSON.stringify(Object.fromEntries(m.trim().split(" ").map(x=>x.split(":").map(Number)))));console.log(t.match(/pages \d+/)[0],/-draft|STYLE/.test(t)?t:"")'
