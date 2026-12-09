"""H-184002: G magnitude of control stars that beat their shuffles vs the rest, and vs the 25. Usage: python3 -I s1_control_g.py DATA_DIR OUT_JSON"""
import json, csv, sys, statistics as s
from math import comb
d, out = sys.argv[1], sys.argv[2]
g = {r['source_id']: float(r['phot_g_mean_mag']) for r in csv.DictReader(open(f'{d}/control_ids_w6v11.csv'))}
rows = [json.loads(l) for l in open(f'{d}/slow_control.jsonl')]
m = [r for r in rows if r['refit_status'] == 'measured']
beat = [r for r in m if r['dchi2'] > r['shuffle_max_dchi2']]
oth = [r for r in m if r not in beat]
G = lambda rs: [g[str(r['source_id'])] for r in rs]
cut = 11.6
bg, og = G(beat), G(oth)
cr = [float(r['G']) for r in csv.DictReader(open(f'{d}/planet_range_pass_W0_W6.csv'))]
# one-sided Fisher exact: 6+ faint among 7 given 64 faint of 72 overall
nf = sum(x > cut for x in bg + og); k = sum(x > cut for x in bg)
p = sum(comb(nf, i) * comb(len(m) - nf, len(bg) - i) for i in range(k, len(bg) + 1)) / comb(len(m), len(bg))
res = dict(n_rows=len(rows), n_measured=len(m), n_beat=len(beat), beat_G=sorted(bg), beat_faint=k,
           other_n=len(og), other_faint=sum(x > cut for x in og), control_median_G=s.median(G(m)),
           beat_median_G=s.median(bg), other_median_G=s.median(og), the25_n=len(cr), the25_median_G=s.median(cr),
           gap_median_mag=s.median(G(m)) - s.median(cr), fisher_p_faint_enrichment=p)
json.dump(res, open(out, 'w'), indent=1); print(json.dumps(res, indent=1))
