import sys,time
from q import q
name,ra,dec,rad=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4])
adql=f"""SELECT source_id,ra,dec,parallax,parallax_over_error,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe,
 phot_variable_flag,non_single_star,has_epoch_photometry,radial_velocity
FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{rad}))
 AND phot_g_mean_mag BETWEEN 13.5 AND 16.5 AND parallax>=1 AND parallax_over_error>=5
 AND bp_rp BETWEEN 0.45 AND 1.8"""
t=time.time()
txt=q(adql,timeout=1500)
open(f'gaia_{name}.csv','w').write(txt)
print(name,txt.count('\n')-1,'rows',round(time.time()-t),'s')
