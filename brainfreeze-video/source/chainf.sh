#!/bin/bash
cd "$(dirname "$0")"; until grep -q KEYDONE log/keyf.log; do sleep 3; done; ./final6q.sh 4 f
