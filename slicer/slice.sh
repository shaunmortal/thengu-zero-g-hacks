#!/usr/bin/env bash
# Slice both THENGU plates with PrusaSlicer 2.9.7: writes .3mf projects + .gcode (for time/filament stats).
set -euo pipefail
cd "$(dirname "$0")/.."
PS=/Applications/PrusaSlicer.app/Contents/MacOS/PrusaSlicer
DATA=$(mktemp -d)   # clean config dir; the CLI crashes on a never-configured install without one
../.venv/bin/python slicer/plates.py
for name in plate1_trunk_hook plate2_collars; do
  args=(--datadir "$DATA" --load slicer/thengu_pla.ini --dont-arrange "slicer/_${name}_layout.3mf")
  "$PS" "${args[@]}" --export-3mf --output "slicer/THENGU_$name.3mf" >/dev/null
  "$PS" "${args[@]}" --export-gcode --output "slicer/THENGU_$name.gcode" >/dev/null
  ../.venv/bin/python slicer/embed_config.py "slicer/THENGU_$name.gcode" "slicer/THENGU_$name.3mf"
  echo "== $name"
  grep -E "^; (estimated printing time \(normal mode\)|filament used \[g\]|filament used \[m\])" "slicer/THENGU_$name.gcode"
done
rm -f slicer/_*_layout.3mf
