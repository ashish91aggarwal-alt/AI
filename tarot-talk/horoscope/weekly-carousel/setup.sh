#!/usr/bin/env bash
# One-time (and per fresh session) setup for the TT weekly horoscope kit. Run from the kit folder: bash setup.sh
set -e
cd "$(dirname "$0")"
pip install --break-system-packages -q pyswisseph playwright pillow
if ! command -v google-chrome >/dev/null && [ ! -x /usr/bin/google-chrome ]; then python3 -m playwright install chromium; fi
mkdir -p npm_fonts renderer/fonts && cd npm_fonts
[ -f package.json ] || echo "{\"name\":\"tt-fonts\",\"version\":\"1.0.0\"}" > package.json
npm i -s @fontsource/cinzel @fontsource/tiro-devanagari-hindi @fontsource/mukta @fontsource/noto-sans-symbols @fontsource/poppins >/dev/null 2>&1
F=node_modules/@fontsource; D=../renderer/fonts
cp $F/cinzel/files/cinzel-latin-{600,700}-normal.woff2 $D/
cp $F/tiro-devanagari-hindi/files/tiro-devanagari-hindi-{devanagari,latin}-400-normal.woff2 $D/
cp $F/mukta/files/mukta-{devanagari,latin}-{500,600,700}-normal.woff2 $D/
cp $F/noto-sans-symbols/files/noto-sans-symbols-symbols-600-normal.woff2 $D/
cp $F/poppins/files/poppins-latin-{400,500,700}-normal.woff2 $D/
cd .. && ls renderer/fonts | wc -l | xargs echo "fonts installed:"
echo "setup ok"
