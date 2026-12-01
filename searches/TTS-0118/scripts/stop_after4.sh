#!/bin/bash
# stop each search worker once it has finished 4 stars (16-star slice)
cd /home/user/work
while true; do
  left=0
  for k in 0 1 2 3; do
    n=$(cat run/search_inv_$k.jsonl 2>/dev/null | wc -l)
    pid=$(pgrep -f "srch.py $k 4")
    if [ -n "$pid" ]; then
      if [ "$n" -ge 4 ]; then kill $pid; echo "$(date -u +%T) stopped $k at $n"; else left=1; fi
    fi
  done
  [ $left = 0 ] && break
  sleep 5
done
