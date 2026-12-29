#!/bin/bash
# takes -> measured words -> cut -> placed voice, captions, effects, music, mix
cd "$(dirname "$0")" || exit 1; source ../venv/bin/activate
python mkchoice9.py rel && python pickvo9.py > ba_rel.txt && python plan9.py && python mkchoice9.py && python pickvo9.py > ba_vo.txt && python caps9.py > ba_caps.txt && python mk_snd9.py && python snd9.py && python mix2.py
