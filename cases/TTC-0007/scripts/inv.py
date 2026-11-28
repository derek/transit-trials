import numpy as np,sys,srch3,json
def run(tic):
    t,f,sd=srch3.prep(f'lcs/{tic}.npz')
    P,tot,per=srch3.search(t,f,sd); z=srch3.sde(tot)
    P2,tot2,_=srch3.search(t,2-f,sd); z2=srch3.sde(tot2)
    j=np.argmax(z); j2=np.argmax(z2)
    return dict(tic=tic,P=P[j],sde=z[j],dchi=tot[j],inv_P=P2[j2],inv_sde=z2[j2],inv_dchi=tot2[j2])
if __name__=='__main__':
    for t in sys.argv[1:]: print(json.dumps(run(int(t))),flush=True)
