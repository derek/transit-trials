cd ~/work/rv/scripts
for t in 238334463 237926599 25154148 177037840; do for i in none target nbr; do echo "$t $i"; done; done | xargs -P 3 -n 2 sh -c 'python3 s_pix.py $0 $1 > ~/work/rv/$0/pix_$1.log 2>&1 && python3 s_host.py $0 $1 > ~/work/rv/$0/host_$1.log 2>&1; echo done $0 $1'
