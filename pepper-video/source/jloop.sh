#!/bin/bash
# keeps scoring new takes until the recorder has stopped
cd "$(dirname "$0")/.." || exit 1
while :; do R=$(pgrep -f "fz/record_voice.py" | head -1); CT=1 ttsv/bin/python fz/judge_voice.py 0 1 >> fz/log/jv2.log 2>&1; [ -z "$R" ] && break; sleep 45; done; echo JDONE >> fz/log/jv2.log
