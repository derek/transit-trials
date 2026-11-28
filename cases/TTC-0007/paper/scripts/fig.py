# Figure 1 of the paper: (a) folded light curve, (b) per-sector SPOC-style S/N, (c) companion-host test, (d) search null.
import numpy as np, json, glob, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import tfit
B,O,A,G,TX,TX2='#257de0','#f47230','#00b894','#999999','#191919','#666666'
plt.rcParams.update({'font.size':8,'axes.edgecolor':TX2,'axes.labelcolor':TX,'xtick.color':TX2,'ytick.color':TX2,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(2,2,figsize=(7.1,5.4)); a,b,c,d=ax.ravel()
F=json.load(open('../data/tfit.json')); p=np.array([F[n][0] for n in ['t0','P','k','b','log_rho','q1','q2','jit30','jit10','jit200']])
ph=(((tfit.t-p[0])/p[1]+0.5)%1-0.5)*p[1]*24
S=np.load('../../falsify/data/lc_psf_det.npz')['s']; o=np.argsort(np.load('../../falsify/data/lc_psf_det.npz')['t'])
s_sorted=S[o]
# recover sector of points kept in tfit (same filter order as tfit)
z=np.load('../../falsify/data/lc_psf_det.npz'); P0,T00,D=11.718181,1329.5262,1.40/24
phz=(((z['t']-T00)/P0+0.5)%1-0.5)*P0; sec=z['s'][np.abs(phz)<4*D]
mod=tfit.model(p)
for msk,col,lab,off in [(sec<87,B,'2018-2023 (S1-S69)',0),(sec>=87,O,'2024-2025 held out (S87-S98)',-0.045)]:
    bins=np.arange(-4.5,4.51,10/60); i=np.digitize(ph[msk],bins)
    fb=np.array([np.mean(tfit.f[msk][i==k]) if (i==k).sum()>3 else np.nan for k in range(1,len(bins))])
    eb=np.array([np.std(tfit.f[msk][i==k])/np.sqrt((i==k).sum()) if (i==k).sum()>3 else np.nan for k in range(1,len(bins))])
    xc=0.5*(bins[1:]+bins[:-1]); a.errorbar(xc,fb+off,eb,fmt='o',ms=3,color=col,elinewidth=0.8,label=lab)
    xf=np.linspace(-4.5,4.5,2000); xs_=xf/24+p[0]; import batman
    pm=batman.TransitParams(); G_=6.674e-8; ar=(10**p[4]*G_*(p[1]*86400)**2/(3*np.pi))**(1/3)
    pm.per=p[1];pm.t0=p[0];pm.rp=p[2];pm.a=ar;pm.inc=np.degrees(np.arccos(p[3]/ar));pm.ecc=0;pm.w=90;sq=np.sqrt(p[5]);pm.u=[2*sq*p[6],sq*(1-2*p[6])];pm.limb_dark='quadratic'
    mf=batman.TransitModel(pm,xs_,supersample_factor=5,exp_time=10/1440).light_curve(pm); a.plot(xf,mf+off,color=TX,lw=1.2)
a.set_xlabel('hours from mid-transit'); a.set_ylabel('relative flux (+ offset)'); a.legend(frameon=False,loc='upper center',fontsize=7,ncol=2,bbox_to_anchor=(0.5,1.0)); a.set_ylim(0.905,1.035); a.text(4.4,0.910,'held-out data offset by $-$0.045',ha='right',fontsize=7,color=TX2)
a.set_title('(a) TIC 38699429.01, P = 11.71816 d',loc='left',fontsize=8)
# (b)
R=json.load(open('../data/cdpp_mes.json')); xs=[r['sector'] for r in R]
b.bar(range(len(R)),[r['mes_expected'] for r in R],color=B,width=0.7,label='expected from header CDPP')
b.plot(range(len(R)),[r['mes_measured'] for r in R],'o',color=O,ms=4,label='measured depth / CDPP')
b.axhline(7.1,color=TX,lw=1,ls='--'); b.text(len(R)-0.5,7.3,'SPOC threshold 7.1',ha='right',fontsize=7,color=TX)
b.set_xticks(range(0,len(R),3)); b.set_xticklabels([xs[i] for i in range(0,len(R),3)]); b.set_xlabel('TESS sector'); b.set_ylabel('single-sector S/N (MES)')
b.set_ylim(0,13); b.legend(frameon=False,loc='upper left',fontsize=7,ncol=1); b.set_title('(b) Why no SPOC detection: each sector is below 7.1',loc='left',fontsize=8)
# (c)
C=json.load(open('../data/comphost.json')); beta2=json.load(open('../data/rednoise.json'))['200s']['beta']**2
mc=[x['Mc'] for x in C[1:]]; dc=[x['dchi2'] for x in C[1:]]
c.plot(mc,dc,'o-',color=B,ms=4,lw=1.5,label='white noise'); c.plot(mc,np.array(dc)/beta2,'s--',color=O,ms=4,lw=1.2,label='red-noise scaled (/%.1f)'%beta2)
for y in (9,25): c.axhline(y,color=G,lw=0.8,ls=':'); c.text(0.076,y*1.08,'%d'%y,fontsize=7,color=TX2)
c.set_yscale('log'); c.set_yticks([3,5,10,20,50,80]); c.set_yticklabels(['3','5','10','20','50','80']); c.minorticks_off(); c.set_xlabel(r'mass of hypothetical companion host ($M_\odot$)'); c.set_ylabel(r'$\Delta\chi^2$ vs. planet on target')
c.legend(frameon=False,fontsize=7,loc='upper right'); c.set_title('(c) Planet around an unseen companion?',loc='left',fontsize=8)
# (d)
N=[json.loads(l) for f in glob.glob('../data/null_search*.jsonl') for l in open(f)]
seen={};[seen.setdefault(r['tic'],r) for r in N if 'inv_sde' in r]; inv=np.array([r['inv_sde'] for r in seen.values()])
bins=np.logspace(np.log10(3),np.log10(600),45); d.hist(inv,bins=bins,color=B)
d.set_xscale('log'); d.set_xticks([5,9,20,50,127,500]); d.set_xticklabels(['5','9','20','50','127','500']); d.minorticks_off()
d.axvline(9,color=TX,ls='--',lw=1); d.text(9.6,d.get_ylim()[1]*0.70,'search\nthreshold 9',fontsize=7)
d.axvline(127,color=O,lw=2); d.text(120,d.get_ylim()[1]*0.93,'TIC 38699429.01',fontsize=7,ha='right',color=TX)
d.text(40,d.get_ylim()[1]*0.30,'variable stars',fontsize=7,ha='center',color=TX2)
d.set_xlabel('top SDE per star, inverted light curves'); d.set_ylabel('stars')
d.set_title('(d) Search null rebuilt from %d random stars'%len(inv),loc='left',fontsize=8)
fig.tight_layout(); fig.savefig('../figures/fig1.pdf'); fig.savefig('../figures/fig1.png',dpi=200)
print('inv SDE n=%d max %.1f, n>9: %d, quiet-star max (excluding >20): %.1f'%(len(inv),inv.max(),(inv>9).sum(),inv[inv<20].max()))
