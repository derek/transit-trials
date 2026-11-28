#!/bin/sh
# eROSITA-DE upper limits (Tubin-Arenas+2024 method) and eRASS:3 catalogue cone at the target, plus AB Dor control
for s in DR1_eRASS1 DR2_eRASSc3; do
  curl -s "https://erosita.mpe.mpg.de/erodat/upperlimit/service?ra=66.18979&dec=-62.00846&band=024&dr_survey=$s" > ul_$s.json
done
curl -s "https://erosita.mpe.mpg.de/erodat/catalogue/SCS?CAT=DR2_Main&RA=66.18979&DEC=-62.00846&SR=0.0333&VERB=1" > dr2_cone.xml
curl -s "https://erosita.mpe.mpg.de/erodat/catalogue/SCS?CAT=DR2_Main&RA=82.18651&DEC=-65.44967&SR=0.0167&VERB=1" > dr2_cone_ABDor_control.xml
