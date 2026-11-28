#!/bin/sh
# args: root tic inj nbr_id off
cd ~/work/$1/scripts
export PIX_OFF=$5 PIX_SCALE=1.0 NBR_ID=$4
python3 s_pix_cal.py $2 $3 > ~/work/$1/$2/calpix_$3_$5.log 2>&1
tag=$(python3 -c "o=float('$5');i='$3';n='$4';print(f\"{i}{n[-6:] if i=='nbr' else ''}_o{o:.2f}_x1.0\")")
python3 s_host.py $2 $tag > ~/work/$1/$2/calhost_$tag.log 2>&1
echo done $1 $2 $tag
