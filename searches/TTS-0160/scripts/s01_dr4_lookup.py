"""BB Men (Gaia DR3/DR4 5261762892438749696): look the star up in Gaia DR4's catalogue tables, read straight from
ESA's bulk Parquet files (cdn.gea.esac.esa.int/Gaia/gdr4/) by HTTP range reads, with the day-one reader
discovery-gaia-dr4/dayone/bulk_dr4.py from the project folder (copy that file next to this one or on PYTHONPATH).
The orbit and acceleration tables of the star's HEALPix region are also read in full (one file each) to show the
look-up really ran: they hold 6,135 and 4,547 rows, none for this star. Metronome (DR4 4760746504864058112) is a
positive control: its DR4 orbit (621.8 d) must come back.
Usage: python3 s01_dr4_lookup.py OUTDIR"""
import sys, io, requests
import pyarrow.parquet as pq
import bulk_dr4 as b
out = sys.argv[1]; sid = 5261762892438749696
b.DIRS.update({'nss_multiplicity': 'Non-single_stars/NssMultiplicity', 'all_source_flags': 'All-source/AllSourceFlags',
               'nss_non_linear_spectro': 'Non-single_stars/NssNonLinearSpectro',
               'vari_eclipsing_binary': 'Variability/VariEclipsingBinary'})
for t in ['dr3_neighbourhood', 'all_source_astrometry', 'all_source_flags', 'nss_two_body_orbit', 'nss_acceleration_astro',
          'nss_masses', 'nss_multiplicity', 'nss_non_linear_spectro', 'vari_eclipsing_binary']:
    df = b.answer(f"SELECT * FROM gaiadr4.{t} WHERE source_id IN ({sid})")
    df.to_csv(f'{out}/{t}.csv', index=False); print(t, len(df), 'rows')
m = b.answer("SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id IN (4760746504864058112)")
print('positive control (Metronome) orbit rows', len(m), list(m['period']))
for t in ['nss_acceleration_astro', 'nss_two_body_orbit']:
    reg = b.files_by_region(b.DIRS[t]); r = b.region_of(sid >> 35, reg)
    for path, size in reg[r]:
        s = pq.read_table(io.BytesIO(requests.get(b.BASE + path, timeout=300).content), columns=['source_id']).to_pandas().source_id
        print(t, 'region', r, path.split('/')[-1], len(s), 'rows; this star present:', bool((s == sid).any()))
