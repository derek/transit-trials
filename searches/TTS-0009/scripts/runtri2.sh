cd ~/work/rv/scripts
for t in 237926599 238334463 177037840 235057120 25154148; do for s in 1 2 3; do
  if mkdir ~/work/rv/$t/.tri_lock_$s 2>/dev/null; then
    [ -s ~/work/rv/$t/tri_s$s.json ] || timeout 3600 python3 s_tri.py $t $s > ~/work/rv/$t/tri_s$s.log 2>&1; echo done $t $s
  fi
done; done
