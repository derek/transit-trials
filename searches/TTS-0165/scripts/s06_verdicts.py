"""Verdict rows (one per star and test) for the 15 leads. Needs TT_MODEL. Run from the search folder."""
import os, sys, json, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
from transit import record
MODEL = os.environ.get('TT_MODEL') or sys.exit('set TT_MODEL')
D = pd.read_csv('data/leads.csv').set_index('tic'); PIX = {}
for t in (127495746, 192198579, 165428213, 53417999, 128720791):
    PIX[t] = json.load(open(f'data/pixel_{t}.json'))
SAMPLE, TV = 'gaia-dr4-edgeon-orbits-s1', 'periodic_gates_v8 (unchanged); gaia-period-chance-triage-TTS-0165'
src = 'searches/TTS-0165/README.md'
rec = record.Recorder(SAMPLE, TV, MODEL, data_kind='real', source=src, vd=vd)
KNOWN = {127495746: ('fail', 'already in the CDIPS Year-1 candidate eclipsing-binary table (J/MNRAS/511/4285, 0.38"); HD 63486, a chemically peculiar star'),
         128720791: ('fail', 'already a known double-lined spectroscopic binary: Gaia DR3 SB2 orbit (I/357/tbosb2) and LAMOST SB2 candidate tables; its eclipses were not in the lists checked'),
         53417999: ('pass', 'in Gaia DR3 as a pulsating-star variable (VSX row from Gaia classifier); no eclipsing-binary listing found; eclipses not catalogued'),
         165428213: ('pass', 'no listing, no star-specific paper found (3 generic catalogue papers); VizieR all-catalogue cone not measured'),
         192198579: ('pass', 'no listing or star-specific paper found (Gaia DR3 multiplicity overview only); VizieR all-catalogue cone not measured')}
for t, r in D.iterrows():
    t = int(t); sid = f'P={r.dip_spacing_d:.4f}d'
    rec.run.add(t, 'search.screened', 'info', value=float(r.chance_p_real), reason=f'chance test at Gaia period: real-sky p={r.chance_p_real:.3f}, upside-down p={r.chance_p_upside_down:.3f} (150 decoy periods each)', signal_id=sid)
    rec.run.add(t, 'vet.transit_count', 'pass' if r.n_eclipses_3sigma >= 3 else 'fail', value=float(r.n_eclipses_3sigma), threshold='>=3 eclipses at 3 sigma', signal_id=sid)
    rec.run.add(t, 'vet.secondary', 'info', value=float(r.sec_phase05_pct), threshold='percent depth at phase 0.5 of the fitted spacing', signal_id=sid)
    rec.run.add(t, 'gaia.eb_neighbour', 'info', value=float(r.dr3_eb_within_120), reason='Gaia DR3 eclipsing-binary rows within 120" (ESA TAP; Heidelberg copy refused the query on 4 Dec)', signal_id=sid)
    if t in PIX:
        h = PIX[t]['host']
        o = {'pass': 'pass', 'fail': 'fail'}.get(h['outcome'], 'unmeasured')
        rec.run.add(t, 'pixel.host', o, value=h['value'] if isinstance(h['value'], (int, float)) else None, threshold=h['cut'], reason=h['reason'], signal_id=sid)
        rec.run.add(t, 'pixel.faint_neighbour', 'info', value=float(r.max_neighbour_light_share), reason='largest share of the light held by any Gaia DR3 neighbour within 63" (a neighbour can only cause a dip up to its share)', signal_id=sid)
        o, why = KNOWN[t]
        rec.run.add(t, 'novelty.known_object', o, value=float(r.dip_spacing_d), threshold='TESS EB catalogue, VSX, TOI/CTOI/TCE (TTS-0152) + SIMBAD/ADS/VizieR look-up (this run)', reason=why, signal_id=sid)
        if t in (165428213, 53417999):
            rec.unmeasured(t, 'fpp.triceratops', 'not run: about 70 min per star on the local machine, over this run\'s time box; a 2% deep eclipse is also stellar-sized, so the planet score would need care. Queued for a follow-up run', signal_id=sid)
    if t == 165428213: txt = 'Holds up so far (lead, needs more checks): 3 eclipses at Gaia period, target star dims, no known source; not a candidate'
    elif t == 53417999: txt = 'Holds up so far (lead, needs more checks): known pulsating star with 2.2% dips every Gaia orbit; downgraded: pulsation could confuse'
    elif t in KNOWN and KNOWN[t][0] == 'fail': txt = 'Known: ' + KNOWN[t][1][:150]
    elif t == 192198579: txt = 'Not settled: pixel test control failed and a G=12.1 neighbour 13" away holds 13% of the light; stays a lead at most'
    else: txt = 'Not supported: fails the triage rule (dip at Gaia period could be chance, or the upside-down sky matches too, or fewer than 3 eclipses)'
    rec.verdict(t, sid, 'info', txt)
print(rec.flush())
