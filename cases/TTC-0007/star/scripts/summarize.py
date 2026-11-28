import json, numpy as np
from scipy.stats import chi2
fl=json.load(open('flares_5.0.json')); px=json.load(open('flarepix.json'))
tic=json.load(open('tic.json')) if False else None
Tmag=15.2697; d_pc=1000/17.417658899529695
F=4.03e-6*10**(-0.4*Tmag)   # erg/s/cm2, TESS zero point (Sullivan+2015)
LT=4*np.pi*(d_pc*3.0857e18)**2*F
expo=sum(fl['expo'].values())
rows=[]
for e,p in zip(fl['real'],[x for x in px if x['kind']=='real']):
    assert abs(e['t']-p['t'])<1e-3
    cls='on target' if p['offset_pix']<=1.0 and p['maxpix_sig']>=5 else ('off target' if p['offset_pix']>=1.9 else 'unclear')
    rows.append(dict(sector=e['sector'],btjd=round(e['t'],4),cadence_min=e['cad_min'],peak_pct=round(100*e['peak'],1),peak_sigma=round(e['peak_sig'],1),
        ed_s=round(e['ed_s'],0),energy_erg=float('%.2g'%(e['ed_s']*LT)),pixel_offset=p['offset_pix'],pixel_sigma=p['maxpix_sig'],where=cls))
on=[r for r in rows if r['where']=='on target']
n=len(on)
lo,hi=chi2.ppf(0.05,2*n)/2, chi2.ppf(0.95,2*(n+1))/2
big=[r for r in on if r['energy_erg']>=1e32]
out=dict(L_TESS_erg_s=float('%.3g'%LT),exposure_days=round(expo,1),n_events_real=len(rows),n_events_inverted=len(fl['inv']),n_on_target=n,
  rate_on_target_per_day=n/expo, rate_90pct=[lo/expo,hi/expo], n_on_target_ge_1e32=len(big), events=rows,
  rule='single cadence >5 sigma above a 6-h running median of PDCSAP (quality 0 or 512 only), transits masked; same rule on the flipped light curve gives the false-alarm count; pixel check on TESScut 11x11 difference image (event frame minus median of frames 3-12 cadences either side)')
json.dump(out,open('flare_summary.json','w'),indent=1)
print(json.dumps({k:v for k,v in out.items() if k!='events'},indent=1))
for r in rows: print(r)
