import sys,glob,json,numpy as np; sys.path.insert(0,'scripts'); import ses
from multiprocessing import Pool
def one(fn):
    tic=fn.split('/')[-1][:-4]
    try: L=ses.load(fn)
    except Exception as e: return tic,None,None,None
    out=[]
    for sg in (1,-1):
        ev=ses.search(L,sg,thr=5.0)
        out.append([[float(x[0]),float(x[1]),float(x[2]),float(x[3]),int(x[4])] for x in ev])
    cams={int(s):int(c) for s,c in zip(*np.unique(np.c_[L['s'],L['cam']],axis=0).T)}
    return tic,out[0],out[1],cams
if __name__=='__main__':
    fs=sorted(glob.glob('lc/*.npz'))
    with Pool(4) as p, open(sys.argv[1],'w') as o:
        for i,(tic,a,b,c) in enumerate(p.imap_unordered(one,fs,chunksize=20)):
            o.write(json.dumps(dict(tic=tic,dip=a,inv=b,cam=c))+'\n')
            if i%2000==0: print(i,flush=True)
