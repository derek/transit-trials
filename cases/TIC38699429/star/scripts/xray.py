import json, numpy as np, re
d_pc=1000/17.417658899529695; D=d_pc*3.0857e18
Lbol=0.00179576431*3.828e33   # TIC v8.2 luminosity
out={'Lbol_erg_s':Lbol,'dist_pc':d_pc}
for s in ['DR1_eRASS1','DR2_eRASSc3']:
    u=json.load(open(f'ul_{s}.json')); F=u['UL_B']; LX=4*np.pi*D**2*F
    out[s]=dict(flux_ul_0p2_2p3keV=F,exposure_s=u['Exposure'],LX_ul=LX,LX_Lbol_ul=LX/Lbol)
x=open('dr2_cone.xml').read()
rows=re.findall(r'<TR><TD>([^<]*)</TD><TD>[^<]*</TD><TD>([^<]*)</TD><TD>([^<]*)</TD>',x)
ra0,de0=66.18978863,-62.00845505
out['eRASS3_sources_within_2arcmin']=[dict(name=n,sep_arcsec=round(float(np.hypot((float(a)-ra0)*np.cos(np.radians(de0)),float(b)-de0))*3600,1)) for n,a,b in rows]
json.dump(out,open('xray_summary.json','w'),indent=1); print(json.dumps(out,indent=1))
