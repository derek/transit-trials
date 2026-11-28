cd ~/work/rv/scripts
for t in 384482338 237926599 238334463 177037840 235057120 25154148; do for s in 1 2 3; do timeout 3600 python3 s_tri.py $t $s > ~/work/rv/$t/tri_s$s.log 2>&1; echo done $t $s; done; done
