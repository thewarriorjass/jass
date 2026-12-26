#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
source venv/bin/activate
python bz/pickvo.py > bz/ba_vo.txt && python bz/caps6.py > bz/ba_caps.txt && python bz/snd6.py && python bz/mix2.py
