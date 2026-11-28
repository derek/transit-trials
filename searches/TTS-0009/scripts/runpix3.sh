cd ~/work/rv/scripts
while pgrep -f runpix2.sh >/dev/null; do sleep 30; done
for j in "45636452 target" "45636452 nbr" "238334463 target" "238334463 nbr"; do echo $j; done | xargs -P 3 -n 2 sh -c 'python3 s_pix.py $0 $1 > ~/work/rv/$0/pix_$1.log 2>&1; echo done $0 $1'
