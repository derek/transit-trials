"""Read one star's Gaia DR4 epoch astrometry (the per-pass positions behind Gaia's orbit) from ESA's bulk Parquet files
(Golden_sample/EpochAstrometryGoldenSample; region rule and range reads as in TTS-0151 / TTS-0183).
   python s09_gaia_epochs.py SOURCE_ID out.parquet"""
import sys, os, urllib.request, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rr
SID = int(sys.argv[1]); D = 'Golden_sample/EpochAstrometryGoldenSample/'
hp = SID >> 35
name = '0123456789AB'[hp >> 24] + ''.join(str((hp >> 2 * (12 - k)) & 3) for k in range(1, 13))
L = urllib.request.urlopen('https://cdn.gea.esac.esa.int/Gaia/gdr4/' + D + '_data_file_sizes.txt', timeout=120).read().decode().split('\n')
files = [D + l.split('\t')[0].lstrip('./') for l in L if 'region=' in l and name.startswith(l.split('region=')[1].split('/')[0])]
print(name, len(files), 'files')
def go(f):
    try: return f, rr.rows(f, [SID])[0]
    except Exception as e: return f, repr(e)
with ThreadPoolExecutor(6) as ex:
    for f, t in ex.map(go, files):
        print(f[-16:], 'none' if t is None else (t if isinstance(t, str) else t.num_rows))
        if t is not None and not isinstance(t, str) and t.num_rows:
            pq.write_table(t, sys.argv[2]); print('saved', f); break
