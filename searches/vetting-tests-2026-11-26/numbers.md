# Headline numbers (recomputed from the files named; regenerate with code/make_numbers.py after code/analyze.py dev and holdout)

Answer key (data/answer_key.csv): TOIs by subtype and split

| subtype         |   dev |   holdout |
|:----------------|------:|----------:|
| false_alarm     |    51 |        47 |
| fp_unspecified  |   293 |       300 |
| off_target      |   230 |       257 |
| on_target_or_eb |   127 |       115 |
| planet          |   761 |       670 |

Measured TOIs (measure_v1.jsonl): 2419 rows, 3 with errors

- dev: planets 724, FPs 487, false alarms 43
- holdout: planets 623, FPs 503, false alarms 36

## Per-test table, dev (results/test_table_dev.csv)

| test                     |   planet_fail |   planet_n |   planet_loss_% |   fp_fail |   fp_n |   fp_catch_% |   off_target_fail |   off_target_n |   on_target_or_eb_fail |   on_target_or_eb_n |   fp_gap_fail |   fp_gap_n |   fp_gapB_fail |   fp_gapB_n |
|:-------------------------|--------------:|-----------:|----------------:|----------:|-------:|-------------:|------------------:|---------------:|-----------------------:|--------------------:|--------------:|-----------:|---------------:|------------:|
| E_snr                    |            24 |        724 |             3.3 |        26 |    487 |          5.3 |                12 |            207 |                      3 |                 114 |             0 |         71 |              0 |         129 |
| E_oddeven                |            19 |        655 |             2.9 |        37 |    433 |          8.5 |                13 |            194 |                     18 |                  99 |             0 |         70 |              0 |         123 |
| E_sec05                  |            14 |        719 |             1.9 |        77 |    483 |         15.9 |                30 |            207 |                     27 |                 112 |             0 |         71 |              0 |         129 |
| E_sec_any                |            27 |        723 |             3.7 |        80 |    487 |         16.4 |                27 |            207 |                     35 |                 114 |             0 |         71 |              0 |         129 |
| E_oot                    |           112 |        724 |            15.5 |       123 |    487 |         25.3 |                43 |            207 |                     55 |                 114 |             0 |         71 |             15 |         129 |
| E_single                 |           175 |        723 |            24.2 |        93 |    476 |         19.5 |                21 |            204 |                     29 |                 111 |             0 |         71 |             22 |         129 |
| E_dmm                    |             5 |        722 |             0.7 |         1 |    476 |          0.2 |                 0 |            204 |                      0 |                 111 |             0 |         71 |              0 |         129 |
| E_seasons                |            35 |        618 |             5.7 |        20 |    294 |          6.8 |                12 |            141 |                      2 |                  87 |             0 |         37 |              0 |          76 |
| E_ntr                    |            27 |        724 |             3.7 |        39 |    487 |          8   |                 8 |            207 |                     11 |                 114 |             0 |         71 |              0 |         129 |
| E_size_leo               |             1 |        717 |             0.1 |        11 |    456 |          2.4 |                 1 |            197 |                      7 |                 106 |             0 |         67 |              0 |         121 |
| E_duration               |             4 |        718 |             0.6 |        32 |    456 |          7   |                11 |            197 |                     10 |                 106 |             0 |         67 |              0 |         121 |
| E_vshape                 |            66 |        723 |             9.1 |       112 |    486 |         23   |                35 |            207 |                     40 |                 114 |             0 |         71 |             26 |         129 |
| E_centroid               |            86 |        724 |            11.9 |        71 |    487 |         14.6 |                36 |            207 |                     16 |                 114 |             0 |         71 |             16 |         129 |
| E_spoc_centroid          |            52 |        687 |             7.6 |       166 |    373 |         44.5 |               108 |            159 |                     12 |                 105 |             0 |         30 |              0 |          68 |
| E_spoc_ghost             |             0 |        668 |             0   |         6 |    352 |          1.7 |                 5 |            145 |                      0 |                 102 |             0 |         30 |              0 |          68 |
| E_spoc_oddeven           |            33 |        688 |             4.8 |        39 |    374 |         10.4 |                14 |            159 |                     15 |                 105 |             0 |         30 |              0 |          68 |
| E_spoc_secondary         |             8 |        688 |             1.2 |        54 |    374 |         14.4 |                10 |            159 |                     29 |                 105 |             0 |         30 |              0 |          68 |
| E_ephem_match            |             3 |        724 |             0.4 |        23 |    487 |          4.7 |                15 |            207 |                      1 |                 114 |             0 |         71 |              0 |         129 |
| E_size8                  |           339 |        717 |            47.3 |       202 |    456 |         44.3 |                57 |            197 |                     79 |                 106 |            26 |         67 |             61 |         121 |
| N2a_gaia_eb_neighbour    |             0 |        724 |             0   |        50 |    485 |         10.3 |                30 |            207 |                      4 |                 112 |             7 |         71 |              9 |         129 |
| N2b_gaia_eb_target       |             0 |        724 |             0   |         0 |    485 |          0   |                 0 |            207 |                      0 |                 112 |             0 |         71 |              0 |         129 |
| N3a_gaia_rv_katz         |            22 |        549 |             4   |       117 |    353 |         33.1 |                22 |            156 |                     50 |                  75 |            15 |         56 |             33 |          97 |
| N4a_ruwe_1p4             |            33 |        722 |             4.6 |       110 |    477 |         23.1 |                40 |            204 |                     34 |                 110 |            16 |         70 |             29 |         127 |
| N1_crowding_slope        |             5 |        205 |             2.4 |        30 |    157 |         19.1 |                20 |             81 |                      6 |                  42 |             2 |         16 |              4 |          31 |
| N1b_sector_depth_scatter |            10 |        488 |             2   |        23 |    261 |          8.8 |                15 |            127 |                      7 |                  82 |             3 |         32 |              3 |          61 |
| N3b_gaia_rv_scatter      |            12 |        550 |             2.2 |       100 |    355 |         28.2 |                24 |            157 |                     40 |                  75 |            12 |         56 |             25 |          97 |
| N4b_ruwe                 |            14 |        722 |             1.9 |        98 |    477 |         20.5 |                37 |            204 |                     26 |                 110 |            15 |         70 |             27 |         127 |
| N4c_ipd_multi_peak       |            14 |        724 |             1.9 |        45 |    485 |          9.3 |                17 |            207 |                     12 |                 112 |             4 |         71 |              8 |         129 |
| N4d_ipd_harmonic         |            14 |        724 |             1.9 |        21 |    485 |          4.3 |                 8 |            207 |                      5 |                 112 |             3 |         71 |              7 |         129 |
| N5_ellipsoidal_mass      |            11 |        551 |             2   |        24 |    420 |          5.7 |                 2 |            189 |                     17 |                  83 |             0 |         67 |              3 |         114 |

## Adoption criteria, dev (results/adoption_dev.csv)

|                            | planet_loss   |   planet_loss_pct |   planet_loss_hi95 | caught_fp_fail   |     p_agree | gap_fp_fail   |     p_extra |
|:---------------------------|:--------------|------------------:|-------------------:|:-----------------|------------:|:--------------|------------:|
| N2a_gaia_eb_neighbour|A    | 0/724         |              0    |               0.51 | 43/414           | 3.0509e-20  | 7/71          | 3.4291e-08  |
| N2b_gaia_eb_target|A       | 0/724         |              0    |               0.51 | 0/414            | 1           | 0/71          | 1           |
| N3a_gaia_rv_katz|A         | 22/549        |              4.01 |               6    | 102/297          | 1.08868e-31 | 15/56         | 9.90095e-08 |
| N4a_ruwe_1p4|A             | 33/722        |              4.57 |               6.36 | 94/407           | 2.12468e-20 | 16/70         | 8.71493e-07 |
| N1_crowding_slope|A        | 5/205         |              2.44 |               5.6  | 28/141           | 6.03607e-08 | 2/16          | 0.0834622   |
| N1b_sector_depth_scatter|A | 10/488        |              2.05 |               3.74 | 20/229           | 7.01727e-05 | 3/32          | 0.0397326   |
| N3b_gaia_rv_scatter|A      | 12/550        |              2.18 |               3.78 | 88/299           | 1.9185e-31  | 12/56         | 1.3989e-07  |
| N4b_ruwe|A                 | 14/722        |              1.94 |               3.23 | 83/407           | 7.40749e-26 | 15/70         | 1.05032e-09 |
| N4c_ipd_multi_peak|A       | 14/724        |              1.93 |               3.22 | 41/414           | 3.95755e-09 | 4/71          | 0.0684018   |
| N4d_ipd_harmonic|A         | 14/724        |              1.93 |               3.22 | 18/414           | 0.0159416   | 3/71          | 0.188069    |
| N5_ellipsoidal_mass|A      | 11/551        |              2    |               3.54 | 24/353           | 0.000302676 | 0/67          | 1           |
| N2a_gaia_eb_neighbour|B    | 0/724         |              0    |               0.51 | 41/356           | 3.40743e-21 | 9/129         | 3.24493e-08 |
| N2b_gaia_eb_target|B       | 0/724         |              0    |               0.51 | 0/356            | 1           | 0/129         | 1           |
| N3a_gaia_rv_katz|B         | 22/549        |              4.01 |               6    | 84/256           | 2.2085e-27  | 33/97         | 3.79707e-16 |
| N4a_ruwe_1p4|B             | 33/722        |              4.57 |               6.36 | 81/350           | 5.62935e-19 | 29/127        | 3.9676e-10  |
| N1_crowding_slope|B        | 5/205         |              2.44 |               5.6  | 26/126           | 5.35616e-08 | 4/31          | 0.0193221   |
| N1b_sector_depth_scatter|B | 10/488        |              2.05 |               3.74 | 20/200           | 1.4105e-05  | 3/61          | 0.166647    |
| N3b_gaia_rv_scatter|B      | 12/550        |              2.18 |               3.78 | 75/258           | 8.28209e-29 | 25/97         | 5.96223e-14 |
| N4b_ruwe|B                 | 14/722        |              1.94 |               3.23 | 71/350           | 6.49136e-24 | 27/127        | 2.47163e-14 |
| N4c_ipd_multi_peak|B       | 14/724        |              1.93 |               3.22 | 37/356           | 3.53144e-09 | 8/129         | 0.0109162   |
| N4d_ipd_harmonic|B         | 14/724        |              1.93 |               3.22 | 14/356           | 0.0438248   | 7/129         | 0.028219    |
| N5_ellipsoidal_mass|B      | 11/551        |              2    |               3.54 | 21/306           | 0.000436807 | 3/114         | 0.440604    |

## Matched (Tmag x CROWDSAP) check, dev (results/matched_dev.csv)

|                            |   gap_fp_measured |   observed_fail |   expected_if_planet_like |   p_matched |
|:---------------------------|------------------:|----------------:|--------------------------:|------------:|
| N2a_gaia_eb_neighbour|A    |                71 |               7 |                      0    |     0       |
| N2b_gaia_eb_target|A       |                71 |               0 |                      0    |     1       |
| N3a_gaia_rv_katz|A         |                56 |              15 |                      3.24 |     0       |
| N4a_ruwe_1p4|A             |                70 |              16 |                      2.78 |     0       |
| N1_crowding_slope|A        |                16 |               2 |                      0.32 |     0.0349  |
| N1b_sector_depth_scatter|A |                32 |               3 |                      0.75 |     0.0372  |
| N3b_gaia_rv_scatter|A      |                56 |              12 |                      1.5  |     0       |
| N4b_ruwe|A                 |                70 |              15 |                      0.61 |     0       |
| N4c_ipd_multi_peak|A       |                71 |               4 |                      1.03 |     0.01705 |
| N4d_ipd_harmonic|A         |                71 |               3 |                      1.11 |     0.096   |
| N5_ellipsoidal_mass|A      |                67 |               0 |                      0.65 |     1       |
| N2a_gaia_eb_neighbour|B    |               129 |               9 |                      0    |     0       |
| N2b_gaia_eb_target|B       |               129 |               0 |                      0    |     1       |
| N3a_gaia_rv_katz|B         |                97 |              33 |                      4.98 |     0       |
| N4a_ruwe_1p4|B             |               127 |              29 |                      5.18 |     0       |
| N1_crowding_slope|B        |                31 |               4 |                      0.53 |     0.00135 |
| N1b_sector_depth_scatter|B |                61 |               3 |                      1.34 |     0.15215 |
| N3b_gaia_rv_scatter|B      |                97 |              25 |                      2.74 |     0       |
| N4b_ruwe|B                 |               127 |              27 |                      1.39 |     0       |
| N4c_ipd_multi_peak|B       |               129 |               8 |                      1.91 |     0.00045 |
| N4d_ipd_harmonic|B         |               129 |               7 |                      1.94 |     0.0033  |
| N5_ellipsoidal_mass|B      |               114 |               3 |                      1.31 |     0.14185 |

N2a null (dev): real 50 of 1252; shuffled mean 1.09, max 5

## Per-test table, holdout (results/test_table_holdout.csv)

| test                     |   planet_fail |   planet_n |   planet_loss_% |   fp_fail |   fp_n |   fp_catch_% |   off_target_fail |   off_target_n |   on_target_or_eb_fail |   on_target_or_eb_n |   fp_gap_fail |   fp_gap_n |   fp_gapB_fail |   fp_gapB_n |
|:-------------------------|--------------:|-----------:|----------------:|----------:|-------:|-------------:|------------------:|---------------:|-----------------------:|--------------------:|--------------:|-----------:|---------------:|------------:|
| E_snr                    |            23 |        623 |             3.7 |        29 |    503 |          5.8 |                18 |            233 |                      0 |                  98 |             0 |         70 |              0 |         139 |
| E_oddeven                |             6 |        570 |             1.1 |        34 |    454 |          7.5 |                12 |            222 |                     11 |                  89 |             0 |         70 |              0 |         131 |
| E_sec05                  |            17 |        616 |             2.8 |        91 |    493 |         18.5 |                37 |            232 |                     29 |                  95 |             0 |         70 |              0 |         138 |
| E_sec_any                |            25 |        619 |             4   |        88 |    498 |         17.7 |                33 |            233 |                     28 |                  96 |             0 |         70 |              0 |         139 |
| E_oot                    |            99 |        623 |            15.9 |       136 |    503 |         27   |                51 |            233 |                     50 |                  98 |             0 |         70 |             25 |         139 |
| E_single                 |           137 |        621 |            22.1 |        93 |    494 |         18.8 |                32 |            233 |                     17 |                  96 |             0 |         70 |             28 |         139 |
| E_dmm                    |             1 |        621 |             0.2 |         6 |    494 |          1.2 |                 3 |            233 |                      1 |                  96 |             0 |         70 |              0 |         139 |
| E_seasons                |            35 |        539 |             6.5 |        17 |    315 |          5.4 |                 9 |            166 |                      4 |                  73 |             0 |         48 |              0 |          94 |
| E_ntr                    |            22 |        623 |             3.5 |        34 |    503 |          6.8 |                 7 |            233 |                      9 |                  98 |             0 |         70 |              0 |         139 |
| E_size_leo               |             1 |        621 |             0.2 |         8 |    470 |          1.7 |                 0 |            217 |                      4 |                  90 |             0 |         69 |              0 |         132 |
| E_duration               |             3 |        621 |             0.5 |        38 |    471 |          8.1 |                14 |            217 |                      8 |                  90 |             0 |         69 |              0 |         132 |
| E_vshape                 |            58 |        622 |             9.3 |       106 |    498 |         21.3 |                45 |            233 |                     32 |                  98 |             0 |         70 |             19 |         139 |
| E_centroid               |            74 |        623 |            11.9 |        88 |    502 |         17.5 |                57 |            233 |                     14 |                  98 |             0 |         70 |             23 |         139 |
| E_spoc_centroid          |            46 |        595 |             7.7 |       202 |    376 |         53.7 |               127 |            170 |                     19 |                  86 |             0 |         28 |              0 |          68 |
| E_spoc_ghost             |             3 |        583 |             0.5 |        16 |    359 |          4.5 |                11 |            159 |                      0 |                  84 |             0 |         29 |              0 |          67 |
| E_spoc_oddeven           |            26 |        597 |             4.4 |        43 |    378 |         11.4 |                20 |            171 |                     11 |                  86 |             0 |         29 |              0 |          69 |
| E_spoc_secondary         |            17 |        597 |             2.8 |        39 |    378 |         10.3 |                13 |            171 |                     16 |                  86 |             0 |         29 |              0 |          69 |
| E_ephem_match            |             3 |        623 |             0.5 |        20 |    503 |          4   |                 8 |            233 |                      3 |                  98 |             0 |         70 |              0 |         139 |
| E_size8                  |           313 |        621 |            50.4 |       212 |    470 |         45.1 |                63 |            217 |                     68 |                  90 |            27 |         69 |             63 |         132 |
| N2a_gaia_eb_neighbour    |             0 |        623 |             0   |        62 |    502 |         12.4 |                35 |            232 |                      3 |                  98 |             6 |         70 |             13 |         139 |
| N2b_gaia_eb_target       |             0 |        623 |             0   |         0 |    502 |          0   |                 0 |            232 |                      0 |                  98 |             0 |         70 |              0 |         139 |
| N3a_gaia_rv_katz         |            13 |        477 |             2.7 |       102 |    378 |         27   |                33 |            188 |                     30 |                  63 |            14 |         60 |             31 |         105 |
| N4a_ruwe_1p4             |            36 |        620 |             5.8 |       127 |    495 |         25.7 |                57 |            227 |                     35 |                  96 |            14 |         70 |             24 |         137 |
| N1_crowding_slope        |             9 |        168 |             5.4 |        24 |    146 |         16.4 |                20 |             74 |                      1 |                  31 |             1 |         26 |              4 |          42 |
| N1b_sector_depth_scatter |            13 |        420 |             3.1 |        18 |    260 |          6.9 |                12 |            137 |                      2 |                  57 |             2 |         42 |              4 |          77 |
| N3b_gaia_rv_scatter      |             8 |        484 |             1.7 |        96 |    380 |         25.3 |                30 |            190 |                     26 |                  63 |            10 |         60 |             26 |         106 |
| N4b_ruwe                 |            27 |        620 |             4.4 |       104 |    495 |         21   |                47 |            227 |                     30 |                  96 |            10 |         70 |             18 |         137 |
| N4c_ipd_multi_peak       |            19 |        623 |             3   |        41 |    502 |          8.2 |                18 |            232 |                     14 |                  98 |             3 |         70 |             11 |         139 |
| N4d_ipd_harmonic         |            11 |        623 |             1.8 |        22 |    502 |          4.4 |                11 |            232 |                      5 |                  98 |             4 |         70 |              8 |         139 |
| N5_ellipsoidal_mass      |            12 |        481 |             2.5 |        17 |    429 |          4   |                 5 |            209 |                      8 |                  79 |             3 |         66 |              5 |         118 |

## Adoption criteria, holdout (results/adoption_holdout.csv)

|                            | planet_loss   |   planet_loss_pct |   planet_loss_hi95 | caught_fp_fail   |     p_agree | gap_fp_fail   |     p_extra |
|:---------------------------|:--------------|------------------:|-------------------:|:-----------------|------------:|:--------------|------------:|
| N2a_gaia_eb_neighbour|A    | 0/623         |              0    |               0.59 | 56/432           | 2.04748e-23 | 6/70          | 8.70992e-07 |
| N2b_gaia_eb_target|A       | 0/623         |              0    |               0.59 | 0/432            | 1           | 0/70          | 1           |
| N3a_gaia_rv_katz|A         | 13/477        |              2.73 |               4.62 | 88/318           | 1.16366e-25 | 14/60         | 7.05834e-08 |
| N4a_ruwe_1p4|A             | 36/620        |              5.81 |               7.95 | 113/425          | 4.63498e-21 | 14/70         | 0.000170676 |
| N1_crowding_slope|A        | 9/168         |              5.36 |               9.93 | 23/120           | 0.000254829 | 1/26          | 0.771485    |
| N1b_sector_depth_scatter|A | 13/420        |              3.1  |               5.23 | 16/218           | 0.0142364   | 2/42          | 0.40317     |
| N3b_gaia_rv_scatter|A      | 8/484         |              1.65 |               3.23 | 86/320           | 7.15005e-29 | 10/60         | 2.80667e-06 |
| N4b_ruwe|A                 | 27/620        |              4.35 |               6.27 | 94/425           | 1.30064e-18 | 10/70         | 0.00225426  |
| N4c_ipd_multi_peak|A       | 19/623        |              3.05 |               4.72 | 38/432           | 5.03518e-05 | 3/70          | 0.3868      |
| N4d_ipd_harmonic|A         | 11/623        |              1.77 |               3.14 | 18/432           | 0.0163422   | 4/70          | 0.0552842   |
| N5_ellipsoidal_mass|A      | 12/481        |              2.49 |               4.32 | 14/363           | 0.175327    | 3/66          | 0.266981    |
| N2a_gaia_eb_neighbour|B    | 0/623         |              0    |               0.59 | 49/363           | 6.13706e-23 | 13/139        | 1.53858e-10 |
| N2b_gaia_eb_target|B       | 0/623         |              0    |               0.59 | 0/363            | 1           | 0/139         | 1           |
| N3a_gaia_rv_katz|B         | 13/477        |              2.73 |               4.62 | 71/273           | 6.24348e-22 | 31/105        | 1.18902e-15 |
| N4a_ruwe_1p4|B             | 36/620        |              5.81 |               7.95 | 103/358          | 2.2156e-22  | 24/137        | 2.62545e-05 |
| N1_crowding_slope|B        | 9/168         |              5.36 |               9.93 | 20/104           | 0.000399203 | 4/42          | 0.248036    |
| N1b_sector_depth_scatter|B | 13/420        |              3.1  |               5.23 | 14/183           | 0.0138663   | 4/77          | 0.261597    |
| N3b_gaia_rv_scatter|B      | 8/484         |              1.65 |               3.23 | 70/274           | 2.85485e-25 | 26/106        | 1.41599e-14 |
| N4b_ruwe|B                 | 27/620        |              4.35 |               6.27 | 86/358           | 8.95712e-20 | 18/137        | 0.000311462 |
| N4c_ipd_multi_peak|B       | 19/623        |              3.05 |               4.72 | 30/363           | 0.000323079 | 11/139        | 0.0116673   |
| N4d_ipd_harmonic|B         | 11/623        |              1.77 |               3.14 | 14/363           | 0.0375893   | 8/139         | 0.0125424   |
| N5_ellipsoidal_mass|B      | 12/481        |              2.49 |               4.32 | 12/311           | 0.18839     | 5/118         | 0.229205    |

## Matched (Tmag x CROWDSAP) check, holdout (results/matched_holdout.csv)

|                            |   gap_fp_measured |   observed_fail |   expected_if_planet_like |   p_matched |
|:---------------------------|------------------:|----------------:|--------------------------:|------------:|
| N2a_gaia_eb_neighbour|A    |                70 |               6 |                      0    |     0       |
| N2b_gaia_eb_target|A       |                70 |               0 |                      0    |     1       |
| N3a_gaia_rv_katz|A         |                60 |              14 |                      1.3  |     0       |
| N4a_ruwe_1p4|A             |                70 |              14 |                      3.49 |     0       |
| N1_crowding_slope|A        |                26 |               1 |                      2.42 |     1       |
| N1b_sector_depth_scatter|A |                42 |               2 |                      0.51 |     0.08745 |
| N3b_gaia_rv_scatter|A      |                60 |              10 |                      0.47 |     0       |
| N4b_ruwe|A                 |                70 |              10 |                      2.69 |     0.00015 |
| N4c_ipd_multi_peak|A       |                70 |               3 |                      2.71 |     0.51835 |
| N4d_ipd_harmonic|A         |                70 |               4 |                      1.49 |     0.05995 |
| N5_ellipsoidal_mass|A      |                66 |               3 |                      1.24 |     0.12275 |
| N2a_gaia_eb_neighbour|B    |               139 |              13 |                      0    |     0       |
| N2b_gaia_eb_target|B       |               139 |               0 |                      0    |     1       |
| N3a_gaia_rv_katz|B         |               105 |              31 |                      2.68 |     0       |
| N4a_ruwe_1p4|B             |               137 |              24 |                      6.61 |     0       |
| N1_crowding_slope|B        |                42 |               4 |                      2.71 |     0.15385 |
| N1b_sector_depth_scatter|B |                77 |               4 |                      1.5  |     0.05665 |
| N3b_gaia_rv_scatter|B      |               106 |              26 |                      1.63 |     0       |
| N4b_ruwe|B                 |               137 |              18 |                      5.22 |     0       |
| N4c_ipd_multi_peak|B       |               139 |              11 |                      5.13 |     0.01075 |
| N4d_ipd_harmonic|B         |               139 |               8 |                      2.83 |     0.00635 |
| N5_ellipsoidal_mass|B      |               118 |               5 |                      3.07 |     0.1902  |

N2a null (holdout): real 62 of 1160; shuffled mean 1.29, max 5

## Redundancy on holdout (results/redundancy_holdout.txt)

```
Holdout, baseline-B established tests: FP catches, and how many of those no other baseline-B test catches
E_snr                catches   29  unique    7
E_oddeven            catches   34  unique    9
E_sec05              catches   91  unique    7
E_sec_any            catches   88  unique    5
E_dmm                catches    6  unique    0
E_seasons            catches   17  unique    6
E_ntr                catches   34  unique   13
E_size_leo           catches    8  unique    2
E_duration           catches   38  unique    8
E_spoc_centroid      catches  202  unique   91
E_spoc_ghost         catches   16  unique    0
E_spoc_oddeven       catches   43  unique    3
E_spoc_secondary     catches   39  unique    5
E_ephem_match        catches   20  unique   10
N2a_gaia_eb_neighbour catches   62  not caught by any baseline-B test   13
N3b_gaia_rv_scatter  catches   96  not caught by any baseline-B test   26
N3a_gaia_rv_katz     catches  102  not caught by any baseline-B test   31

```
