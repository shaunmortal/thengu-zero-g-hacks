#!/usr/bin/env bash
# Short looping GIFs for the Devpost gallery, cut from the finished video.
set -euo pipefail
cd "$(dirname "$0")"
gif() {  # name start duration
  ffmpeg -loglevel error -y -ss "$2" -t "$3" -i video/THENGU_demo.mp4 \
    -vf "fps=12,scale=600:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer" \
    "images/$1.gif"
  echo "$1.gif $(du -h "images/$1.gif" | cut -f1)"
}
gif 15_lock_animation 6.0 4.5
gif 16_pawl_catch_animation 13.5 3.2
