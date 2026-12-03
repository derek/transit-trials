"""TTS-0163: look up the 25 stars behind the still-unscored Gaia DR4 forecasts in docs/gaia_dr4_predictions.md,
read straight from ESA's DR4 bulk Parquet files (cdn.gea.esac.esa.int/Gaia/gdr4/) by HTTP range reads, with the
day-one reader discovery-gaia-dr4/dayone/bulk_dr4.py from the project folder (copy it next to this file or put it
on PYTHONPATH). TAP was unreliable on 2-3 Dec 2026, so no TAP is used.
Step 1 maps each Gaia DR3 id to its DR4 id (dr3_neighbourhood, probable_match). Step 2 reads every catalogue
table that can hold a companion for that DR4 id. Metronome (DR4 4760746504864058112, orbit 621.8 d) is a
positive control: its orbit must come back, or the whole look-up counts as not measured.
Usage: python3 s01_dr4_lookup.py OUTDIR"""
import sys, json
import pandas as pd
import bulk_dr4 as b

OUT = sys.argv[1]
# name -> Gaia DR3 id. Case ids from cases/TTC-NNNN/case.yaml or orbit-model/data; lead ids from the TIC
# (MAST TIC 8.2 GAIA column, which is DR2: checked against DR4 dr3_neighbourhood and the G magnitude below).
TARGETS = {
    'Waltz': 2287990208850736512, 'Beacon': 1637692474737869440, 'Chorus': 2299096272724205184,
    'Glare': 554378989702522368, 'Huddle': 2217223819424989440, 'Anchor': 2274766275128228352,
    'Sway': 2223379435271205248, 'Mask': 4769649280577737728, 'Graze': 5608963852462065664,
    'Stowaway': 5610556224480072448, 'BD+81 47': 572053398600959872, 'HD 210055': 6383172599951113088,
    'TIC 366972961': 2280705669439649920, 'HD 228426': 2060494205023380608, 'V919 Cep': 2208837461981821056,
    'TIC 304862653': 6433005009545683456,
    'Marathon': 4668849971552846720, 'Scorch': 5281932436819764736, 'Solo': 2083119714778755840,
    'Pebble': 4768586087193321088, 'Shadow': 4673166452341867136, 'Blaze': 5514505018980256896,
    'Coinflip': 5480434967561783936, 'Dusk': 5303882880811853312, 'Sprint': 1218568950151657216,
}
b.DIRS.update({'nss_multiplicity': 'Non-single_stars/NssMultiplicity',
               'nss_non_linear_spectro': 'Non-single_stars/NssNonLinearSpectro',
               'vari_eclipsing_binary': 'Variability/VariEclipsingBinary'})
ids = ','.join(str(v) for v in TARGETS.values())
nb = b.answer(f"SELECT * FROM gaiadr4.dr3_neighbourhood WHERE dr3_source_id IN ({ids})")
nb.to_csv(f'{OUT}/dr3_neighbourhood.csv', index=False)
idmap = {}
for name, d3 in TARGETS.items():
    rows = nb[nb.dr3_source_id == d3]
    best = rows[rows.probable_match == True] if 'probable_match' in rows else rows
    idmap[name] = {'dr3': d3, 'dr4': [int(x) for x in best.source_id], 'n_rows': len(rows)}
json.dump(idmap, open(f'{OUT}/idmap.json', 'w'), indent=1)
dr4 = sorted({i for v in idmap.values() for i in v['dr4']} | {4760746504864058112})
ids4 = ','.join(map(str, dr4))
for t in ['all_source_astrometry', 'all_source_photometry', 'all_source_rvs', 'nss_two_body_orbit',
          'nss_acceleration_astro', 'nss_non_linear_spectro', 'nss_multiplicity', 'vari_eclipsing_binary']:
    try:
        df = b.answer(f"SELECT * FROM gaiadr4.{t} WHERE source_id IN ({ids4})")
        df.to_csv(f'{OUT}/{t}.csv', index=False); print(t, len(df), 'rows')
    except Exception as e:  # a table we cannot read is not measured, never "no solution"
        print(t, 'NOT MEASURED', repr(e)); open(f'{OUT}/{t}.UNMEASURED', 'w').write(repr(e))
m = pd.read_csv(f'{OUT}/nss_two_body_orbit.csv')
ctl = m[m.source_id == 4760746504864058112]
print('positive control (Metronome) orbit rows', len(ctl), list(ctl.period))
json.dump({'metronome_orbit_periods': list(ctl.period)}, open(f'{OUT}/control.json', 'w'))
