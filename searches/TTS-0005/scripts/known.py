import pandas as pd
def known_dict():
    toi=pd.read_csv('toi.csv'); ct=pd.read_csv('ctoi.csv'); ps=pd.read_csv('ps.csv'); tce=pd.read_csv('tce_all.csv')
    ps['tic']=ps.tic_id.str.replace('TIC ','').astype(float)
    K={}
    def add(tics,Ps,srcs):
        for t,P,s in zip(tics,Ps,srcs):
            if t==t: K.setdefault(int(t),[]).append((P,s))
    add(toi['TIC ID'],toi['Period (days)'],'TOI '+toi.TOI.astype(str)+' '+toi['TFOPWG Disposition'].astype(str))
    add(ct['TIC ID'],ct['Period (days)'],'CTOI '+ct.CTOI.astype(str))
    add(ps.tic,ps.pl_orbper,ps.pl_name)
    add(tce.tic,tce.P,'SPOC TCE '+tce.src.str[:30])
    return K
