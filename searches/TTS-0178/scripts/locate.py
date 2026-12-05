import pandas as pd, sys
ids = pd.read_csv('/home/user/transit-trials/searches/TTS-0148/data/dr4_ids.csv', dtype=str); ids=ids[ids.number>='TTC-0026']
files = [l.split('\t')[0][2:] for l in open(sys.argv[1]) if 'parquet' in l]
regions = {}
for f in files:
    r = f.split('region=')[1].split('/')[0]; regions.setdefault(r, []).append(f)
B='0123456789AB'
out=[]
for _, c in ids.iterrows():
    sid = int(c.dr4_source_id); hp = sid >> 35
    s = B[hp >> 24] + ''.join(str((hp >> 2*(12-k)) & 3) for k in range(1, 13))
    m = [r for r in regions if s.startswith(r)]
    assert len(m) == 1, (c.number, m)
    out.append(dict(number=c.number, sid=c.dr4_source_id, region=m[0], files=';'.join(regions[m[0]])))
T = pd.DataFrame(out); T.to_csv(sys.argv[2], index=False)
print(T.region.nunique(), 'regions,', len(set(';'.join(T.files).split(';'))), 'files')
