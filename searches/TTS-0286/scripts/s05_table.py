"""Final table: pairs and false pairs per separation bin, DR3 vs DR4, before/after hidden-partner drop, 95% ranges."""
import sys, json
import numpy as np, pandas as pd
from scipy.stats import chi2
sys.path.insert(0, '.')
import finder as F
LAB = ['1e3-3e3', '3e3-1e4', '1e4-3e4', '3e4-1e5', '1e5-2.06e5']

def poisson95(k):
    lo = 0.0 if k == 0 else chi2.ppf(0.025, 2 * k) / 2
    hi = chi2.ppf(0.975, 2 * (k + 1)) / 2
    return lo, hi

def run(rel):
    pairs = pd.read_parquet(f'/tmp/fp/{rel}_pairs.parquet')
    hid = set(json.load(open(f'/tmp/fp/{rel}_hidden.json'))['drop_ids'])
    cf = json.load(open(f'../data/{rel}_control_fakes.json'))
    ctrl = np.array(cf['control_ordered_counts_per_offset'])          # 4 offsets x 5 bins, ordered pairs
    keep = pairs[~(pairs.id1.isin(hid) | pairs.id2.isin(hid))]
    rows = []
    for b in range(5):
        real = int((pairs.bin == b).sum()); realk = int((keep.bin == b).sum())
        tot = int(ctrl[:, b].sum())                                    # summed over 4 offsets
        lo, hi = poisson95(tot)
        fp = tot / 4 / 2; fplo, fphi = lo / 4 / 2, hi / 4 / 2          # mean per offset, ordered -> unordered
        rl, rh = poisson95(real)
        fr = cf['fake_recovery'][b]
        rows.append(dict(release=rel, bin=LAB[b], pairs=real, pairs95=[round(rl), round(rh)],
                         false_pairs=round(fp, 2), false95=[round(fplo, 2), round(fphi, 2)],
                         false_share=round(fp / real, 3) if real else None,
                         valid=bool(real and fp / real < 0.20),
                         pairs_after_hidden_drop=realk,
                         fake_recovery_all=round(fr['frac'], 3), fake_recovery_of_eligible=round(fr['frac_of_eligible'], 3),
                         fake_eligible_share=round(fr['eligible_alone'] / fr['fakes'], 3)))
    return rows

out = run('dr3') + run('dr4')
# like-for-like: DR4 pairs whose two stars also pass the DR3 star cuts (same stars, only the new errors differ)
d3 = F.prep(pd.read_parquet('/tmp/fp/dr3/all_dr3.parquet'))
ids3 = set(d3.source_id)
p4 = pd.read_parquet('/tmp/fp/dr4_pairs.parquet')
both = p4[p4.id1.isin(ids3) & p4.id2.isin(ids3)]
same = [int((both.bin == b).sum()) for b in range(5)]
df = pd.DataFrame(out)
print(df.to_string())
print('DR4 pairs whose both stars also pass the DR3 star cuts, per bin:', same)
json.dump({'rows': out, 'dr4_pairs_with_both_stars_in_dr3_list': same}, open('../data/final_table.json', 'w'), indent=1)
df.to_csv('../data/final_table.csv', index=False)
