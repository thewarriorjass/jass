#!/bin/bash
# frames + mix -> final mp4
FF=$(python -c "import imageio_ffmpeg as f;print(f.get_ffmpeg_exe())")
$FF -y -loglevel error -framerate 30 -i fr/%05d.png -i aud/mix.wav -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 20.5 -profile:v high -level 4.2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -ar 48000 -t 24.1 -movflags +faststart out/splinter_vs_your_body_realistic.mp4
