# Numbers re-derived from raw files (scripts/rederive.py)

- stars searched: 12820 (targets file 12820), sector light curves: 62898
- dip: events SES>=7: 20964, pass C/K/P gates: 88
- inv: events SES>=7: 18811, pass C/K/P gates: 322
- null (inverted) events SES>=12 passing gates: 67; asteroid gate: {'FAIL': 63, 'PASS': 4}
- null maximum SES after all gates (UNMEASURED counted as surviving): 30.9
- real dips above null max: 3 events on 3 stars: TIC 193980106 SES 39.7 depth 6796 ppm dur 6.0 h Rp 8.8 Re; TIC 66692069 SES 156.4 depth 32502 ppm dur 2.0 h Rp 17.8 Re; TIC 92026919 SES 116.8 depth 50109 ppm dur 2.0 h Rp 20.3 Re
- real dips SES>=12 removed by asteroid gate: 16 of 28
- injected depth 500-1000 ppm: n=144 found 0.40, pass gates 0.22, pass gates & SES>31 0.00
- injected depth 1000-2000 ppm: n=134 found 0.69, pass gates 0.39, pass gates & SES>31 0.00
- injected depth 2000-4000 ppm: n=125 found 0.88, pass gates 0.48, pass gates & SES>31 0.08
- injected depth 4000-10000 ppm: n=197 found 0.96, pass gates 0.45, pass gates & SES>31 0.34
- TIC 193980106 depth from raw PDCSAP (|dt|<2.9 h vs 6-24 h baseline): 6780 ppm, n_in=103
- TIC 193980106 depth from raw QLP SAP: 6975 ppm
- pixel host fit: best 2083119714778755840 (sep 1.1"), next-best worse by dchi2 1360; control dchi2 3705.8; diff-image centroid offset 2.1"
- fit: P 131 (+9/-12) d, 5-95% 118-166 d; k 0.0782; b 0.34; Rp 8.52 Re = 0.76 RJ; R* 0.999+-0.041; rho* 1.00+-0.14 solar; shortest P allowed by coverage 60.2 d
- s83 neighbour light curves within 15': 11, max dip at event time 407 ppm (target 7000)
