import pandas as pd,json,sys,vet,warnings; warnings.filterwarnings('ignore')
d=pd.read_csv(sys.argv[1]); d=d[d.new]
with open(sys.argv[2],'w') as fo:
    for t,P in zip(d.tic,d.P):
        try: o=vet.vet(int(t),float(P))
        except Exception as e: o=dict(tic=int(t),err=str(e))
        fo.write(json.dumps(o)+'\n'); fo.flush()
