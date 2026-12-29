#!/bin/bash
# finished frames (every missing source frame is logged) -> film -> checks -> thumbnail pictures
cd "$(dirname "$0")" || exit 1; source ../venv/bin/activate; eval "$(python tl.py env)"; rm -f log/miss9.txt
for p in 0 1 2 3; do python render_all9b.py frames9 $p 4 > log/ra9_$p.log 2>&1 & done; wait
echo "frames $(ls frames9 | wc -l) missing $(sort -u log/miss9.txt 2>/dev/null | wc -l) $(date -u +%T)"
./encode9.sh frames9 deliver/v1.mp4 23; python flash.py deliver/v1.mp4 > log/flash9.log 2>&1 & python verify2.py deliver/v1.mp4 > log/verify9.log 2>&1 & wait; echo "FILM9DONE $(date -u +%T)"
./thq9.sh tf 1 48; echo "CHAIN9DONE $(date -u +%T)"
