# Rule written before any result (7 Dec 2026, 05:24 UTC): upside-down Gaia check for the 3-dip question

Question: for the 153 clean Gaia DR4 possible-transit stars (TTS-0225), is the dip Gaia lists stronger than what chance gives?
Method: each star's Gaia G snapshots (TTS-0225 data/epochs.parquet), detrended with the same 30-day running median as Gaia
Search 1, uniform errors = robust scatter, NO clipping (so the real and upside-down copies hold exactly the same points). The
project's Gaia box search (ops/gaia_dr4_s1/lib/gaiats.py `search`, at least 3 separate events, periods 0.4-60 d, durations
from the star density implied by Gaia's own dip length, x1 and x0.5) runs on the upside-down copy. The real dip's strength is
the box S/N at Gaia's own period, reference time and duration (`box_depth`).
A star's Gaia dip "beats chance" if its real S/N at Gaia's ephemeris is higher than the best upside-down S/N found anywhere.
Reported: the share that beats chance for (a) stars with 3 Gaia dips and (b) stars with 4 or more, each split by TESS result,
with 95% Wilson ranges.
Reading, fixed now: if 3-dip stars with no TESS dip beat chance at less than half the rate of 4+-dip stars with a TESS dip, and
the ranges do not overlap, the 3-dip "nothing in TESS" stars look mostly like noise. If their rate is within the other's 95%
range, Gaia's dips there are as strong as real ones, which points to wrong rhythms. Anything between is inconclusive.
