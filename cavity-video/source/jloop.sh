#!/bin/bash
# keeps scoring new takes until the recorder has stopped
cd "$(dirname "$0")/.." || exit 1
while :; do R=$(pgrep -f "cz/record_voice.py" | head -1); CT=1 ttsv/bin/python cz/judge_voice.py 0 1 >> cz/log/jv2.log 2>&1; [ -z "$R" ] && break; sleep 45; done; echo JDONE >> cz/log/jv2.log
