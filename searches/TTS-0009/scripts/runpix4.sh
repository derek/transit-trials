cd ~/work/rv/scripts
for t in 177037840 235057120 307036187 45636452 238334463 384482338 237926599 25154148; do for i in none target nbr; do echo "$t $i"; done; done | xargs -P 3 -n 2 sh -c 'python3 s_pix.py $0 $1 > ~/work/rv/$0/pix_$1.log 2>&1; echo done $0 $1'
