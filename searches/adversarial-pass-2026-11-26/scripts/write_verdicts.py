"""Append this pass's results to the shared verdicts table (run once)."""
import sys, subprocess; sys.path.insert(0,'/mnt/project-files/shared-data')
import verdicts as vd
import os; MODEL=os.environ['RUN_MODEL']   # exact model id, recorded per docs/MODELS.md (kept in provenance.json)
sha=subprocess.run(['git','rev-parse','--short','HEAD'],capture_output=True,text=True).stdout.strip()
run=vd.Run(sample='adversarial-pass-2026-11-26', code_version=f'searches/adversarial-pass-2026-11-26/scripts@{sha};model={MODEL}',
           threshold_version='none (new checks, info only; existing cutoffs quoted per row)', source='searches/adversarial-pass-2026-11-26/REPORT.md')
A=run.add
# TIC 38699429.01
s='P=11.718161d'
A(38699429,'novelty.literature','pass',signal_id=s,reason='SIMBAD (Harvard mirror, 3 arcmin cone): target has 1 reference (Gaia nearby-stars catalogue); ADS full text: 0; VSX 180": one spotted star 150" away')
A(38699429,'archival.ground_survey','unmeasured',signal_id=s,reason='DECam (NSC DR2): 72 exposures on 25 nights 2012-2019, none within 3 h of a transit (closest 7.9 h)')
# TOI-7552.01
s='P=13.174281d'
A(235057120,'pixel.neighbour_aperture','info',value=0.12,signal_id=s,reason='G 15.9 star 60" west: 0.12 +- 0.10 e/s missing on it; about 3 expected if it were the source; 0.14 expected from the target\'s own wing. 27 sectors')
A(235057120,'pixel.faint_neighbour','pass',value=0,threshold='0 able stars left unexcluded',signal_id=s,reason='Dip core 2.51 e/s within 32" of the target (null-phase scatter 0.35-0.5); west zone 0.14 (scatter 0.2-0.4). G 15.9@60", G 12.9@44", G 18.9@43" hold only the target\'s wing; G 18.2@90" is outside the core')
A(235057120,'pixel.aperture_growth','info',value=0.52,signal_id=s,reason='0.52 +- 0.05 (white noise); planted on target 0.47, 1 px away 0.32, 2 px 0.12. Unexplained: 0.46 e/s (null-phase scatter 0.10) missing 31-75" east, where no Gaia star brighter than G 21 lies; 5 of 32 cutouts blank (unmeasured)')
A(235057120,'novelty.literature','pass',signal_id=s,reason='SIMBAD: TYC 8518-449-1, high-proper-motion star, 1 reference; ADS full text 0; VSX 180": none')
# TOI-7766.01
s='P=3.672716d'
A(384482338,'pixel.aperture_growth','info',value=0.50,signal_id=s,reason='0.50 +- 0.04; planted on target 0.47, 0.67 px (the G 15.9 star 14" away) 0.39, 1 px 0.32, 2 px 0.12. 8 sectors, own photometry')
A(384482338,'vet.season_snr','pass',value=10.1,threshold='> 2',signal_id=s,reason='Own aperture photometry from the raw images (not QLP): seasons 2019, 2021, 2023, 2025 give S/N 10.1, 13.7, 17.3, 14.4')
A(384482338,'novelty.literature','pass',signal_id=s,reason='SIMBAD: no entry within 110"; ADS full text 0; VSX 180": 4 variables 60-150" away (spotted stars, one pulsator), none eclipsing, all 3+ px away')
# TIC 402710280.01
s='P=36.33986d'
A(402710280,'pixel.aperture_growth','info',value=0.48,signal_id=s,reason='0.48 +- 0.03; planted on target 0.47, 1 px 0.32, 2 px 0.12. 5 dips (Sector 66 dip included but on scattered light)')
A(402710280,'pixel.faint_neighbour','info',value=0.74,signal_id=s,reason='The G 16.15 star 2.3" away (Gaia 2016 position) would need to lose 74% of its light (flux ratio 0.0028, depth 2092 ppm). Two ordinary dwarfs cannot exceed 50%')
A(402710280,'novelty.literature','info',signal_id=s,reason='ADS full text: the author\'s own arXiv posting 2026arXiv261026056V; SIMBAD 3 unrelated references; VSX 180": 3 spotted stars')
# TIC 193980106
s='t=3575.8466BTJD s83'
A(193980106,'novelty.literature','pass',signal_id=s,reason='SIMBAD now reachable (Harvard mirror): TYC 3573-1102-1, high-proper-motion star, 0 references. Nearest eclipsing binary: ZTF J202732.60+464118.8, 165" away, magnitude 19, 2,300 times too faint to make a 0.68% dip')
A(193980106,'pixel.aperture_growth','info',value=0.49,signal_id=s,reason='0.49 +- 0.01 (white noise, one sector); planted on target 0.47, 1 px 0.32, 2 px 0.12')
# TIC 53820968
s='P=4.99203d'
A(53820968,'archival.ground_survey','info',value=0.035,signal_id=s,reason='ZTF g: 4 exposures in primary eclipse, mean +0.035 +- 0.015 mag (0.05 expected). Weak support only. ASAS-SN Sky Patrol unreachable (port blocked)')
A(53820968,'novelty.literature','pass',signal_id=s,reason='SIMBAD: TYC 6534-2034-1, 0 references, no variable within 3 arcmin; ADS full text 0; VSX 180": 3 spotted stars')
# TIC 64143368
s='P=6.62005d'
A(64143368,'archival.ground_survey','pass',value=0.44,signal_id=s,reason='ZTF (about 2" resolution) at the Gaia position: primary eclipse 0.440 +- 0.007 mag in r (188 exposures), 0.46 in g (3); secondary 0.36 r (6), 0.41 g (4). The eclipses are on this star, not the neighbours 21" and 35" away')
A(64143368,'novelty.literature','pass',signal_id=s,reason='SIMBAD: no entry for the target; neighbours TYC 6531-97-1 and HD 53914 not listed as variable; ADS full text 0; VSX 180": 7 variables, none eclipsing')
# TIC 300560295
s='P=20.58878d'
A(300560295,'imaging.high_res','info',signal_id=s,reason='ExoFOP: SOAR HRCam speckle, 17 Mar 2019, no companion listed, contrast 6.8 mag at 1". A third star on a 6-year orbit (about 0.02") is too close for it to see; a wide companion is not what moves Gaia')
A(300560295,'novelty.literature','info',signal_id=s,reason='SIMBAD: 7 references. The pair is in the TESS eclipsing-binary catalogue (2022ApJS..258...16P); spectra exist (GALAH DR3, APOGEE DR17 single visit, TESS-HERMES). No third-body claim; ADS full text: DTARPS only')
p=run.flush(); print(run.run_id, p)
