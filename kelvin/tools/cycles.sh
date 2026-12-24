#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../blender/studio"
export JOB=$1 WIDTH=$4 SAMPLES=$5 SET=$6
app="/c/Program Files/Blender Foundation/Blender 4.2/blender.exe"
mkdir -p ../../work
"$app" -b --factory-startup -t 10 --python-exit-code 1 -P camera.py -- "$2" "$3" >../../work/"$1".log 2>&1 || { tail -20 ../../work/"$1".log;exit 1; }
grep '^SHOT' ../../work/"$1".log |tail -6
