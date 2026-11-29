"""If archive.stsci.edu refuses cloud connections, MAST's download API serves the same files (as in TTS-0070).
Unlike TTS-0070's copy this does NOT change the shared-cache size cap."""
import sys; sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
_lc_url = lc.lc_url
def _via_api(tic, source, sector):
    u = _lc_url(tic, source, sector)
    return u.replace('https://archive.stsci.edu/hlsps/', 'https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HLSP/') if u else u
lc.lc_url = _via_api
