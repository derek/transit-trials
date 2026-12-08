cd "$(dirname "$0")"
for id in $(cut -d, -f1 ../data/orbits.csv | tail -n +2 | sort -u); do
  [ -f ../data/rv_$id.parquet ] || python3 s01_gaia_bulk.py Spectroscopy/RvsEpochParametersSingle $id ../data/rv_sizes.txt ../data/rv_$id.parquet >/dev/null 2>&1 || echo "no rows $id"
done
