"""Step 2: fetch every Gaia DR4 row for the stars of the 14 pairs whose first star has two full orbits
(OrbitalAlternativeMultiple), plus Gaia DR3's orbit rows (was the orbit already public in DR3?)."""
import json, sys
sys.path.insert(0, 'scripts')
from common import tap

pairs = [p for p in json.load(open('data/pairs_real.json')) if p['m_type'] == 'OrbitalAlternativeMultiple']
ids = sorted({p['m_id'] for p in pairs} | {p['t_id'] for p in pairs})
inl = '(' + ','.join(ids) + ')'
out = {'pairs': pairs, 'sources': {}}
for key, q in {
    'gaia_source': f"SELECT source_id,ra,dec,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe,radial_velocity,radial_velocity_error,ipd_frac_multi_peak,astrometry_origin FROM gaiadr4.gaia_source WHERE source_id IN {inl}",
    'two_body': f"SELECT source_id,solution_type,period,period_error,eccentricity,inclination,semi_major_axis,semi_major_axis_error,semi_amplitude_primary,center_of_mass_velocity,center_of_mass_velocity_error,parallax,parallax_error,pmra,pmra_error,pmdec,pmdec_error,significance,gof,efficiency,flags FROM gaiadr4.nss_two_body_orbit WHERE source_id IN {inl}",
    'multiple': f"SELECT source_id,solution_type,period,period_error,eccentricity,inclination,semi_major_axis,semi_major_axis_error,period2,period2_error,eccentricity2,inclination2,semi_major_axis2,semi_major_axis2_error,parallax,parallax_error,pmra,pmra_error,pmdec,pmdec_error,significance,astrometric_jitter,rv_used,flags FROM gaiadr4.nss_multiple_orbits WHERE source_id IN {inl}",
    'masses': f"SELECT source_id,combination_method,m1,m1_lower,m1_upper,m1_ref,m2,m2_lower,m2_upper,flag FROM gaiadr4.nss_masses WHERE source_id IN {inl}",
    'rvs': f"SELECT source_id,rv_nb_transits,rv_nb_deblended_transits,radial_velocity_single,radial_velocity_single_error,has_systemic_rv,radial_velocity_sys,radial_velocity_sys_error,scan_angle_signal_significance,scan_angle_signal_amplitude,rv_amplitude_robust,rv_uwe FROM gaiadr4.all_source_rvs WHERE source_id IN {inl}",
    'dr3_two_body': f"SELECT source_id,nss_solution_type,period,significance FROM gaiadr3.nss_two_body_orbit WHERE source_id IN {inl}",
    'dr4_eclipsing': f"SELECT source_id FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN {inl}",
}.items():
    try:
        rows, src = tap(q)
        out[key] = rows; out['sources'][key] = src
    except Exception as e:      # noqa: BLE001
        out[key] = None; out['sources'][key] = f'unmeasured: {e}'[:300]
    print(key, None if out[key] is None else len(out[key]), out['sources'][key])
json.dump(out, open('data/fourteen_rows.json', 'w'), indent=1)
