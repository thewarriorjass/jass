#!/bin/bash
# waitq.sh <scene...>: returns when every wanted frame of these scenes exists (list: final_list5.txt), or when the queue has died
cd "$(dirname "$0")"
while true; do
  ok=1; for s in "$@"; do while read -r n a b _; do [ "$n" = "$s" ] || continue; for ((i=a;i<b;i++)); do [ -f "fin/$s/$(printf %04d $i).png" ] || { ok=0; break; }; done; done < final_list5.txt; done
  [ $ok = 1 ] && { echo "done: $*"; exit 0; }
  ps aux | grep -v grep | grep -qE "final5q.sh|chain5.sh" || { echo "queue is not running"; exit 1; }
  sleep 10
done
