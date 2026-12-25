#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
source venv/bin/activate
python mz/pickvo.py > mz/ba_vo.txt && python mz/caps5.py > mz/ba_caps.txt && python mz/snd5.py && python mz/mix2.py
