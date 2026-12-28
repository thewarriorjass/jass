#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
source venv/bin/activate
python gz/pickvo7.py > gz/ba_vo.txt && python gz/caps7.py > gz/ba_caps.txt && (cd gz && python mk_snd7.py && python snd7.py) && python gz/mix2.py
