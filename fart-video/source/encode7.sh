#!/bin/bash
# encode7.sh <frames folder> <out.mp4> [crf]
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate
FF=$(python -c "import imageio_ffmpeg as f;print(f.get_ffmpeg_exe())"); D=$(python -c "import tl;print(tl.DUR)")
"$FF" -y -loglevel error -framerate 30 -color_range pc -i "$1/%05d.jpg" -i aud/mix.wav -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf "${3:-19}" -profile:v high -level 4.2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -ar 48000 -t "$D" -movflags +faststart "$2"
ls -la "$2"
