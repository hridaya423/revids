#!/bin/sh
# usage: room_render.sh <samples> <scale> <pass>...   renders into /tmp/room/raw; set BLENDER to choose the binary
set -e
here=$(cd "$(dirname "$0")" && pwd); s=$1; k=$2; shift 2
python3 "$here/room_tex.py" /tmp/room/tex
mkdir -p /tmp/room/raw
python3 -c "
import json, sys
line = next(l for l in open(sys.argv[1]).read().split('\n') if l.lstrip().startswith('const D = '))
D = json.loads(line[line.index('{'):line.rindex('}') + 1])
json.dump({'180': D['gridC']['180'], '183': D['gridB']['183']}, open('/tmp/room/tex/grids.json', 'w'))
" "$here/../js/scenes/08-room.js"
for p in "$@"; do
  "${BLENDER:-blender}" -b -noaudio --python-exit-code 1 -P "$here/room.py" -- "$p" /tmp/room/tex "/tmp/room/raw/$p.png" "$s" "$k"
done
