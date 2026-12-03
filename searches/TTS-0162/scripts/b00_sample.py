"""Gaia B15b sample (TTS-0162). Reads the whole DR4 nss_two_body_orbit bulk table (1,788 Parquet files, 2.5 GB,
https://cdn.gea.esac.esa.int/Gaia/gdr4/Non-single_stars/NssTwoBodyOrbit/, downloaded with 16 parallel curls in ~50 s
into dr4orb/) and keeps speed-only orbits (SB1, AstroSpectroSB1) with 0.5 <= P < 30 d, K/sigma_K >= 5, mass function
f = 1.0361e-7 (1-e^2)^1.5 K^3 P < 3.85e-4 Msun (minimum companion mass under ~80 Jupiter masses for a 1 Msun host),
not on Gaia's own RV planet list (Gaia-RVOI, searched in TTS-0161). Then: the same stars with a DR4 eclipse solution
(EclipsingBinary / EclipsingSpectroSB1) and its period ratio. Writes data/b15b_sb1_lowmass.csv.gz,
data/b15b_sb1_with_gaia_eb.csv."""
import glob, pandas as pd, pyarrow.parquet as pq
cols = ['source_id', 'solution_type', 'significance', 'period', 'period_error', 't_periastron', 't_periastron_error',
        'eccentricity', 'arg_periastron', 'semi_amplitude_primary', 'semi_amplitude_primary_error',
        'center_of_mass_velocity', 'rv_n_good_obs_primary', 'flags', 'ra', 'dec', 'pmra', 'pmdec', 'parallax']
F = sorted(glob.glob('dr4orb/*.parquet'))
sb = pd.concat(pq.read_table(f, columns=cols, filters=[('solution_type', 'in', ['SB1', 'AstroSpectroSB1'])]).to_pandas() for f in F)
e = sb.eccentricity.fillna(0); sb['fm'] = 1.0361e-7 * (1 - e**2)**1.5 * sb.semi_amplitude_primary**3 * sb.period
rv = pd.read_parquet('/mnt/project-files/discovery-gaia-dr4/data/GaiaExoplanetCandidates.parquet')
s = sb[(sb.period >= 0.5) & (sb.period < 30) & (sb.fm < 3.85e-4) & (sb.semi_amplitude_primary / sb.semi_amplitude_primary_error >= 5)]
s = s[~s.source_id.isin(rv.source_id)].copy(); s.to_csv('b15b_sb1_lowmass.csv.gz', index=False)
eb = pd.concat(pq.read_table(f, columns=['source_id', 'solution_type', 'period', 'significance'],
               filters=[('solution_type', 'in', ['EclipsingBinary', 'EclipsingSpectroSB1'])]).to_pandas() for f in F)
m = s.merge(eb[eb.source_id.isin(set(s.source_id))].rename(columns={'period': 'eb_period', 'solution_type': 'eb_type', 'significance': 'eb_sig'}), on='source_id')
m['ratio'] = m.eb_period / m.period; m.to_csv('b15b_sb1_with_gaia_eb.csv', index=False)
print(len(sb), len(s), m.source_id.nunique(), ((m.ratio - 1).abs() < 0.01).sum())
