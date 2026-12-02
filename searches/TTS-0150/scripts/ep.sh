#!/bin/bash
# ep.sh OUTDIR TYPE ID...  : ESA DataLink epoch data (TYPE EPOCH_PHOTOMETRY etc.), retry until CSV
OUT=$1; TYPE=$2; shift 2; mkdir -p $OUT
for ID in "$@"; do
  f=$OUT/${TYPE,,}_$ID.csv; [ -s $f ] && continue
  for k in $(seq 1 12); do
    curl -sS -m 180 -o $f.tmp "https://gea.esac.esa.int/data-server/data?RETRIEVAL_TYPE=$TYPE&RELEASE=Gaia+DR4&ID=Gaia+DR4+$ID&FORMAT=csv&VALID_DATA=false" 2>>$OUT/ep_err.log
    if [ -s $f.tmp ] && ! head -c 300 $f.tmp | grep -q '<'; then mv $f.tmp $f; echo "$ID ok $(wc -l <$f) lines try $k"; break; fi
    head -c 2000 $f.tmp 2>/dev/null | sed 's/<[^>]*>//g' | grep -i "message" | head -1
    sleep 20
  done
done
