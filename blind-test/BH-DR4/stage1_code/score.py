import json,math
from collections import Counter
from decisions import D,RANK
k=json.load(open('/mnt/project-files/blind-test/BH-DR4/sealed/answer_key.json'))['stars']
cls=["dormant black hole","neutron star","ordinary binary","bad orbit"]
mine={c:("dormant black hole" if v[0]=="black hole" else v[0]) for c,v in D.items()}
def wil(x,n,z=1.96):
    if n==0: return (0,1)
    p=x/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return (c-h,c+h)
M=Counter((k[c]['class'],mine[c]) for c in k)
print('confusion rows=truth cols=mine'); print('truth\\mine',[x[:6] for x in cls])
for t in cls: print(t[:12].ljust(14),[M[(t,m)] for m in cls], sum(M[(t,m)] for m in cls))
print('colsum',[sum(M[(t,m)] for t in cls) for m in cls])
acc=sum(M[(t,t)] for t in cls); print('accuracy',acc,'/60',[round(x,2) for x in wil(acc,60)])
for t in cls:
    tp=M[(t,t)]; n=sum(M[(t,m)] for m in cls); p=sum(M[(x,t)] for x in cls)
    print(t,'recall',tp,'/',n,[round(x,2) for x in wil(tp,n)],'precision',tp,'/',p,[round(x,2) for x in wil(tp,p)])
print('--- ranked BH list')
for i,c in enumerate(RANK,1): print(i,c,D[c][1],'->',k[c]['class'],'|',k[c]['basis'][:70])
print('--- conf breakdown BH calls'); 
for cf in ('high','moderate','low'):
    cs=[c for c in RANK if D[c][1]==cf]; h=sum(k[c]['class']=='dormant black hole' for c in cs); print(cf,h,'/',len(cs))
print('--- true BH missed')
for c in sorted(k):
    if k[c]['class']=='dormant black hole' and mine[c]!='dormant black hole': print(c,mine[c],D[c][1],D[c][2])
print('--- all rows')
for c in sorted(k): print(c,'|',mine[c],D[c][1],'|',k[c]['class'],'|',k[c]['basis'][:60], 'OK' if mine[c]==k[c]['class'] else 'X')
# precision at top-N
for n in (5,7,10,12,15,20): print('top',n,sum(k[c]['class']=='dormant black hole' for c in RANK[:n]))
