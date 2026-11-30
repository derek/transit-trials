"""DR4-shaped stand-in data for the day-one rehearsal of Search 4 (written 2026-11-30, before DR4).
Builds local CSV tables named and laid out like the DR4 draft data model (June 2026), from a live DR3 day-one run
(dayone_bh.py run --release dr3) plus planted stars, then runs dayone_bh.py on them in three scenarios:
  A  normal: recovery test must pass (BH1, BH2, BH3 found; 37 impostors ruled out), exactly one planted new star
     (PLANT-1) raises a candidate ALERT; PLANT-2 (bright neighbour 1") must be ruled out; PLANT-3 (no FLAME) must stay
     an Unconfirmed signal with no alert; the decoy non-probable DR3 match must not be used.
  B  BH1 missing from the orbit table: the run must HALT (exit 3, 'halt' alert, no candidate alert).
  C  orbit table missing: 'outage' alert, exit 1, nothing judged.
  D  (with --gb5) GB5 on PLANT-1 from DR4-format epoch astrometry (VOTable, per-CCD arrays) written here.
Planted stars are fakes for plumbing only; nothing here is science. Usage:
  python3 -I make_standin.py --dr3-run DIR --work DIR [--gb5]
"""
import argparse, json, os, shutil, subprocess, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
OFF = 12                                     # DR4 id = DR3 id + 12 (stand-in: DR4 ids differ from DR3 ids)
BH3 = 4318465066420528000


def ti(a0, inc, W, w):
    i, W, w = np.radians([inc, W, w])
    A = a0 * (np.cos(w) * np.cos(W) - np.sin(w) * np.sin(W) * np.cos(i))
    B = a0 * (np.cos(w) * np.sin(W) + np.sin(w) * np.cos(W) * np.cos(i))
    F = -a0 * (np.sin(w) * np.cos(W) + np.cos(w) * np.sin(W) * np.cos(i))
    G = -a0 * (np.sin(w) * np.sin(W) - np.cos(w) * np.cos(W) * np.cos(i))
    return A, B, F, G


def orbit_row(sid, ra, dec, P, e, plx, a0, inc=60, W=40, w=20, sig=60.0):
    A, B, F, G = ti(a0, inc, W, w)
    err = 0.01 * a0
    return dict(source_id=sid, solution_type='Orbital', ra=ra, dec=dec, period=P, period_error=P * 0.005, eccentricity=e,
                eccentricity_error=0.02, significance=sig, parallax=plx, parallax_error=0.02, a_thiele_innes=A,
                b_thiele_innes=B, f_thiele_innes=F, g_thiele_innes=G, a_thiele_innes_error=err, b_thiele_innes_error=err,
                f_thiele_innes_error=err, g_thiele_innes_error=err)


def K_of(a0, plx, P, e, inc):
    return 2 * np.pi * (a0 / plx) * abs(np.sin(np.radians(inc))) / ((P / 365.25) * np.sqrt(1 - e * e)) * 4.74


PLANTS = {   # sid: (orbit kwargs, side facts)  -- all fakes
    9000000000000000001: (dict(ra=150.0, dec=-20.0, P=420.0, e=0.3, plx=1.2, a0=2.63),
                          dict(phot_g_mean_mag=14.5, bp_rp=1.1, ruwe=6.0, ipd_frac_multi_peak=0, lum_flame=0.4,
                               mass_flame_lower=0.7, evolstage_flame=300)),           # PLANT-1: clean -> Weak candidate
    9000000000000000002: (dict(ra=151.0, dec=-21.0, P=420.0, e=0.3, plx=1.2, a0=2.63),
                          dict(phot_g_mean_mag=14.5, bp_rp=1.1, ruwe=6.0, ipd_frac_multi_peak=0, lum_flame=0.4,
                               mass_flame_lower=0.7, evolstage_flame=300)),           # PLANT-2: neighbour -> Ruled out
    9000000000000000003: (dict(ra=152.0, dec=-22.0, P=420.0, e=0.3, plx=1.2, a0=2.63),
                          dict(phot_g_mean_mag=14.5, bp_rp=1.1, ruwe=6.0, ipd_frac_multi_peak=0, lum_flame=np.nan,
                               mass_flame_lower=np.nan, evolstage_flame=np.nan)),     # PLANT-3: no FLAME -> Unconfirmed
}


def build(dr3_run, d):
    os.makedirs(d, exist_ok=True)
    o = pd.read_csv(os.path.join(dr3_run, 'orbits.csv')); ex = pd.read_csv(os.path.join(dr3_run, 'extra.csv'))
    rec = pd.read_csv(os.path.join(dr3_run, 'recovery.csv'))
    o['source_id'] = o.source_id + OFF
    rows = []
    # BH3 (no DR3 orbit; Gaia Collaboration 2024: P 4253 d, e 0.73, parallax 1.69 mas, fM ~32 Msun, metal-poor giant)
    bh3 = orbit_row(BH3 + OFF, 294.82785, 14.93090, 4253.0, 0.73, 1.69, 27.6, inc=110.6, W=136.0, w=77.0)
    rows.append(bh3)
    for sid, (ok, _) in PLANTS.items():
        rows.append(orbit_row(sid, ok['ra'], ok['dec'], ok['P'], ok['e'], ok['plx'], ok['a0']))
    orb = pd.concat([o, pd.DataFrame(rows)], ignore_index=True).rename(columns={'solution_type': 'solution_type'})
    orb.to_csv(os.path.join(d, 'gaiadr4.nss_two_body_orbit.csv'), index=False)
    # side tables: known answers / survivors from the live DR3 run (ids shifted), plants, BH3
    ex = ex.copy(); ex['source_id'] = ex.source_id + OFF
    side = [ex]
    bh3_side = dict(source_id=BH3 + OFF, phot_g_mean_mag=11.2, bp_rp=1.25, ruwe=3.4, ipd_frac_multi_peak=0, lum_flame=15.0,
                    mass_flame_lower=0.7, evolstage_flame=480, rv_nb_transits=30,
                    rv_amplitude_robust=1.5 * 2 * K_of(27.6, 1.69, 4253.0, 0.73, 110.6))
    side.append(pd.DataFrame([bh3_side]))
    for sid, (ok, s) in PLANTS.items():
        side.append(pd.DataFrame([dict(source_id=sid, rv_nb_transits=20,
                                       rv_amplitude_robust=2 * K_of(ok['a0'], ok['plx'], ok['P'], ok['e'], 60), **s)]))
    side = pd.concat(side, ignore_index=True)
    pos = orb[['source_id', 'ra', 'dec']]
    astro = side[['source_id', 'ruwe', 'ipd_frac_multi_peak']].merge(pos, on='source_id', how='left')
    # neighbour of PLANT-2: 1" away, G 15.0 (< 14.5 + 4) -> GB6 fail
    nb = dict(source_id=9000000000000000102, ruwe=1.0, ipd_frac_multi_peak=0, ra=151.0 + 1 / 3600 / np.cos(np.radians(21)), dec=-21.0)
    astro = pd.concat([astro, pd.DataFrame([nb])], ignore_index=True)
    astro.to_csv(os.path.join(d, 'gaiadr4.all_source_astrometry.csv'), index=False)
    phot = pd.concat([side[['source_id', 'phot_g_mean_mag', 'bp_rp']],
                      pd.DataFrame([dict(source_id=nb['source_id'], phot_g_mean_mag=15.0, bp_rp=1.0)])], ignore_index=True)
    phot.to_csv(os.path.join(d, 'gaiadr4.all_source_photometry.csv'), index=False)
    side[['source_id', 'rv_amplitude_robust', 'rv_nb_transits']].to_csv(os.path.join(d, 'gaiadr4.all_source_rvs.csv'), index=False)
    side[['source_id', 'lum_flame', 'mass_flame_lower', 'evolstage_flame']].to_csv(os.path.join(d, 'gaiadr4.ap_xp.csv'), index=False)
    # DR3 -> DR4 match table: one probable match per known answer, plus a decoy non-probable match for BH1
    nm = [dict(source_id=int(r.dr3_id) + OFF, dr3_source_id=int(r.dr3_id), angular_distance=3.0, magnitude_difference=0.01,
               probable_match=True) for _, r in rec.iterrows()]
    nm.append(dict(source_id=9000000000000000999, dr3_source_id=4373465352415301632, angular_distance=400.0,
                   magnitude_difference=2.5, probable_match=False))
    pd.DataFrame(nm).to_csv(os.path.join(d, 'gaiadr4.dr3_neighbourhood.csv'), index=False)
    # the Gaia team's own DR4 black hole table (bh_two_body_orbit): BH1-3 + PLANT-3; vari_compact_companion left out
    pd.DataFrame(dict(source_id=[x + OFF for x in (4373465352415301632, 5870569352746779008, BH3)] + [9000000000000000003])
                 ).to_csv(os.path.join(d, 'gaiadr4.bh_two_body_orbit.csv'), index=False)
    return orb


def epoch_votable(path, sid, seed=5):
    """DR4 epoch_astrometry layout (draft data model 3.1): one row per transit, per-CCD arrays (9 AF CCDs)."""
    import bh_gb5 as G5
    from astropy.table import Table
    ok = PLANTS[sid][0]
    t = np.sort(np.random.default_rng(seed).uniform(1667, 3670, 90))
    A, B, F, G = ti(ok['a0'], 60, 40, 20)
    d, _ = G5.fake_star(t, P=ok['P'], e=ok['e'], a0=ok['a0'], plx=ok['plx'], inc_deg=60, Omega_deg=40, omega_deg=20, seed=seed)
    rng = np.random.default_rng(seed + 1); n = len(t)
    w9 = d['w'][:, None] + rng.normal(0, 0.15 * 3, (n, 9)) - rng.normal(0, 0, (n, 9))
    tab = Table(dict(source_id=np.full(n, sid), transit_id=np.arange(n), obs_time_tcb=(t[:, None] * 86400e9 + np.zeros((n, 9))),
                     obs_time_bary_corr=np.zeros(n), scan_pos_angle=np.degrees(d['psi']), parallax_factor_al=d['f_al'],
                     centroid_pos_al=w9, centroid_pos_error_al=np.full((n, 9), 0.45), used_by_agis_al=np.ones((n, 9), bool),
                     agis_source_excess_noise=np.zeros(n)))
    tab.write(path, format='votable', overwrite=True)


def run(args, out, src):
    p = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'dayone_bh.py'), 'run', '--release', 'dr4', '--out', out,
                        '--source', 'local:' + src], capture_output=True, text=True)
    al = [json.loads(l) for l in open(os.path.join(out, 'alerts.jsonl'))] if os.path.exists(os.path.join(out, 'alerts.jsonl')) else []
    return p.returncode, al, p.stdout + p.stderr


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--dr3-run', required=True); ap.add_argument('--work', required=True)
    ap.add_argument('--gb5', action='store_true'); a = ap.parse_args()
    shutil.rmtree(a.work, ignore_errors=True); os.makedirs(a.work)
    ok_all = True
    # A
    src = os.path.join(a.work, 'standin'); build(a.dr3_run, src)
    code, al, txt = run(a, os.path.join(a.work, 'A'), src)
    rec = pd.read_csv(os.path.join(a.work, 'A', 'recovery.csv')); tiers = pd.read_csv(os.path.join(a.work, 'A', 'tiers.csv')).set_index('source_id')
    cand = [x for x in al if x['kind'] == 'candidate']
    checks = {
        'A exit 0': code == 0,
        'A recovery all right (40 known answers)': bool(rec.ok.all()) and len(rec) == 40,
        'A BH3 found via dr3_neighbourhood': rec[rec.name == 'Gaia BH3'].dr4_id.iloc[0] == BH3 + OFF,
        'A decoy match not used for BH1': rec[rec.name == 'Gaia BH1'].dr4_id.iloc[0] == 4373465352415301632 + OFF,
        'A exactly one candidate alert, PLANT-1': [x['source_id'] for x in cand] == [9000000000000000001],
        'A PLANT-2 ruled out by GB6': tiers.loc[9000000000000000002, 'tier'] == 'Ruled out' and tiers.loc[9000000000000000002, 'GB6'] == 'fail',
        'A PLANT-3 Unconfirmed (GB3 unmeasured), no alert': tiers.loc[9000000000000000003, 'tier'] == 'Unconfirmed signal',
        'A done alert last': al[-1]['kind'] == 'done',
        'A PLANT-1 not in DPAC BH list; missing list reported unmeasured': bool(cand) and 'Gaia team list check unmeasured' in cand[0]['text'],
        'A PLANT-3 labelled as in DPAC BH list': pd.read_csv(os.path.join(a.work, 'A', 'novelty.csv')).set_index('source_id')
            .loc[9000000000000000003, 'gaiadr4.bh_two_body_orbit'] == True,
    }
    # B: BH1 missing
    srcB = os.path.join(a.work, 'standin_B'); shutil.copytree(src, srcB)
    f = os.path.join(srcB, 'gaiadr4.nss_two_body_orbit.csv'); o = pd.read_csv(f); o[o.source_id != 4373465352415301632 + OFF].to_csv(f, index=False)
    code, al, _ = run(a, os.path.join(a.work, 'B'), srcB)
    checks['B BH1 missing -> halt, exit 3, no candidate alert'] = code == 3 and al[-1]['kind'] == 'halt' and not any(x['kind'] == 'candidate' for x in al)
    # C: no orbit table
    srcC = os.path.join(a.work, 'standin_C'); shutil.copytree(src, srcC); os.remove(os.path.join(srcC, 'gaiadr4.nss_two_body_orbit.csv'))
    code, al, _ = run(a, os.path.join(a.work, 'C'), srcC)
    checks['C no orbit table -> outage, exit 1'] = code == 1 and al[-1]['kind'] == 'outage'
    if a.gb5:
        cache = os.path.join(a.work, 'A', 'epoch_astrometry'); os.makedirs(cache, exist_ok=True)
        epoch_votable(os.path.join(cache, 'epoch_astrometry_9000000000000000001.xml'), 9000000000000000001)
        p = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'dayone_bh.py'), 'gb5', '--release', 'dr4', '--out',
                            os.path.join(a.work, 'A'), '--ids', '9000000000000000001'], capture_output=True, text=True)
        r = json.loads(open(os.path.join(a.work, 'A', 'gb5_list.jsonl')).readline())
        checks['D GB5 refit of PLANT-1 from DR4-format VOTable: period within 3 sigma of 420 d'] = \
            r['status'] == 'measured' and abs(r['period'] - 420) < 3 * max(r.get('period_err') or 1, 1)
        print('GB5 record:', json.dumps(r))
    for k, v in checks.items():
        print(('OK   ' if v else 'FAIL ') + k); ok_all &= bool(v)
    print('ALL OK' if ok_all else 'SOME CHECKS FAILED')
    return 0 if ok_all else 1


if __name__ == '__main__':
    sys.exit(main())
