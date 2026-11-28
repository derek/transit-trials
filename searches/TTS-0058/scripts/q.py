import requests,sys,time,io
TAP='https://gaia.ari.uni-heidelberg.de/tap/sync'
def q(adql,fmt='csv',timeout=300):
    r=requests.post(TAP,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT=fmt,QUERY=adql),timeout=timeout)
    r.raise_for_status(); return r.text
if __name__=='__main__':
    t=time.time(); print(q(sys.argv[1])[:2000]); print('s',time.time()-t)
