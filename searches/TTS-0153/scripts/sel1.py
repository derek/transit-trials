import pyarrow.parquet as pq, pyarrow as pa, glob, pandas as pd, numpy as np
from concurrent.futures import ThreadPoolExecutor
cols=['source_id','solution_type','significance','ra','dec','parallax','parallax_error','pmra','pmdec','period','period_error','eccentricity','inclination','inclination_error','semi_major_axis','semi_major_axis_error','ref_flux_g','t_periastron','arg_periastron','mass_function','flags']
def rd(f):
    t=pq.read_table(f,columns=cols).to_pandas()
    return t[t.solution_type.isin(['Orbital','AstroSpectroSB1','AstroSpectroSB2','OrbitalTargetedSearch','OrbitalTargetedSearchValidated'])|t.solution_type.str.startswith('Orbital')]
with ThreadPoolExecutor(8) as ex: d=pd.concat(ex.map(rd,sorted(glob.glob('nss/*.parquet'))))
print(len(d)); print(d.solution_type.value_counts())
print(d[['period','inclination','semi_major_axis','ref_flux_g','significance']].describe())
d.to_parquet('astro_orbits.parquet')
