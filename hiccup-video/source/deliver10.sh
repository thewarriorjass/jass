#!/bin/bash
# deliver10.sh <video> : stills from the finished file, then copy to the repo folder (REPO)
cd "$(dirname "$0")" || exit 1; source ../venv/bin/activate; V=$1; R=${REPO:?set REPO}/hiccup-video; mkdir -p "$R/stills"
FF=$(python -c "import imageio_ffmpeg as f;print(f.get_ffmpeg_exe())")
k=1; while read -r t n; do "$FF" -y -nostdin -loglevel error -ss "$t" -i "$V" -frames:v 1 -q:v 2 "$R/stills/$(printf %02d $k)_$n.jpg"; k=$((k+1)); done <<'S'
0.8 you_are_a_breath_of_air
2.4 hic
4.2 soda_way_too_fast
7.1 the_giant_muscle
8.6 zap
11.1 sucked_in
14.4 slam
18.1 the_cake
19.8 hold_your_breath
22.0 the_big_one
24.9 nobody_knows
27.7 ice_water
30.7 free
33.3 68_years
36.6 see_a_doctor
38.5 a_yawn
S
cp "$V" "$R/inside_a_hiccup.mp4"; ls -la "$R" "$R/stills" | awk '{print $5,$9}'
