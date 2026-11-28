#!/usr/bin/env python3
"""Numbers behind the Gaia DR4 snapshot-dip forecasts on the case pages (28 Nov 2026).

Reads this folder's n6_windows.csv and n6_summary.csv (made by windows.py, PR #173) and writes, for each
case whose N6 forecast can decide something, cases/<case>/predictions/gaia_dr4_snapshots.json: the
snapshots that are surely inside a dip, the depth expected in them, the noise, and where the frozen N6 lines
fall (pass: at least 2/3 of the expected (best-estimate) depth and above 3 sigma; fail: under 1/3 of it at more than 3 sigma;
otherwise unmeasured; discovery-vetting-tests/prereg/02_new_tests.yaml, project files). It sets no threshold.

The chance of a pass assumes the dip is on the star, the expected depth is right, and the noise estimate holds:
measured mean ~ Normal(expected, noise of the in-dip minus out-of-dip difference). It is a rough guide, not a test result.

Run from the repository root:  python3 docs/gaia_dr4_n6_windows/case_forecasts.py
"""
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DR3_END_UTC = '2017-05-28T08:44'   # Gaia DR3 epoch photometry ends here; later snapshots were never published
CASES = ('Graze', 'Metronome', 'Trinity', 'Ember')   # Goliath, Sprint and Stowaway already had this forecast


def norm_sf(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def main():
    summ = list(csv.DictReader(open(os.path.join(HERE, 'n6_summary.csv'))))
    wins = list(csv.DictReader(open(os.path.join(HERE, 'n6_windows.csv'))))
    for name in CASES:
        rows = [r for r in summ if r['code_name'] == name]
        case = rows[0]['case']
        out = {'case': case, 'code_name': name, 'made': '2026-11-28',
               'source': 'docs/gaia_dr4_n6_windows/n6_windows.csv and n6_summary.csv (PR #173)',
               'rule': 'N6 (frozen 26 Nov 2026): pass if the in-dip snapshots show >= 2/3 of the expected TESS '
                       'depth at > 3 sigma; fail if they show < 1/3 of it at > 3 sigma; otherwise unmeasured',
               'dips': []}
        for s in rows:
            snaps = [w for w in wins if w['case'] == case and w['signal'] == s['signal'] and w['status'] == 'in_dip']
            # n6_summary's mean_depth_in_dip_ppm is the cautious one: the smallest depth the timing range allows
            low = float(s['mean_depth_in_dip_ppm'])
            exp = sum(float(w['expected_depth_ppm']) for w in snaps) / len(snaps)
            sig = low / float(s['snr_full_depth'])
            pass_line = max(2 / 3 * exp, 3 * sig)
            out['dips'].append({
                'signal': s['signal'],
                'n_gaia_looks_dr4': int(s['n_snapshots_dr4']),
                'n_in_dip': len(snaps),
                'n_in_dip_after_dr3': sum(w['obs_utc'] > DR3_END_UTC for w in snaps),
                'snapshots_utc': [w['obs_utc'] for w in snaps],
                'expected_depth_each_pct': [round(float(w['expected_depth_ppm']) / 1e4, 2) for w in snaps],
                'expected_mean_depth_pct': round(exp / 1e4, 2),
                'expected_mean_depth_low_pct': round(low / 1e4, 2),
                'tess_full_depth_pct': round(float(s['depth_ppm']) / 1e4, 2),
                'snapshot_noise_pct': round(float(s['snapshot_noise_ppm']) / 1e4, 2),
                'noise_of_mean_difference_pct': round(sig / 1e4, 2),
                'snr_full_depth_low': float(s['snr_full_depth']),
                'pass_line_pct': round(pass_line / 1e4, 2),
                'fail_line_pct': round(exp / 3 / 1e4, 2),
                'missing_dip_can_fail': 3 * sig < exp / 3,
                'chance_of_pass_if_dip_is_on_star': round(norm_sf((pass_line - exp) / sig), 2),
                'chance_of_pass_if_dip_is_on_star_low': round(norm_sf((pass_line - low) / sig), 2),
                'timing_half_window_min': float(s['max_half_window_min']),
                'dip_length_h': float(s['t14_h']),
                'forecast': s['forecast'],
            })
        path = os.path.join(ROOT, 'cases', case, 'predictions', 'gaia_dr4_snapshots.json')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as f:
            json.dump(out, f, indent=1)
            f.write('\n')
        print(path)
        for d in out['dips']:
            print('  ', {k: v for k, v in d.items() if k not in ('snapshots_utc', 'expected_depth_each_pct')})


if __name__ == '__main__':
    main()
