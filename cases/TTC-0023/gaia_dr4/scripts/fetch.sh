#!/bin/bash
# fetch.sh IDS -> writes t_<table>.csv for each table, retrying until it gets CSV
IDS="$1"; shift
for T in "$@"; do
  out=t_${T}.csv; [ -s $out ] && head -c 12 $out | grep -q -v '<' && continue
  for k in $(seq 1 30); do
    curl -sS -m 120 https://gaia.ari.uni-heidelberg.de/tap/sync --data-urlencode REQUEST=doQuery --data-urlencode LANG=ADQL --data-urlencode FORMAT=csv --data-urlencode "QUERY=SELECT * FROM gaiadr4.$T WHERE source_id IN ($IDS)" -o $out.tmp 2>>err.log
    if [ -s $out.tmp ] && ! grep -q '<' <(head -c 300 $out.tmp); then mv $out.tmp $out; echo "$T ok $(($(wc -l <$out)-1)) rows try $k"; break; fi
    sleep 10
  done
done
