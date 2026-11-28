import requests,pandas as pd,io,sys
C={38699429:(66.188279,-62.008524,4676612253064169344),167088080:(95.837970,-69.406327,5279535501477508224),289623211:(254.189709,63.315060,1631611866198792448),353875121:(271.319605,59.781088,2152640052593221888)}
U='https://gea.esac.esa.int/tap-server/tap/sync'
for k,(ra,de,g) in C.items():
    q=f"select source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,ruwe,non_single_star,phot_variable_flag,radial_velocity_error,DISTANCE(POINT({ra},{de}),POINT(ra,dec))*3600 as sep from gaiadr3.gaia_source where 1=CONTAINS(POINT(ra,dec),CIRCLE({ra},{de},0.035)) order by sep"
    r=requests.post(U,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=120)
    d=pd.read_csv(io.StringIO(r.text)); print('TIC',k); print(d.round(3).head(12).to_string())
