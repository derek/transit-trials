"""Deep scorecard with the two 26 Nov driver-only workarounds (archive door, shared-folder size measured once)."""
import sys, time
sys.path.insert(0,'/home/user/transit-trial/tools')
from transit.data import lc
_url=lc.lc_url
lc.lc_url=lambda tic,source,sector:(_url(tic,source,sector) or '').replace('https://archive.stsci.edu/hlsps/','https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HLSP/') or None
lc._usage[lc.ROOT]=[lc._dir_bytes(lc.ROOT),time.time()+1e9]
import scorecard
sys.exit(scorecard.main(sys.argv[1:]))
