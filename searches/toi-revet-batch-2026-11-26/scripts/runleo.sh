cd ~/work/rv/scripts
for t in 307036187 45636452 238334463 384482338 237926599 177037840 235057120 25154148; do for i in none empty oddeven secondary vshape big; do python3 s_leo.py $t $i > ~/work/rv/$t/leo_$i.log 2>&1; echo done $t $i; done; done
