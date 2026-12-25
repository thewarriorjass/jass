#!/bin/bash
# when the first run of the queue ends, run it again for whatever was added to final_list5.txt
cd "$(dirname "$0")" || exit 1
while ! grep -q ALLDONE5 log/fin_done.txt 2>/dev/null; do sleep 10; [ -f fin/STOP5 ] && exit 0; done
./final5q.sh 4 f
