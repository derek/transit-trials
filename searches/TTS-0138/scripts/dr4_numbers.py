"""What Gaia DR4 could see for TOI-1434.01: the speed swing (K) and the star's sky wobble for a companion on the
dip's 29.87-day orbit, for a brown-dwarf limit (13 Jupiter masses), the smallest star (0.08 solar masses) and NASA's
predicted planet mass (6.4 Earth masses). Circular orbit, edge-on (the dips say near edge-on).
Star mass range 0.85-0.95 solar (TIC 0.94 +- 0.13; a K0 dwarf of 0.74 solar radii). Run from the repository root."""
import json, numpy as np
G=6.674e-11; MS=1.989e30; MJ=1.898e27; ME=5.972e24; AU=1.496e11; DAY=86400
gaia=json.load(open('searches/TTS-0138/data/gaia_dr3_row.json'))
P=29.871853; plx=float(gaia['parallax'])
out=dict(case='TTC-0040', tic=138588540, gaia_dr3=str(gaia['source_id']), P_days=P, plx_mas=plx, dist_pc=1000/plx,
         G=float(gaia['phot_g_mean_mag']),
         dr3={k: gaia.get(k) for k in ['ruwe','ipd_frac_multi_peak','non_single_star','astrometric_excess_noise',
              'astrometric_excess_noise_sig','rv_nb_transits','rv_amplitude_robust','rv_chisq_pvalue','radial_velocity',
              'radial_velocity_error','duplicated_source']},
         inputs_source='searches/TTS-0138/data/gaia_dr3_row.json (Gaia DR3 via lc.gaia_for_tic); period: ExoFOP TOI list')
for M1 in (0.85,0.95):
    r={}
    for name,m2 in [('6.4ME',6.4*ME),('13MJ',13*MJ),('0p08',0.08*MS)]:
        Mt=M1*MS+m2
        a=(G*Mt*(P*DAY)**2/(4*np.pi**2))**(1/3)
        K=(2*np.pi*G/(P*DAY))**(1/3)*m2/Mt**(2/3)
        wob=a*m2/Mt/AU*plx*1000      # micro-arcseconds
        r[f'K_{name}_ms']=K; r[f'wobble_{name}_uas']=wob
    r['a_au']=a/AU
    out[f'M1_{M1}']=r
json.dump(out,open('cases/TTC-0040/predictions/gaia_dr4.json','w'),indent=1)
print(json.dumps(out,indent=1))
