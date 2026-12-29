#!/bin/bash
# deliver9.sh <video> : checks on the finished file, stills, then copy to the repo folder
cd "$(dirname "$0")" || exit 1; source ../venv/bin/activate; V=$1; R=/home/user/jass/pepper-video; mkdir -p $R/stills
FF=$(python -c "import imageio_ffmpeg as f;print(f.get_ffmpeg_exe())")
k=1; while read t n; do "$FF" -y -nostdin -loglevel error -ss $t -i "$V" -frames:v 1 -q:v 2 "$R/stills/$(printf %02d $k)_$n.jpg"; k=$((k+1)); done <<'S'
0.5 inside_the_pepper
2.9 the_bite
4.5 teeth
4.9 crunch
7.9 heat_alarms
9.6 you_are_the_key
11.1 all_alarms
14.7 the_giant_nerve
17.2 the_brain
18.9 fooled
20.6 countdown
22.7 fire
24.9 nothing_is_burning
29.6 snot
31.6 milk
33.2 washed_away
34.7 the_contest
36.8 thunderclap
41.25 a_hiccup
S
cp "$V" $R/inside_the_hottest_pepper.mp4; ls -la $R $R/stills | awk '{print $5,$9}'
