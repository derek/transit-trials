"""Known-EB cross-match for TIC 110107016 (Gaia-TROI-01188): T10K + SuperWASP via helpers (VizieR Harvard then Strasbourg),
plus Prsa+2022 TESS EB catalog (J/ApJS/258/16) and VSX-by-position via VizieR (B/vsx), by 5 arcsec cone."""
import sys, json; sys.path.insert(0,'scripts')
import helpers as H, requests
ra,dec=113.828866184669,-25.7271535375004
print(H.known_eb_lists(110107016,ra,dec,0,0))
for src in ('J/ApJS/258/16/tess-ebs','B/vsx/vsx','J/ApJS/258/16/tess_eb','I/355/gaiadr3'):
    try:
        rows,m=H.query(src,{'-c':f'{ra:.6f} {dec:+.6f}','-c.rs':8}); print(src,m,len(rows),rows[:2])
    except Exception as e: print(src,'ERR',str(e)[:150])
