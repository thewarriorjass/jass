#!/bin/bash
# deliver10.sh <video> : stills from the finished file, then copy to the repo folder (REPO)
cd "$(dirname "$0")" || exit 1; source ../venv/bin/activate; V=$1; R=${REPO:?set REPO}/hiccup-video; mkdir -p "$R/stills"
FF=$(python -c "import imageio_ffmpeg as f;print(f.get_ffmpeg_exe())")
k=1; while read -r t n; do "$FF" -y -nostdin -loglevel error -ss "$t" -i "$V" -frames:v 1 -q:v 2 "$R/stills/$(printf %02d $k)_$n.jpg"; k=$((k+1)); done <<'S'
0.27 hic
1.4 you_are_a_breath_of_air
4.6 soda_way_too_fast
5.05 dive_into_the_soda
7.2 the_giant_muscle
8.9 zap
11.4 sucked_in
14.7 slam
18.1 the_cake
19.8 hold_your_breath
21.9 the_big_one
24.7 nobody_knows
26.35 want_to_stop_it
27.5 ice_water
30.4 free
33.2 68_years
36.85 the_doctor_too
40.2 a_yawn
S
cp "$V" "$R/inside_a_hiccup.mp4"; ls -la "$R" "$R/stills" | awk '{print $5,$9}'
