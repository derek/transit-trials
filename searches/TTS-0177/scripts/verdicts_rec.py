"""One verdicts row per star: gaia.companion (info) = what Gaia DR4 shows for the pair; the 3 leads' novelty look-up is in data/literature.
Needs TT_MODEL. Run from the work folder (sample.csv, dr4_ids.csv, twobody_match.csv, dr4_nss_acceleration_astro.csv)."""
import os, sys
sys.path.insert(0, '/mnt/project-files/shared-data')
import pandas as pd, verdicts as vd
from transit import record
MODEL = os.environ.get('TT_MODEL') or sys.exit('set TT_MODEL')
s = pd.read_csv('sample.csv').merge(pd.read_csv('dr4_ids.csv')[['tic', 'gid']], on='tic', how='left')
tb = pd.read_csv('twobody_match.csv'); acc = set(pd.read_csv('dr4_nss_acceleration_astro.csv').source_id)
rec = record.Recorder('gaia-dr4-nss-vs-eclipse-timing', 'period-match-25pct-TTS-0177', MODEL, data_kind='real', source='searches/TTS-0177/README.md', vd=vd)
for r in s.itertuples():
    tic = int(r.tic)
    if pd.isna(r.gid):
        rec.unmeasured(tic, 'gaia.companion', 'no Gaia DR4 source matched by position'); continue
    t = tb[tb.tic == tic]; out = t[~t.rel.str.startswith('inner') & (t.period > 100)]
    bits = []
    if len(out): bits.append('long Gaia orbit ' + ', '.join(f'{p:.0f} d ({k})' for p, k in zip(out.period, out.rel)))
    if int(r.gid) in acc: bits.append('Gaia acceleration solution')
    rec.run.add(tic, 'gaia.companion', 'info', value=float(len(out)), reason='; '.join(bits) or 'no Gaia DR4 orbit or acceleration row', signal_id='')
print(rec.flush())
