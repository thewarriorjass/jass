#!/bin/bash
# segflash.sh <folder> "<first> <last>" ...: flash check of single stretches of finished frames
cd "$(dirname "$0")" || exit 1; source ../venv/bin/activate; D=$1; shift
FF=$(python -c "import imageio_ffmpeg as f;print(f.get_ffmpeg_exe())"); mkdir -p seg
for r in "$@"; do set -- $r; "$FF" -y -loglevel error -framerate 30 -start_number $1 -i "$D/%05d.jpg" -frames:v $(($2-$1)) -vf scale=270:480 -c:v libx264 -preset ultrafast -crf 14 seg/$1.mp4; echo "== $1-$2 starts $(python -c "print(round($1/30,1))") s"; python flash.py seg/$1.mp4; done
