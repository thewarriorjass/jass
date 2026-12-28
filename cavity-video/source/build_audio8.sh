#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
source venv/bin/activate
python cz/mkchoice8.py && python cz/pickvo8.py > cz/ba_vo.txt && python cz/caps8.py > cz/ba_caps.txt && (cd cz && python mk_snd8.py && python snd8.py) && python cz/mix2.py
