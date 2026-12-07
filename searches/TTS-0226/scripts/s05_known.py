"""C-0009: is TIC 372850612's 1.3065-day dip on NASA's lists? known.for_star (TOI, CTOI, NASA PS, T16, SPOC TCEs,
period ratios n/m up to 10) and known.ffi_check (TESS-SPOC full-frame detection reports at MAST). Writes data/known.json."""
import json, inspect
from transit import known
P = json.load(open('searches/TTS-0226/data/period.json'))['P_best']
out = {}
for name, fn in (('for_star', known.for_star), ('ffi_check', known.ffi_check)):
    sig = inspect.signature(fn); print(name, sig)
    try:
        kw = {}
        if 'period' in sig.parameters: kw['period'] = P
        if 'P' in sig.parameters: kw['P'] = P
        r = fn(372850612, **kw)
    except Exception as e:
        r = dict(error=f'{type(e).__name__}: {e}'[:400])
    out[name] = r; print(name, json.dumps(r, default=str)[:1500])
json.dump(out, open('searches/TTS-0226/data/known.json', 'w'), indent=1, default=str)
