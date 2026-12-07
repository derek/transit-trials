import sys, os, urllib.request, concurrent.futures as cf
B='https://cdn.gea.esac.esa.int/Gaia/gdr4/Non-single_stars/NssTwoBodyOrbit/'
L=[l.split('\t') for l in urllib.request.urlopen(B+'_data_file_sizes.txt',timeout=60).read().decode().strip().split('\n')]
def job(x):
    p,s=x[0].lstrip('./'),int(x[1]); out='nss/'+os.path.basename(p)
    if os.path.exists(out) and os.path.getsize(out)==s: return 1
    for k in range(4):
        try:
            d=urllib.request.urlopen(B+p,timeout=120).read()
            if len(d)==s:
                open(out,'wb').write(d); return 1
        except Exception as e: err=e
    print('FAIL',p,flush=True); return 0
with cf.ThreadPoolExecutor(16) as ex: r=list(ex.map(job,L))
print('done',sum(r),len(L))
