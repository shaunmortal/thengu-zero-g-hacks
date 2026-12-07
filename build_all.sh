#!/usr/bin/env bash
# Rebuild every deliverable from model.py: checks, CAD export, slicing, FEA, renders, timeline, video.
set -euo pipefail
cd "$(dirname "$0")"
PY=../.venv/bin/python
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender

step() { echo; echo "=== $1 ($(date +%H:%M:%S))"; }

step "model checks + STEP/STL export"; $PY model.py
step "slicing";                         bash slicer/slice.sh && $PY slicer/preview.py
[[ "${SKIP_FEA:-0}" == 1 ]] || { step "FEA"; $PY fea.py; }
step "Blender shot list";               $PY blender/scene_export.py
rm -rf blender/timeline blender/video_frames
step "Blender stills";                  $BLENDER -b --factory-startup -P blender/render_blender.py -- --samples 128 | grep -E "RENDERED|Error"
step "Blender timeline thumbnails";     $BLENDER -b --factory-startup -P blender/render_blender.py -- timeline --samples 48 | grep -cE "RENDERED"
step "CAD timeline image";              $PY render.py
step "diagram";                         $PY diagram.py
step "Blender video frames";            $BLENDER -b --factory-startup -P blender/render_blender.py -- video | grep -E "RENDERED|Error"
step "video encode";                    $PY anim.py
rm -rf blender/video_frames
step "done"
