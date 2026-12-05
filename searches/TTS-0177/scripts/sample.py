import pandas as pd
R='/home/user/transit-trials/searches/'
rows=[]
for tts,f,stcol in [('0002','TTS-0002/etv_summary.csv',None),('0060','TTS-0060/data/etv_summary.csv','status'),('0074','TTS-0074/data/etv_summary.csv','status'),('0090','TTS-0090/data/etv_summary.csv','status')]:
    d=pd.read_csv(R+f)
    if stcol: d=d[d[stcol]=='timed']
    for _,r in d.iterrows():
        rows.append(dict(tic=int(r.tic),src='TTS-'+tts,nsec=r.get('nsec'),span=r.get('span'),P=r.get('P_used',r.get('P'))))
s=pd.DataFrame(rows).drop_duplicates('tic')
print(len(s), s.src.value_counts().to_dict())
s.to_csv('sample.csv',index=False)
