#!/bin/bash
# deliver8.sh <video> : checks on the finished file, stills, then copy to the repo folder
cd "$(dirname "$0")" || exit 1; source ../venv/bin/activate; V=$1; R=/home/user/jass/cavity-video; mkdir -p $R/stills
FF=$(python -c "import imageio_ffmpeg as f;print(f.get_ffmpeg_exe())")
k=1; while read t n; do "$FF" -y -nostdin -loglevel error -ss $t -i "$V" -frames:v 1 -q:v 2 "$R/stills/$(printf %02d $k)_$n.jpg"; k=$((k+1)); done <<'S'
1.6 sold
6.9 grandma
8.8 crunch
12.3 the_daily_plaque
15.3 acid_hole
21.6 house_in_a_tooth
28.9 boop
30.4 aaaaah
34.4 the_landlord
36.6 four_hundred_thousand
42.4 evicted
44.9 tooth_city
48.3 the_toothbrush
50.4 gold_tooth
53.0 a_snore
S
cp "$V" $R/inside_a_cavity.mp4; ls -la $R $R/stills | awk '{print $5,$9}'
