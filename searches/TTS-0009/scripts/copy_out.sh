# copy small outputs into the transit-trial case folders and the project folder
R=/home/user/transit-trial
for t in 307036187 45636452 384482338 237926599 177037840 235057120 238334463 25154148; do
  d=$R/cases/TIC$t; mkdir -p $d/data $d/figures
  (cd ~/work/rv/$t && cp -f *.json $d/data/ 2>/dev/null; cp -f hostfit3_*.csv tri_probs_s*.csv $d/data/ 2>/dev/null; cp -f figures/*.png $d/figures/; rm -f $d/data/numbers.json; cp numbers.md $d/numbers.md)
done
