#!/bin/bash
# fill_frames.sh <shot>: a slow shot rendered on every second frame; motion-interpolate the ones between.
d=build/seq/$1; t=$(mktemp -d); mkdir $t/o; n=0
for f in $(ls $d/[0-9]*.jpg | awk -F/ '{k=$NF; sub(".jpg","",k); if (k%2==1) print}'); do n=$((n+1)); cp $f $t/$(printf %04d $n).jpg; done
ffmpeg -v error -y -framerate 12 -i $t/%04d.jpg -vf minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=none -q:v 2 $t/o/%04d.jpg
for k in $(seq 1 $((n-1))); do e=$(printf %04d $((2*k))); [ -f $d/$e.jpg ] || cp $t/o/$e.jpg $d/$e.jpg; done; echo "$1: $n rendered, $(ls $d/[0-9]*.jpg | wc -l) frames"
