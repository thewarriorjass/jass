#!/bin/bash
# after the last frame: thumbnails, finished frames, film, checks -> log/chain6b.log
cd "$(dirname "$0")"; source ../venv/bin/activate; N=${1:-final1}
until grep -q ALLDONE6 log/fin_done.txt 2>/dev/null; do sleep 5; done
echo "frames ready"; ./thq6.sh th 1.5 10; echo "thumbs ready"
mkdir -p out/$N; for p in 0 1 2 3; do python render_all6.py out/$N $p 4 & done; wait; echo "composited $(ls out/$N | wc -l)"
./encode2.sh out/$N out/$N.mp4 23; python flash.py out/$N.mp4; python verify2.py out/$N.mp4; echo CHAINDONE
