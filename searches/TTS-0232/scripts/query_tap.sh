Q="$1"; URL="${2:-https://gea.esac.esa.int/tap-server/tap/sync}"
curl -s -m 120 -X POST "$URL" --data-urlencode "REQUEST=doQuery" --data-urlencode "LANG=ADQL" --data-urlencode "FORMAT=csv" --data-urlencode "QUERY=$Q"
