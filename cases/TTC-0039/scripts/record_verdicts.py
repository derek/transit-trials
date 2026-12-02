"""Write the verdicts rows for TOI-173.01 (TIC 270341214) into the shared verdicts table (docs/verdicts.md).
Quick tests from the DIPLO 0.2.0 run (diplo/results.json), deep tests and TRICERATOPS from data/deep_spoc.json.
Usage: python cases/TTC-0039/scripts/record_verdicts.py   (from the repository root)"""
import json
from transit import record
from transit.outcome import Check

TIC = 270341214
F = 'cases/TTC-0039'
res = json.load(open(f'{F}/diplo/results.json'))
s = res['signals'][0]
sig = f"P={s['vet']['P']:.5f}d"
deep = json.load(open(f'{F}/data/deep_spoc.json'))
rec = record.Recorder(sample='toi-dr4-prep-TOI-173', threshold_version='periodic_gates_v7;deep_tests_v8', model='claude-opus-5-5',
                      source=f'{F}/diplo/results.json;{F}/data/deep_spoc.json')
rec.screened(TIC, 1, s['vet'].get('sde'))
rec.checks(TIC, sig, [Check(c['test'], c['outcome'], c['value'], c.get('cut') or '', c.get('reason') or '', extra=c.get('extra') or {})
                      for c in s['checks']])
rec.checks(TIC, sig, [Check(c['test'], c['outcome'], c['value'], c.get('cut') or '', c.get('reason') or '', extra=c.get('extra') or {})
                      for c in deep['checks']])
rec.verdict(TIC, sig, 'info',
            'Weak candidate (case TTC-0039, Limbo): quick tests size (8.8 Re > 8), flatness and one-dip share, and LEO-Vetter '
            'odd/even flag fail on the detrended light curve, whose dip (3,030 ppm) is about half the undetrended per-dip depth '
            '(4,000-5,800 ppm, data/per_dip.json) where odd and even dips match; TRICERATOPS FPP mean 0.0019 over 20 runs '
            '(range 3e-7 to 0.013), NFPP 0; Gaia DR3 speeds rule out a star orbiting the target at this period (data/gaia_rv_check.json).')
print(rec.flush())
