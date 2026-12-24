#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p work
if [[ ! -f node_modules/hyperframes/package.json ]]; then npm ci; fi
VERIFY=work/preflight.json ANGLE=vulkan node tools/shoot.mjs work/proofs '0,43,187,214,226,453,480,788,1502,1799' 1 640
strobe render . -o work/picture.mp4 --hyperframes "$(cygpath -am node_modules/hyperframes)" \
  --fps 25 --offline --no-skip --no-audio --views "${VIEWS:-3}" --run 40 --codec h264 --json > work/strobe.json
node --input-type=module <<'JS'
import fs from 'node:fs';
const result = JSON.parse(fs.readFileSync('work/strobe.json', 'utf8'));
if (result.frames !== 1800 || result.repeats !== 0 || result.skipped !== 0)
  throw Error('Check the rendered frames in work/strobe.json');
JS
ffmpeg -v error -nostdin -y -i work/picture.mp4 -i assets/kelvin.m4a \
  -map 0:v:0 -map 1:a:0 -c copy -movflags +faststart work/master.mp4
echo 'Saved work/master.mp4'
