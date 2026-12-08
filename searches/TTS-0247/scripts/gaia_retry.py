"""TTS-0247: second try at the Gaia DR4 part of the pre-filter for stars the first pass left unmeasured (both TAP copies
answered HTTP 503 at 03:39-03:41 UTC). Same functions as tools/prefilter.py (cone 5 arcsec, cached DR4 lists, EB list by
id); up to 3 tries per star with a pause. Writes data/gaia_retry.csv.   python3 scripts/gaia_retry.py"""
import sys, time, csv
sys.path.insert(0, '../../tools')
import prefilter as p
rows = [r for r in csv.DictReader(open('data/prefilter.csv')) if 'Gaia DR4' in r['unmeasured']]
gaia, src = p.prepare_gaia()
out = []
for r in rows:
    res = dict(tic=r['tic'], gaia_dr4_source_id='', copy='', on_list='', error='')
    for k in range(3):
        try:
            df, copy = p.gaia_sources_near(float(r['ra']), float(r['dec']))
            res['copy'] = copy
            if len(df):
                sid = int(df.source_id.iloc[0]); res['gaia_dr4_source_id'] = sid
                hits = [name for name, d in gaia.items() if d is not None and hasattr(d, 'source_id') and sid in set(int(x) for x in d.source_id)]
                ebs, c2 = p.gaia_ebs([sid]); res['copy'] += '+' + c2
                if sid in ebs: hits.append('vari_eclipsing_binary')
                res['on_list'] = ' '.join(hits) or 'none'
            else:
                res['on_list'] = 'no Gaia DR4 source within 5 arcsec'
            res['error'] = ''; break
        except Exception as e:
            res['error'] = f'{type(e).__name__}: {e}'[:150]; time.sleep(10)
    print(res, flush=True); out.append(res)
w = csv.DictWriter(open('data/gaia_retry.csv', 'w'), fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print('sources:', src)
