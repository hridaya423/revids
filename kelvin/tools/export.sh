#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
input=${1:-work/master.mp4}
mkdir -p work renders
flags=(-nostdin -hide_banner -loglevel error -y -i "$input" -map 0:v:0 -c:v libx264
  -preset slow -b:v 10500k -maxrate 21500k -bufsize 31500k -g 50 -refs 4
  -pix_fmt yuv420p -profile:v high -level:v 4.1 -color_range tv
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -passlogfile work/kelvin)
ffmpeg "${flags[@]}" -pass 1 -an -f null -
ffmpeg "${flags[@]}" -pass 2 -map 0:a:0 -c:a copy -movflags +faststart work/kelvin.mp4
[[ $(wc -c <work/kelvin.mp4) -lt 104857600 ]] || { echo 'Video exceeds the GitHub file limit.' >&2; exit 1; }
mv work/kelvin.mp4 renders/kelvin.mp4
