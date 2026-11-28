# Claimed signals from the two Zenodo records (authors' numbers, used only as the starting ephemeris).
# BTJD = BJD_TDB - 2457000.
STARS = {
 'A': dict(tic=402710280, name='TIC 402710280', P=36.33986, T0=2460838.2008-2457000, dur=5.27/24,
           depth=2092e-6, rp=3.75, k=0.0421, win=1.0, record='zenodo 23390317 (Vora, 2026-10-15)',
           srcs=['qlp','tess-spoc']),
 'A2': dict(tic=402710280, name='TIC 402710280 3.78 d', P=3.78371, T0=None, dur=1.3/24, depth=407e-6, win=1.0, srcs=['qlp']),
 'B': dict(tic=4206066, name='TIC 4206066 3.18 d', P=3.182785, T0=2460998.736-2457000, dur=1.87/24,
           depth=500e-6, rp=1.4, k=0.0204, win=0.5, record='zenodo 22967456 (Rabtsevich, 2026-09-25)',
           srcs=['qlp','tess-spoc','spoc2min']),
 'C': dict(tic=4206066, name='TIC 4206066 11.13 d', P=11.13274, T0=2461000.865-2457000, dur=1.52/24,
           depth=1000e-6, rp=2.2, k=0.03, win=0.5, record='zenodo 22967456 (Rabtsevich, 2026-09-25)',
           srcs=['qlp','tess-spoc','spoc2min']),
}
MODEL='claude-opus-5-5'
OUT='/mnt/project-files/discovery-tess-planets/external-check'
