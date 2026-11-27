ASAS-3 raw photometry is not committed (re-download: https://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data?063202-6750.7,asas3).
TESS light curves come from lccache (spoc2min, tess-spoc, qlp). Scripts in ../../scripts/tic167304040/ run in order:
tpl.py (eclipse template), asas.py + asas3.py (ASAS season-bin timings), tess.py (per-sector timings, 3 pipelines),
fitall.py (orbit fit), robust.py jack / robust.py inj 1 10 (jackknife, fake-orbit recovery), summary.py (numbers + figure),
ebfit167.py (two-star eclipse fit for the brightness check).
