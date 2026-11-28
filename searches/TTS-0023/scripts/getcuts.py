"""Fetch the TESScut cut-outs used in this pass (bulk data: local disk only, through lccache)."""
import sys; sys.path.insert(0,'/mnt/project-files/shared-data')
import lccache as lc
for tic in [235057120,384482338,402710280,193980106,38699429]:
    try:
        c=lc.tesscut(tic,size=15,workers=3); print(tic,'cutouts',list(c),flush=True)
    except lc.FetchError as e:
        print(tic,'UNMEASURED (fetch failed)',repr(e)[:200],flush=True)
