#!/bin/bash
cd /tmp/w/work
for t in 189065754 173468180 32094209 81150287 292581590 78235958 422779278; do echo $t; done | xargs -P 3 -I{} sh -c '/tmp/w/venv/bin/python -I s04.py {} > out/pixel_{}.log 2>&1'
echo done > pix.done
