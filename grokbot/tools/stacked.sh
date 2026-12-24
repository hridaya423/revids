#!/bin/bash
# comparison: original on top with a pill label, replica below, sized for X (the original has no colour tag, so tag it bt709)
set -e
P="setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
S="setpts=PTS-STARTPTS,scale=1200:676:flags=lanczos"
ffmpeg -v error -y -i source/original.mp4 -i renders/grok-bot.mp4 -loop 1 -framerate 30 -i source/z/pill.png -filter_complex "[0:v]${P},${S},pad=1200:1360:0:0:color=0x111111[a];[1:v]${P},${S}[b];[2:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[l];[a][b]overlay=0:684[c];[c][l]overlay=20:20,format=yuv420p,${P}[v]" -map "[v]" -map 0:a -r 30 -frames:v 2373 -c:v h264_videotoolbox -b:v 8M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest renders/stacked.mp4
