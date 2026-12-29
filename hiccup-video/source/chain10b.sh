#!/bin/bash
# finished frames (every missing source frame is logged) -> film -> checks -> thumbnail pictures
cd "$(dirname "$0")" || exit 1; source ../venv/bin/activate; eval "$(python tl.py env)"; rm -f log/miss10.txt
for p in 0 1 2 3; do python render_all10.py frames10 $p 4 > log/ra9_$p.log 2>&1 & done; wait
echo "frames $(ls frames10 | wc -l) missing $(sort -u log/miss10.txt 2>/dev/null | wc -l) $(date -u +%T)"
./encode10.sh frames10 deliver/v1.mp4 23; python flash.py deliver/v1.mp4 > log/flash10.log 2>&1 & python verify2.py deliver/v1.mp4 > log/verify10.log 2>&1 & wait; echo "FILM10DONE $(date -u +%T)"
./thq10.sh tf 1 48; echo "CHAIN10DONE $(date -u +%T)"
