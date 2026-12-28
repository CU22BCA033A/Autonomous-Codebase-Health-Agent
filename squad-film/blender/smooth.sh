#!/bin/bash
# Slow camera moves are rendered on every second frame, then motion-interpolated to 24 fps. usage: smooth.sh <name>
cd "$(dirname "$0")/../build/seq/$1" && [ -z "$(ls 0002.jpg 2>/dev/null)" ] && mkdir -p i && ffmpeg -v error -y -framerate 12 -pattern_type glob -i '0*.jpg' -vf "minterpolate=fps=24:mi_mode=mci" -q:v 2 -start_number 1 i/%04d.jpg && n=$(ls i | wc -l) && for k in $(seq $((n+1)) 121); do cp i/$(printf %04d $n).jpg i/$(printf %04d $k).jpg; done && mv -f i/*.jpg . && rmdir i
