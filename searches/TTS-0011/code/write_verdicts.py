import sys, pandas as pd, numpy as np
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
MAP = {  # outcome column -> (verdicts test, value column, threshold text)
 'E_snr': ('vet.snr', 'snr', '>= 7'), 'E_oddeven': ('vet.odd_even', 'oe_sig_scatter', '< 3 sigma (scatter errors)'),
 'E_sec05': ('vet.secondary', 'sec05_sig', '< 3 sigma'), 'E_sec_any': ('vet.secondary_any', 'sec_best_sig', '< 5 sigma'),
 'E_oot': ('vet.oot_chi2', 'oot_chi2', '< 3'), 'E_single': ('vet.single_event', 'max_ev_frac', '< 0.3'),
 'E_dmm': ('vet.consistency', 'dmm', '> 0.5'), 'E_ntr': ('vet.transit_count', 'ntr', '>= 3'),
 'E_size_leo': ('vet.size', 'rp_re', '< 22.4 Re (LEO)'), 'E_duration': ('vet.duration', 'dur_ratio', '0.25-2'),
 'E_vshape': ('vet.vshape', 'shape_edge_over_cen', '>= 0.5'), 'E_centroid': ('vet.centroid_ffi', 'cen_sig', '< 3 sigma'),
 'E_spoc_centroid': ('spoc.centroid', 'spoc_cen_sig', '< 3 sigma'), 'E_spoc_ghost': ('spoc.ghost', 'spoc_ghost', '<= 4'),
 'E_spoc_oddeven': ('spoc.odd_even', 'spoc_oe', '<= 5'), 'E_spoc_secondary': ('spoc.secondary', 'spoc_ws_maxmes', '<= 7.1'),
 'E_ephem_match': ('novelty.ephem_match', None, 'no match'),
 'N2a_gaia_eb_neighbour': ('gaia.eb_neighbour', None, 'no match'), 'N2b_gaia_eb_target': ('gaia.eb_target', None, 'no match'),
 'N3a_gaia_rv_katz': ('gaia.rv_katz', 'rv_chisq_pvalue', 'Katz 2023 cut'), 'N3b_gaia_rv_scatter': ('gaia.rv_scatter', 'rv_scatter', '<= 8.4157 km/s'),
 'N4b_ruwe': ('gaia.ruwe', 'ruwe', '<= 1.5754'), 'N4c_ipd_multi_peak': ('gaia.ipd_multi_peak', 'ipd_frac_multi_peak', '<= 16'),
 'N4d_ipd_harmonic': ('gaia.ipd_harmonic', 'ipd_gof_harmonic_amplitude', '<= 0.0937'),
 'N1_crowding_slope': ('vet.crowding_slope', 'n1_z', '<= 3.479'), 'N1b_sector_depth_scatter': ('vet.sector_depth_scatter', 'n1b_chi2', '<= 19.33'),
 'N5_ellipsoidal_mass': ('stellar.ellipsoidal', 'ell_z', 'z <= 1.567 or M2 <= 0.08 Msun')}
A = pd.concat([pd.read_csv('/tmp/vt/data/merged_dev.csv').query("split=='dev'"), pd.read_csv('/tmp/vt/data/merged_holdout.csv').query("split=='holdout'")])
run = vd.Run(sample='toi-answer-key-vetting-study', data_kind='control', threshold_version='vetting_tests_prereg_v1',
             code_version='discovery-vetting-tests/code@2026-11-26;model=claude-opus-5-5', source='discovery-vetting-tests/data/merged_*.csv')
n = 0
for _, r in A.iterrows():
    sig = f'P={r.P_fit:.5f}d'
    lab = f"TOI-{r.TOI} {r['TFOPWG Disposition']} ({r.subtype}), {r.split} half"
    for col, (test, vcol, thr) in MAP.items():
        out = r[col]
        val = (r[vcol] if vcol else (1.0 if out == 'fail' else 0.0)) if out != 'unmeasured' else None
        if out == 'pass' and (val is None or val != val): val = 0.0 if vcol is None else None
        if out == 'pass' and val is None: out = 'unmeasured'
        run.add(int(r.tic), test, out, value=val, threshold=thr, signal_id=sig, reason=lab); n += 1
print(n); print(run.flush() if run.rows else 'flushed'); print(run.written[:3], len(run.written))
