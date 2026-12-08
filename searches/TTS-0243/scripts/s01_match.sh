cd "$(dirname "$0")/../data"
Q="SELECT t.toi,t.tic,t.per AS toi_per,t.rp AS toi_rp,o.source_id,o.solution_type,o.period,o.period_error,o.eccentricity,o.semi_major_axis,o.parallax,o.significance,o.inclination FROM tap_upload.t AS t JOIN gaiadr4.nss_two_body_orbit AS o ON 1=CONTAINS(POINT('ICRS',o.ra,o.dec),CIRCLE('ICRS',t.ra,t.dec,0.0008))"
for f in chunk_*.vot; do o=${f%.vot}.csv; [ -s $o ] && ! grep -q VOTABLE $o && continue
 curl -s -m 100 -X POST https://gea.esac.esa.int/tap-server/tap/sync -F REQUEST=doQuery -F LANG=ADQL -F FORMAT=csv --form-string "QUERY=$Q" -F UPLOAD=t,param:t -F t=@$f -o $o; done
