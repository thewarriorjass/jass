#!/bin/bash
# takes -> measured words -> cut -> placed voice, captions, effects, music, mix
cd "$(dirname "$0")" || exit 1; source ../venv/bin/activate
python mkchoice10.py rel && python pickvo10.py > ba_rel.txt && python plan10.py && python mkchoice10.py && python pickvo10.py > ba_vo.txt && python caps10.py > ba_caps.txt && python mk_snd10.py && python snd10.py && python mix2.py
