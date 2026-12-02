"""Edge-on cut on the DR4 astrometric orbits written by sel1.py (astro_orbits.parquet) -> edgeon.parquet (192,807)."""
import pandas as pd, numpy as np
d = pd.read_parquet('astro_orbits.parquet')
m = (d.solution_type.isin(['Orbital', 'AstroSpectroSB1']) & d.period.between(10, 1000) & (d.parallax > 5 * d.parallax_error)
     & (abs(d.inclination - 90) < 10) & (d.significance > 10))
e = d[m].copy(); e['a1au'] = e.semi_major_axis / e.parallax; e['A'] = e.a1au / (e.period / 365.25) ** (2 / 3)
print(len(e)); e.to_parquet('edgeon.parquet')
