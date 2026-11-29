"""Eclipse times: measured (step-2 timing of each window, timing_search.py) and the main model's, split into the
light-travel part (the pair's distance from us changing as it circles the system centre) and the rest (the third
star's pull changing the pair's orbit). Output: ../data/eclipse_times.csv, ../data/timing_split.json"""
from common import *
import timing_search as S, pandas as pd
p = json.load(open(BEST)); q = [p[n] for n in N]
to = m.conj(q)[0]; R, V, Z, VZ, d = PD.states(q, m.cen)
k = m.k+0.5*m.typ; lin = np.polyfit(k, to, 1)
oc_model = (to-np.polyval(lin, k))*1440; oc_meas = (S.tmeas-np.polyval(lin, k))*1440
ltt = -Z/PD.C*1440; ltt = ltt-np.polyval(np.polyfit(k, ltt, 1), k)
dyn = oc_model-ltt
df = pd.DataFrame(dict(window=np.arange(len(m.cen)), kind=np.where(m.typ == 0, 'primary', 'secondary'), sector=m.sec, cycle=k, t_btjd=S.tmeas, err_min=S.emeas*1440,
                       oc_measured_min=oc_meas, oc_model_min=oc_model, light_travel_part_min=ltt, gravity_part_min=dyn, resid_min=oc_meas-oc_model))
df.to_csv(os.path.join(DATA, 'eclipse_times.csv'), index=False, float_format='%.6f')
out = dict(made_by='cases/TTC-0002/orbit-model/scripts/timing_table.py', ephemeris=dict(P=lin[0], T0_cycle0=lin[1]),
           total_half_range_min=float(np.ptp(oc_model)/2), light_travel_half_range_min=float(np.ptp(ltt)/2), gravity_half_range_min=float(np.ptp(dyn)/2),
           resid_rms_min=float(np.sqrt(np.mean(df.resid_min**2))), median_err_min=float(np.median(df.err_min)), n=len(df))
# smooth model curve: every primary eclipse from 2018 to 2028 (same ephemeris), for the figure and the forecast
cen0 = m.cen.copy(); kk = np.arange(np.floor((1380-lin[1])/lin[0]), np.ceil((4950-lin[1])/lin[0])); m.cen = lin[1]+kk*lin[0]
toc = m.conj(q)[0]; Rr, Vv, Zc, VZc, _ = PD.states(q, m.cen); m.cen = cen0
c_oc = (toc-np.polyval(lin, kk))*1440; c_lt = -Zc/PD.C*1440
c_lt = c_lt-np.polyval(np.polyfit(k, -Z/PD.C*1440, 1), kk)
pd.DataFrame(dict(cycle=kk, t_btjd=toc, oc_model_min=c_oc, light_travel_part_min=c_lt, gravity_part_min=c_oc-c_lt)).to_csv(os.path.join(DATA, 'timing_model_curve.csv'), index=False, float_format='%.6f')
json.dump(out, open(os.path.join(DATA, 'timing_split.json'), 'w'), indent=1); print(out)
