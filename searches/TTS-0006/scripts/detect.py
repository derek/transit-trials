"""Apply the frozen star-level cutoffs (threshold.json) to a run's star table."""
import pandas as pd, json, sys
import search as S
def detect(mode):
    T=json.load(open(f'{S.ROOT}/threshold.json')); own=T['own_null']
    R=pd.read_csv(f'{S.ROOT}/stars_{mode}.csv')
    o=lambda t,k: own.get(str(t),{}).get(k,0.0)
    R['cut1']=[max(T['gumbel_0p1pct_survey'],o(t,'s1')) for t in R.tic]
    for k in ('s2','s3','s4','s5'): R['cut'+k[1]]=[max(T['multi_cut'][k],o(t,k)) for t in R.tic]
    for k in '12345': R['det'+k]=R['s'+k]>R['cut'+k]+1e-6   # own-null cut equals own value: csv/json rounding
    R['detected']=R[[f'det{k}' for k in '12345']].any(axis=1)
    return R
if __name__=='__main__':
    R=detect(sys.argv[1] if len(sys.argv)>1 else 'real')
    print(R[R.detected].to_string()); print(R[R.tic==260128333].to_string())
