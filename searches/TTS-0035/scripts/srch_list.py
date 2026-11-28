"""Search a given list of stars (real and upside-down), one output file pair per call.
   cd data && python3 ../scripts/srch_list.py TAG TIC [TIC ...]   -> run/search_TAG.jsonl, run/search_inv_TAG.jsonl
   (used to finish process 3's stars after it stalled on TIC 382260314)"""
import sys, json, os, time
sys.path.insert(0, os.environ.get('TT_TOOLS', '/home/user/transit-trial/tools'))
from transit import pipeline
from transit.outcome import jsonable
tag, t = sys.argv[1], [int(x) for x in sys.argv[2:]]
with open(f'run/search_{tag}.jsonl', 'a') as A, open(f'run/search_inv_{tag}.jsonl', 'a') as B:
    for x in t:
        A.write(json.dumps(jsonable(pipeline.search_star(x))) + '\n'); A.flush()
        B.write(json.dumps(jsonable(pipeline.search_star(x, invert=True))) + '\n'); B.flush()
        print(tag, x, time.strftime('%H:%M:%S'), flush=True)
