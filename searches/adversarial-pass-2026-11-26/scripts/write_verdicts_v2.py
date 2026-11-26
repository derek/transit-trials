"""Second, calibrated set of rows. The first run (write_verdicts.py) quoted white-noise error bars for the
pixel-level numbers; those rows are marked superseded here and re-issued with null-phase scatter."""
import sys, subprocess, json, os; sys.path.insert(0,'/mnt/project-files/shared-data')
import verdicts as vd
import os; MODEL=os.environ['RUN_MODEL']   # exact model id, recorded per docs/MODELS.md (kept in provenance.json)
FIRST='2026-11-26_adversarial-pass-2026-11-26_e367f7'
for t in ('pixel.aperture_growth','pixel.neighbour_aperture','pixel.faint_neighbour','vet.season_snr'):
    vd.supersede('White-noise error bars and unbinned first pass; re-issued with null-phase scatter and a robust sector average (run adversarial-pass-2026-11-26-v2)',
                 run_id=FIRST,test=t,by=MODEL)
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data'); R=json.load(open(os.path.join(D,'results.json')))['aperture']
sha=subprocess.run(['git','rev-parse','--short','HEAD'],capture_output=True,text=True).stdout.strip()
run=vd.Run(sample='adversarial-pass-2026-11-26-v2', code_version=f'searches/adversarial-pass-2026-11-26/scripts/apcal.py@{sha}+uncommitted;model={MODEL}',
           threshold_version='none (new checks; errors = scatter over 8-9 transit-free phases)', source='searches/adversarial-pass-2026-11-26/data/results.json')
def conc(tic,sig,extra=''):
    c=R[str(tic)]['concentration']; a=R[str(tic)]
    run.add(tic,'pixel.aperture_growth','info',value=c['real'],signal_id=sig,
        reason=f"real {c['real']:.2f}; planted on target {c['planted_on_target'][0]:.2f} +- {c['planted_on_target'][1]:.2f}, 1 px away {c['planted_1px'][0]:.2f} +- {c['planted_1px'][1]:.2f}, 2 px {c['planted_2px'][0]:.2f} +- {c['planted_2px'][1]:.2f}. {len(a['sectors_used'])} sectors, blank (unmeasured) {a['blank_sectors']}. Dip S/N by null scatter at r=1 px: {a['snr_by_null_scatter']['1.0']}. {extra}".strip())
def nbr(tic,sig,name):
    n=R[str(tic)]['neighbour_circles'][name]
    run.add(tic,'pixel.neighbour_aperture','info',value=n['real'],signal_id=sig,
        reason=f"{name}\": {n['real']:.2f} e/s missing (null scatter {n['null_std']:.2f}); {n['expected_if_dip_on_target']:.2f} expected from the target's wing; about {n['expected_if_dip_on_this_star']:.1f} if this star were the source")
s='P=13.174281d'; z=R['235057120']['zones_e_s']
conc(235057120,s,f"Unexplained: {z['real']['east']:.2f} e/s (null scatter {z['null_phase_std']['east']:.2f}) missing 31-75\" east vs {z['real']['west']:.2f} west and {z['real']['south']:.2f} south; no Gaia star brighter than G 21 there.")
for n in ('G15.9@60','G12.9@44','G18.9@43'): nbr(235057120,s,n)
run.add(235057120,'pixel.faint_neighbour','pass',value=0,threshold='0 able stars left unexcluded',signal_id=s,
        reason='G 15.9@60" excluded by its own circle (0.01 +- 0.13 e/s vs 2.7); G 12.9@44" and G 18.9@43" hold only the target\'s wing; dip core 2.51 e/s (null scatter 0.31) within 32" of the target; G 18.2@90" lies outside it')
s='P=3.672716d'; conc(384482338,s)
se=R['384482338']['seasons_r1px']; mn=min(v['snr'] for v in se.values())
run.add(384482338,'vet.season_snr','pass',value=round(mn,1),threshold='> 2',signal_id=s,reason='Own photometry of the raw images (not QLP), 1 px circle, errors from 9 transit-free phases: seasons '+', '.join(f"{k} {v['snr']:.1f}" for k,v in se.items()))
conc(402710280,'P=36.33986d','Sector 66 dip sits on scattered light.')
conc(193980106,'t=3575.8466BTJD s83','Single sector; planted at 8 other times in the sector.')
s='P=11.718161d'; conc(38699429,s)
for n in R['38699429']['neighbour_circles']: nbr(38699429,s,n)
print(run.run_id, run.flush())
