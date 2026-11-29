#!/bin/bash
# Runs timing (3 at a time), pixel and literature look-ups for every lead; resumable (skips stars already done).
cd "$(dirname "$0")/../../.."
D=searches/TTS-0073/data; LOG=${LOG:-/tmp/tts0072}; mkdir -p $LOG $D/timing $D/pixels $D/literature
TICS=$(python3 -c "import pandas as pd; print(' '.join(map(str, pd.read_csv('$D/leads.csv').tic)))")
( for t in $TICS; do [ -s $D/timing/$t.json ] || echo $t; done | xargs -P 3 -I{} sh -c "NUMBA_NUM_THREADS=1 python3 searches/TTS-0073/scripts/s02_timing.py {} > $LOG/t{}.log 2>&1" ) &
( for t in $TICS; do [ -s $D/pixels/$t.json ] || python3 searches/TTS-0073/scripts/s03_pixels.py $t > $LOG/p$t.log 2>&1; done ) &
( for t in $TICS; do [ -s $D/literature/$t/literature_lookup.json ] || python3 tools/literature.py $t --out $D/literature/$t > $LOG/l$t.log 2>&1; done ) &
wait
echo ALL DONE
