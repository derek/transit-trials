cd ~/work/rv/scripts
jobs=""
for t in 307036187 45636452 384482338 237926599 177037840 235057120 238334463 25154148; do
  for s in qlp tess-spoc; do [ -f ~/work/rv/$t/lc_$s.npz ] && echo "$t $s"; done
done | xargs -P 4 -n 2 sh -c 'python3 s_fit.py $0 $1 5000 > ~/work/rv/$0/fit_$1.log 2>&1; echo done $0 $1'
