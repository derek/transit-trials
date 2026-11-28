"""Blind Gaia DR4 expectations (Gaia focus A1, 28 Nov 2026). Inputs: Gaia DR3 rows via lc.gaia_for_tic
(saved in gaia_dr3.json) and each case's own period/depth/star mass (quoted with its source)."""
import json, math, sys, os
G = json.load(open(sys.argv[1])); OUT = sys.argv[2]
MJ_MSUN = 1/1047.6
def a_au(P_d, Mtot): return ((P_d/365.25)**2*Mtot)**(1/3)
def K_kms(P_d, M1, m2):  # edge-on, circular
    Pyr=P_d/365.25; return 29.78*(m2)/((M1+m2)**(2/3))/Pyr**(1/3)  # km/s; 29.78 km/s = Earth orbital speed
def wobble_mas(P_d, M1, m2, plx): return a_au(P_d, M1+m2)*m2/(M1+m2)*plx
def sig_fov(r):  # per-snapshot (field-of-view transit) G scatter, from DR3 mean flux error
    return r['phot_g_mean_flux_error']/r['phot_g_mean_flux']*math.sqrt(r['phot_g_n_obs'])*math.sqrt(9)/math.sqrt(9)/3.0
PL = {  # name: case, P days, depth ppm, err ppm, Mstar, source of numbers
 'Duet':('TTC-0008',3.182785,457,42,0.61,'searches/TTS-0010/data/vet_B_tc.json, searches/TTS-0010/data/star.json'),
 'Marathon':('TTC-0009',27.484,1442,118,1.7,'cases/TTC-0009/data/basic.json, data/star.json'),
 'Scorch':('TTC-0011',11.2432,437,48,1.0,'cases/TTC-0011/data/basic.json, data/star.json'),
 'Solo':('TTC-0012',131.0,6780,None,1.0,'cases/TTC-0012/data/fit.json (period 118 to 166 days)'),
 'Pebble':('TTC-0013',13.1743,585,54,0.81,'cases/TTC-0013/data/basic.json, data/star.json'),
 'Shadow':('TTC-0014',11.1827,1546,113,1.09,'cases/TTC-0014/data/basic.json, data/star.json'),
 'Blaze':('TTC-0015',6.1682,2556,207,2.4,'cases/TTC-0015/data/basic.json, data/star.json'),
 'Coinflip':('TTC-0017',2.68122,603,35,1.45,'cases/TTC-0017/data/heldout.json, data/star.json'),
 'Dusk':('TTC-0021',3.6727,3421,223,1.6,'cases/TTC-0021/data/basic.json, data/star.json'),
 'Outpost':('TTC-0022',36.33986,1938,69,0.84,'searches/TTS-0010/data/vet_A_tc.json, searches/TTS-0010/data/star.json'),
 'Goliath':('TTC-0023',2.12390,10760,190,1.2,'searches/TTS-0041/data/deep_info/93622019.json (star mass from its 1.22 solar radii, F type)'),
 'Sprint':('TTC-0024',1.47422,13780,340,0.85,'searches/TTS-0041/data/deep_info/445886244.json (star mass for a 5,100-5,200 K dwarf)'),
}
res = {}
for n,(case,P,d,e,M,src) in PL.items():
    r = G[n]; s = sig_fov(r)*1e6
    lo = (d-2*e if e else d*0.8)*0.9; hi = (d+2*e if e else d*1.2)*1.1
    res[n] = dict(case=case, gaia_dr3=str(r['source_id']), tic=r['tic'], P_days=P, depth_ppm=d, depth_err_ppm=e, Mstar=M,
      inputs_source=src, plx_mas=r['parallax'], G=r['phot_g_mean_mag'], ruwe_dr3=r['ruwe'], nss_dr3=r['non_single_star'],
      grvs=r['grvs_mag'], rv_nb_transits=r['rv_nb_transits'], rv_amplitude_robust_dr3=r['rv_amplitude_robust'],
      dr3_epoch_photometry_public=bool(r['has_epoch_photometry']),
      wobble_13MJ_uas=1e3*wobble_mas(P,M,13*MJ_MSUN,r['parallax']), K_13MJ_kms=K_kms(P,M,13*MJ_MSUN),
      wobble_0p08_uas=1e3*wobble_mas(P,M,0.08,r['parallax']), K_0p08_kms=K_kms(P,M,0.08),
      gaia_depth_range_ppm=[lo,hi], snapshot_noise_ppm=s, snr_one_snapshot=d/s,
      method="wobble = a*m2/(M1+m2)*parallax; K edge-on circular; snapshot noise = DR3 phot_g_mean_flux_error/flux*sqrt(n_obs)/3 (about 9 CCD looks per snapshot; inflated by any real variability); Gaia depth range = TESS depth +-2 sigma, widened 10% each way for the G-band vs TESS-band difference")
    print(f"{n:9s} G{r['phot_g_mean_mag']:.1f} ruwe {r['ruwe']:.2f} w13 {res[n]['wobble_13MJ_uas']:.1f}uas K13 {res[n]['K_13MJ_kms']:.2f} K08 {res[n]['K_0p08_kms']:.1f} w08 {res[n]['wobble_0p08_uas']:.0f}uas depth {lo:.0f}-{hi:.0f} snap {s:.0f} snr {d/s:.1f}")
json.dump(res, open(OUT,'w'), indent=1)
