"""Fill the Zenodo bundle for a Search 4 (black hole) candidate from a dayone_bh.py run folder.
Draft only: nothing is uploaded. Derek reviews REVIEW_ME.md and uploads himself (project rule).
Usage: python3 -I fill_template.py --run DIR --source-id ID --case TTC-NNNN [--dr4-date 2026-12-02] --dest DIR
Creator name / ORCID / contact are read from ../../zenodo-goliath/zenodo_metadata.json (Derek's earlier records),
so they are never stored in this template or the public repo."""
import argparse, datetime, hashlib, json, os, shutil, subprocess, sys
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
GATE_TEXT = {'GB0': 'orbit precise enough (Halbwachs et al. 2022 cuts, significance >= 10)',
             'GB1': 'unseen mass above 3 Suns even at the low end of its range',
             'GB2': 'not a known Gaia orbit fault (eccentricity <= 0.9, not a one-year period)',
             'GB3': 'too heavy to be hidden ordinary stars (light budget)',
             'GB4': "Gaia's speed measurements swing as the orbit predicts",
             'GB5': 'our own from-scratch refit of the raw Gaia positions agrees, beats 200 shuffled copies, survives dropping each year',
             'GB6': 'no bright neighbour within 2 arcseconds that could fake it'}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--run', required=True); ap.add_argument('--source-id', type=int, required=True)
    ap.add_argument('--case', required=True); ap.add_argument('--dr4-date', default='2026-12-02'); ap.add_argument('--dest', required=True)
    a = ap.parse_args()
    tiers = pd.read_csv(os.path.join(a.run, 'tiers_after_gb5.csv' if os.path.exists(os.path.join(a.run, 'tiers_after_gb5.csv')) else 'tiers.csv'))
    r = tiers[tiers.source_id == a.source_id]
    if not len(r):
        sys.exit(f'{a.source_id} not in tiers: nothing to fill')
    r = r.iloc[0]
    if r.tier not in ('Vetted', 'Strong candidate'):
        print(f'NOTE: tier is {r.tier}. Zenodo records are for Vetted or better; filling as a draft anyway.')
    up = os.path.join(a.dest, 'upload'); [os.makedirs(os.path.join(up, x), exist_ok=True) for x in ('data', 'tests', 'refit', 'plan')]
    sc = pd.read_csv(os.path.join(a.run, 'scored.csv')); sc[sc.source_id == a.source_id].to_csv(os.path.join(up, 'data', 'orbit_row.csv'), index=False)
    ex = pd.read_csv(os.path.join(a.run, 'extra.csv')); ex[ex.source_id == a.source_id].to_csv(os.path.join(up, 'data', 'side_facts.csv'), index=False)
    for f in ('recovery.csv', 'novelty.csv', 'GB5_CONTROL.md', 'REPORT.md', 'alerts.jsonl'):
        if os.path.exists(os.path.join(a.run, f)):
            shutil.copy(os.path.join(a.run, f), os.path.join(up, 'tests', f))
    tiers[tiers.source_id == a.source_id].to_csv(os.path.join(up, 'tests', 'gates.csv'), index=False)
    for f in os.listdir(a.run):
        if f.startswith('gb5_') and f.endswith('.jsonl'):
            rows = [l for l in open(os.path.join(a.run, f)) if json.loads(l)['source_id'] == a.source_id]
            if rows:
                open(os.path.join(up, 'refit', 'gb5.json'), 'w').write(rows[-1])
    ea = os.path.join(a.run, 'epoch_astrometry', f'epoch_astrometry_{a.source_id}.xml')
    if os.path.exists(ea) and os.path.getsize(ea) < 5e6:
        shutil.copy(ea, os.path.join(up, 'refit'))
    for f in ('prereg_bh_v1.yaml', 'prereg_bh_v1_addendum.yaml', 'HASHES.txt'):
        shutil.copy(os.path.join(ROOT, 'blackholes', f), os.path.join(up, 'plan', f))
    nov = pd.read_csv(os.path.join(a.run, 'novelty.csv')).set_index('source_id') if os.path.exists(os.path.join(a.run, 'novelty.csv')) else None
    listed = [c.split('.')[-1] for c in (nov.columns if nov is not None else []) if a.source_id in nov.index and nov.loc[a.source_id, c] == True]
    who = ('**The Gaia team listed it first**, in its own DR4 table(s) ' + ', '.join(f'`{x}`' for x in listed) +
           '. What this record adds is an independent check with tests frozen before the data came out.') if listed else \
          ('Not in the Gaia team\'s own DR4 black-hole or compact-companion tables (checked on the run date). '
           'TO FILL BEFORE UPLOAD: SIMBAD, VSX, ADS full text (tools/literature.py) and published Gaia black-hole and '
           'neutron-star candidate lists, with dates. "Nothing found" is not proof that it is new.')
    meta_src = json.load(open(os.path.join(ROOT, '..', 'zenodo-goliath', 'zenodo_metadata.json')))['metadata']
    cr = meta_src['creators'][0]
    rows = '\n'.join(f'| {g} | {GATE_TEXT[g]} | {r[g]} | {"" if pd.isna(r.get(g + "_val")) else f"{float(r[g + "_val"]):.3g}"} |' for g in GATE_TEXT)
    import numpy as np
    s = sc[sc.source_id == a.source_id].iloc[0]
    A, B, F, G = s.a_thiele_innes, s.b_thiele_innes, s.f_thiele_innes, s.g_thiele_innes
    a0 = s.a0; inc = np.arccos(np.clip((A * G - B * F) / a0 ** 2, -1, 1))
    K = 2 * np.pi * (a0 / s.parallax) * abs(np.sin(inc)) / ((s.period / 365.25) * np.sqrt(1 - s.eccentricity ** 2)) * 4.74
    rec = pd.read_csv(os.path.join(a.run, 'recovery.csv'))
    ctrl = open(os.path.join(a.run, 'GB5_CONTROL.md')).read().strip() if os.path.exists(os.path.join(a.run, 'GB5_CONTROL.md')) else ''
    if ' of 0 ' in ctrl or ' of ' not in ctrl:
        ctrl = ''                                     # no control measured yet: leave FILL markers
    try:
        commit = subprocess.run(['git', '-C', '/home/user/transit-trials', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip() or 'FILL'
    except Exception:
        commit = 'FILL'
    txt = open(os.path.join(HERE, 'README_template.md')).read()
    vals = dict(SOURCE_ID=a.source_id, TIER_LOWER=r.tier.lower(), FM_LO=r.fM_lo2s, FM=r.fM, CASE=a.case, DR4_DATE=a.dr4_date,
                DR3_NOTE='', PERIOD=r.period, RUN_DATE=datetime.date.today().isoformat(), WHO_FIRST=who, GATE_TABLE=rows,
                N_IMPOSTORS=int((rec.expected == 'must fail').sum()), N_CONTROL=ctrl.split(' of ')[1].split(' ')[0] if ' of ' in ctrl else 'FILL',
                CONTROL_PASS=ctrl.split(':')[1].split(' of ')[0].strip() if ' of ' in ctrl else 'FILL', K2=2 * K,
                CREATOR_SHORT='the project lead', COMMIT=commit)
    out = txt
    for k, v in vals.items():
        for fmt in ('{%s:.1f}' % k, '{%s:.0f}' % k, '{%s}' % k):
            if fmt in out:
                out = out.replace(fmt, format(v, fmt[len(k) + 2:-1]) if ':' in fmt else str(v))
    open(os.path.join(up, 'README.md'), 'w').write(out)
    meta = dict(_note='Draft only. Nothing has been submitted. Derek uploads himself.', metadata=dict(
        upload_type='dataset', title=f'Gaia DR4 {a.source_id}: a {r.tier.lower()} for a dark companion heavier than {r.fM_lo2s:.1f} solar masses (Transit Trials case {a.case})',
        creators=[cr], contact_for_description=meta_src.get('contact_for_description'), publication_date='YYYY-MM-DD (day of upload)',
        version='1.0', language='eng', access_right='open', license='cc-by-4.0',
        keywords=['Gaia DR4', 'black hole candidate', 'dormant black hole', 'astrometric binary', f'Gaia DR4 {a.source_id}', 'Transit Trials'],
        description='FILL from README.md: first paragraph must say candidate, not confirmed, not validated.'))
    json.dump(meta, open(os.path.join(a.dest, 'zenodo_metadata.json'), 'w'), indent=1)
    prov = dict(made_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), run_folder=a.run, commit=commit,
                files={os.path.relpath(os.path.join(dp, f), up): hashlib.sha256(open(os.path.join(dp, f), 'rb').read()).hexdigest()
                       for dp, _, fs in os.walk(up) for f in fs})
    json.dump(prov, open(os.path.join(up, 'provenance.json'), 'w'), indent=1)
    shutil.make_archive(os.path.join(a.dest, f'{a.case}-GaiaDR4-{a.source_id}-zenodo-v1.0'), 'zip', up)
    left = [l for l in out.splitlines() if 'FILL' in l]
    open(os.path.join(a.dest, 'REVIEW_ME.md'), 'w').write(
        f'# Zenodo draft for Gaia DR4 {a.source_id} (nothing sent)\n\nTier: **{r.tier}**. Upload `upload/README.md` (as PDF) and the zip, as for Ember.\n'
        f'Fields in `zenodo_metadata.json`. Lines still to fill: {len(left)}.\n\n' + '\n'.join('- ' + l for l in left) +
        '\n\nBefore upload: literature look-up done and quoted; numbers re-derived from raw files; wording says candidate.\n')
    print('filled', a.dest, 'lines to fill:', len(left))


if __name__ == '__main__':
    main()
