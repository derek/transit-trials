import requests
V="https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
cats=["J/A+A/652/A120","J/ApJS/258/16","J/ApJ/912/123","II/366","J/ApJS/237/28","J/AJ/156/241","J/ApJS/249/18","B/vsx","B/gcvs","J/ApJS/268/4","J/ApJS/279/50","I/358/veb","I/358/vclassre","J/MNRAS/486/1907","J/AJ/162/170","J/ApJS/272/30","J/A+A/664/A96","J/MNRAS/510/2780","J/AJ/167/31"]
stars={'65538814':(108.318048,-29.532090),'53820968':(103.678071,-28.948485),'64143368':(106.425322,-27.285894),'64143376':(106.420367,-27.281605),'96795845':(105.054416,-31.383520)}
for k,(ra,de) in stars.items():
    print('==',k)
    for c in cats:
        try:
            t=requests.get(V,params={'-source':c,'-c':f'{ra} {de}','-c.rs':'30','-out.add':'_r','-out.max':'5'},timeout=120).text
        except Exception as e: print(' ',c,'ERR'); continue
        rows=[l for l in t.splitlines() if l and not l.startswith('#') and not l.startswith('-') ]
        hdr=[l for l in t.splitlines() if l.startswith('#Title')]
        n=max(0,len(rows)-2*t.count('#Table'))  # crude: subtract header+units per table
        if n>0: print(' ',c,'HIT',n, hdr[:1]); print('   ', rows[:4])
