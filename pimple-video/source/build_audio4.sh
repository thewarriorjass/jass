#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
source venv/bin/activate
python pz/pickvo.py > pz/ba_vo.txt && python pz/caps4.py > pz/ba_caps.txt && python pz/snd4.py && python pz/mix2.py
