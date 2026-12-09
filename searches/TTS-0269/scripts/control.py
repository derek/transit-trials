"""Field control: Gaia DR4 two-body orbit solutions of the same types in one block of the sky (healpix-ordered source_id range),
not chosen for planets. Used for the chance rate of 'tilted' pairs."""
import io, requests, pandas as pd
q = ("SELECT TOP 40000 source_id,solution_type,period,inclination,inclination_error FROM gaiadr4.nss_two_body_orbit "
     "WHERE source_id BETWEEN 2000000000000000000 AND 2400000000000000000 AND inclination IS NOT NULL AND solution_type IN "
     "('Orbital','OrbitalAlternative','OrbitalPoorlyConstrained','AstroSpectroSB1','AstroSpectroSB2')")
for name, url in (('Heidelberg', 'https://gaia.ari.uni-heidelberg.de/tap/sync'), ('ESA', 'https://gea.esac.esa.int/tap-server/tap/sync')):
    try:
        r = requests.post(url, data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': q}, timeout=600)
        if r.status_code == 200 and not r.text.lstrip().startswith('<'):
            open('data/dr4_field_control.csv', 'w').write(r.text); print(name, len(r.text.splitlines())-1); break
        print(name, r.status_code)
    except Exception as e: print(name, e)
