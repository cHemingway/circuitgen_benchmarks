#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p ../output
node_modules/.bin/tsx board.tsx
python extract.py >padcheck.txt
g++ -std=c++17 -O3 route.cpp -o route
./route <layout.txt >paths.new
mv paths.new paths
python copper.py
python fab.py
python verify.py
python prints.py
python placement.py
