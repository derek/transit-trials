import json,sys
sys.path.insert(0,'/tmp/claude-0/s'); 
exec(open('docs/gaia_dr4_expectations/write.py').read().split('def r1')[0])
CP='discovery-gaia-dr4/companion_predictions.md (project files)'
def B(n,extra=''): 
    r=G[n]; return f"Gaia DR3 {r['source_id']} (RUWE {r['ruwe']:.2f}, parallax {r['parallax']:.2f} mas){extra}; numbers in cases/{{}}/predictions/gaia_dr4.json"
cases={
'TTC-0001':('Graze',[
 dict(first=CP,claim="Gaia DR4 sees no third star: no acceleration or long orbit for this star, and RUWE (how well a single star fits) stays below 1.4, as it was in DR3 (0.92). Any third star our flat eclipse timing could have missed would move the light centre by less than 0.12 milliarcseconds.",
  how="Gaia DR4's astrometric solution for this star. An orbit or acceleration with a wobble well above 0.12 milliarcseconds, at a period our eclipse timing (flat to about half a minute, 2021-2026) should have seen, counts against our reading.",basisx=", our eclipse timing (searches/TTS-0002)"),
 dict(claim="If Gaia DR4 gives this star a speed (spectroscopic) orbit, its period is 4.9920 days, or half that (2.4960 days) if Gaia confuses the two nearly equal stars' lines.",
  how="Gaia DR4's orbit table. Gaia DR3 already saw the speed jump by 154 km/s across 28 visits, as two stars this close should. A speed orbit at any other period counts against the eclipses being on this star; no speed orbit is not checkable.",basisx=", the TESS period 4.992027 days (searches/TTS-0001/README.md)")]),
'TTC-0003':('Stowaway',[
 dict(first=CP,claim="Gaia DR4 finds no orbit for this star with a period under about 5 years. RUWE stays modestly high, around 1.5 as in DR3 (1.46), because Gaia sees a close double image in about a third of its scans.",
  how="Gaia DR4's astrometric solution. An orbit shorter than about 5 years, which our flat eclipse timing should have seen, counts against our reading; RUWE falling to about 1 would mean the double image in DR3 was not real.",basisx=", our eclipse timing (searches/TTS-0002)"),
 dict(claim="If Gaia DR4 gives this star a speed orbit, its period is 6.6201 days (or half, 3.3100 days).",
  how="Gaia DR4's orbit table. DR3 already saw the speed jump by 119 km/s across 22 visits. A speed orbit at another period would mean the eclipsing pair is a different star from the one Gaia measured; no speed orbit is not checkable.",basisx=", the TESS period 6.620050 days (searches/TTS-0001/README.md)"),
 dict(claim="Gaia's snapshots of this star taken during the deep eclipse show it 0.38 to 0.50 magnitudes fainter than outside eclipse.",
  how="Gaia DR4 brightness snapshots at the times our eclipse schedule puts inside the deep eclipse (a 6.62-day schedule carried back to 2014-2020). Gaia measures this star apart from its brighter neighbour, as ZTF did. A snapshot list with no eclipse dip means the pair is the neighbour, not this star; no snapshot inside an eclipse is unmeasured.",basisx=", the ZTF deep-eclipse fade at Gaia's position, 0.440 +- 0.007 mag (cases/TTC-0003 independent test), widened for Gaia's broader colour band")]),
'TTC-0004':('Jitter',[
 dict(first=CP,claim="Gaia DR4 again finds the 18.3-day speed orbit of the eclipsing pair (period 18.2 to 18.4 days), and again cannot fit the star's path as a single star: an acceleration or orbit solution, or RUWE above 1.4 (it was 3.17 in DR3).",
  how="Gaia DR4's orbit table and astrometric solution. A plain single-star fit with RUWE below 1.4 would weaken the case for the third star; a speed orbit far from 18.3 days would mean Gaia measured something else. The outer orbit's period cannot be predicted from our timing jumps, so it is not part of this claim.",basisx=", Gaia DR3's 18.33-day speed orbit and our 18.32-day eclipses (cases/TTC-0004/REPORT.md)")]),
'TTC-0019':('Sway',[
 dict(claim="Gaia DR4 again cannot fit this star's path as a single star: it gives an orbit or acceleration solution, or RUWE stays far above 1.4 (it was 19.3 in DR3). If the timing drift is a third star, the eclipsing pair circles it 0.6 AU or more from the centre, so the light centre can move by up to about 4 milliarcseconds.",
  how="Gaia DR4's astrometric solution. A clean single-star fit with RUWE near 1 would mean DR3's large value was an artefact, and counts against the third star. An orbit solution's period should be at least about 6 years, the span of the timing drift so far; a much shorter one counts against.",basisx=", the timing drift of about +-5 minutes in 2019-2025 (searches/TTS-0012/data/scores_real.csv, cases/TTC-0019/REPORT.md)")]),
'TTC-0020':('Mask',[
 dict(claim="Gaia DR4 again finds the 12.12-day speed orbit (period 12.10 to 12.14 days) with a speed swing close to DR3's 24 km/s (20 to 28 km/s).",
  how="Gaia DR4's orbit table. A clearly different period or size would mean the pair Gaia measures is not the one making the eclipses. This checks the pair, not the third star: the third star moves the light centre by at most about 4 milliarcseconds (1.1 AU x 3.98 mas), and its period is unknown, so Gaia may or may not see it.",basisx=", Gaia DR3's two-body orbit 12.122 days, 24 km/s (searches/TTS-0012/numbers.md) and TESS 12.127 days")]),
}
for case,(n,preds) in cases.items():
    for p in preds: p['basis']=B(n,p.pop('basisx')).format(case)
    append(case,preds,dict(case=case,gaia_dr3=G[n],note="Gaia DR3 row via lc.gaia_for_tic, fetched 2026-11-28"))
    print(case,n,len(preds))
