#!/bin/bash
cd /tmp/w/work
for t in 124334373 140710110 22705959 321043595 142932503 65803834 95247597; do echo $t; done | xargs -P 3 -I{} sh -c '/tmp/w/venv/bin/python -I s04.py {} > out/pixel_{}.log 2>&1'
echo done > pix.done
