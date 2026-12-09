"""Freeze the inputs of fresh blind set F (Kepler): the KOI table, the NASA confirmed-planet table, the TOI list and
the list of Kepler stars the project has named in a place that counts as use (rules: prereg/PREREGISTRATION.md).

    python3 build_inputs.py            # writes /mnt/project-files/blind-test/FBS-F/inputs/excluded.json
                                       # (koi.csv, pscomppars.csv, toi_nasa.csv were fetched from the NASA Exoplanet
                                       #  Archive TAP service on the date in fetched_utc.txt)

excluded.json holds star ids only (no label), made before any draw. "Named" means a KIC number, a KOI name or a
Kepler-NNN name in the transit-trials or diplo checkout, except files with more than 20 such names that are not on
EXPLICIT: those are whole-catalogue tables (the Gaia companion catalogue test TTS-0267, the TOI answer-key tables) in
which no Kepler light curve was looked at. A Kepler host that is a TESS TOI, or whose TIC id is a used star
(tools/blind_use.py, frozen in set E's star_use.json), is excluded too.
"""
import json, os, re, subprocess
import pandas as pd

B = '/mnt/project-files/blind-test/FBS-F/inputs/'
EXPLICIT = ('searches/TTS-0050/data/', 'docs/moons/', 'docs/star_dust/')
ROOTS = ('/home/user/transit-trials', '/home/user/diplo')
PAT = r'KIC ?[0-9]{5,8}|KOI-[0-9]+|K0[0-9]{4}\.[0-9]+|Kepler-[0-9]+'


def names():
    out = []
    for root in ROOTS:
        r = subprocess.run(['grep', '-rIcE', PAT, '.', '--exclude-dir=.git', '--exclude-dir=node_modules'],
                           capture_output=True, text=True, cwd=root).stdout.split('\n')
        for line in r:
            if ':' not in line:
                continue
            f, c = line.rsplit(':', 1)
            f = f[2:]
            if int(c) == 0 or (int(c) > 20 and not f.startswith(EXPLICIT)):
                continue
            out += subprocess.run(['grep', '-hoE', PAT, f], capture_output=True, text=True, cwd=root).stdout.split('\n')
    return set(o.strip() for o in out if o.strip())


def main():
    k = pd.read_csv(B + 'koi.csv'); ps = pd.read_csv(B + 'pscomppars.csv'); toi = pd.read_csv(B + 'toi_nasa.csv')
    used = set(int(x) for x in json.load(open('/mnt/project-files/blind-test/FBS-E/inputs/star_use.json'))['used'])
    nm = names()
    kic = {int(re.sub(r'\D', '', n)) for n in nm if n.startswith('KIC') and re.sub(r'\D', '', n)}
    koin = {re.sub(r'^K0*(\d+)\.\d+$', r'KOI-\1', n) if n.startswith('K0') else n for n in nm if n.startswith(('KOI', 'K0'))}
    kep = {n for n in nm if n.startswith('Kepler-')}
    k['kn'] = k.kepler_name.fillna('').str.replace(r' [a-z]$', '', regex=True)
    k['koin'] = k.kepoi_name.str.replace(r'^K0*(\d+)\.\d+$', r'KOI-\1', regex=True)
    by_name = set(k[k.kepid.isin(kic) | k.kn.isin(kep) | k.koin.isin(koin)].kepid)
    ps['tic'] = ps.tic_id.str.extract(r'(\d+)').astype(float)
    ps['host'] = ps.pl_name.str.replace(r' [a-z]$', '', regex=True)
    tu = set(ps[ps.tic.isin(used) | ps.tic.isin(set(toi.tid))].host)
    by_tess = set(k[k.kn.isin(tu)].kepid)
    ex = sorted(int(x) for x in by_name | by_tess)
    json.dump({'excluded_kepid': ex, 'n_by_name': len(by_name), 'n_by_tess_use_or_toi': len(by_tess)},
              open(B + 'excluded.json', 'w'))
    print(len(by_name), len(by_tess), len(ex))


if __name__ == '__main__':
    main()
