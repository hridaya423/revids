#!/bin/bash
# worst.sh width frames... : pull frames from the render into ref/m and compare
W=$1; shift; S=$(printf "eq(n\,%s)+" $@); S=${S%+}
ffmpeg -v error -y -i renders/grok-bot.mp4 -vf "select='$S',scale=in_color_matrix=bt709:out_range=pc" -fps_mode passthrough ref/z/w%03d.png
i=1; for f in $(printf "%s\n" $@ | sort -n); do cp $(printf ref/z/w%03d.png $i) $(printf ref/m/%04d.png $f); i=$((i+1)); done
tools/py tools/cmp.py ref/z/a.png $W $@
