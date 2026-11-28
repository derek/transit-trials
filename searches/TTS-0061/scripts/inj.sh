cd /home/user/work/lp
export TT_TOOLS=/home/user/transit-trials/tools NUMBA_NUM_THREADS=1
for k in 0 1 2 3; do python3 inject_run.py $k 4 10 58 > inj_$k.log 2>&1 & done
wait
