"""TTS-0257 s01: every Gaia DR4 / DR3 row for the two stars. Usage: python3 s01_rows.py OUT.json"""
import sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import common
IDS = '1114978698362637312, 1114978702659123328'
tabs = {'gaia_source': 'gaiadr4.gaia_source', 'two_body': 'gaiadr4.nss_two_body_orbit', 'multiple': 'gaiadr4.nss_multiple_orbits',
        'masses': 'gaiadr4.nss_masses', 'dr3_two_body': 'gaiadr3.nss_two_body_orbit', 'dr3_gaia': 'gaiadr3.gaia_source'}
out, src = {}, {}
for k, t in tabs.items():
    try:
        out[k], src[k] = common.tap(f'SELECT * FROM {t} WHERE source_id IN ({IDS})')
    except Exception as e:
        out[k], src[k] = [], f'FAILED {e}'
    print(k, len(out[k]), src[k])
out['sources'] = src
json.dump(out, open(sys.argv[1], 'w'))
