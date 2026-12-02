#!/bin/bash
# usage: q.sh ari|esa "ADQL"
case $1 in ari) U=https://gaia.ari.uni-heidelberg.de/tap/sync;; esa) U=https://gea.esac.esa.int/tap-server/tap/sync;; esac
curl -sS -m 180 --retry 5 --retry-delay 8 --retry-all-errors "$U" --data-urlencode "REQUEST=doQuery" --data-urlencode "LANG=ADQL" --data-urlencode "FORMAT=csv" --data-urlencode "QUERY=$2"
