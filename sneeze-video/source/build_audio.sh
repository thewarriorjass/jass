#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
source venv/bin/activate
python sz/pickvo.py > sz/ba_vo.txt && python sz/caps.py > sz/ba_caps.txt && python sz/snd.py && python sz/mix2.py
