from transit import data, periodic
P={287846583:1.76207,303558359:0.84078,30495035:0.80204}
for tic,p in P.items():
    L=data.load(tic); st=data.star(tic,gaia=False)
    for inv in (False,True):
        r=periodic.search(L,st,invert=inv,pmin=0.5,pmax=4.0)
        pk=r['peaks']; print(tic,'gaiaP',p,'inv',inv,'n',r['n'],flush=True)
        for x in (pk[:4] if isinstance(pk,list) else [pk]): print('   ',{k:(round(v,5) if isinstance(v,float) else v) for k,v in x.items() if not hasattr(v,'__len__') or isinstance(v,str)},flush=True)
