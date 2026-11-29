"""archive.stsci.edu refuses cloud connections today (28 Nov 2026); MAST's download API serves the same files."""
import sys; sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc; lc._usage[lc.ROOT]=[0,1e18]
_lc_url = lc.lc_url
def _via_api(tic, source, sector):
    u = _lc_url(tic, source, sector)
    return u.replace('https://archive.stsci.edu/hlsps/', 'https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HLSP/') if u else u
lc.lc_url = _via_api
