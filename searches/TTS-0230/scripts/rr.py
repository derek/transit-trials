import io, requests, pyarrow.parquet as pq, pyarrow as pa, pyarrow.compute as pc
BASE='https://cdn.gea.esac.esa.int/Gaia/gdr4/'
import threading
_tl=threading.local()
def sess():
    if not hasattr(_tl,'s'): _tl.s=requests.Session()
    return _tl.s
class HF(io.RawIOBase):
    def __init__(s, url):
        s.url=url; s.pos=0; s.n=0
        h=sess().get(url, headers={'Range':'bytes=0-0'}, timeout=60); h.raise_for_status(); s.size=int(h.headers['Content-Range'].split('/')[-1])
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.pos
    def seek(s, off, wh=0):
        s.pos = off if wh==0 else (s.pos+off if wh==1 else s.size+off); return s.pos
    def read(s, n=-1):
        if n<0: n=s.size-s.pos
        if n==0 or s.pos>=s.size: return b''
        end=min(s.pos+n, s.size)-1
        for t in range(5):
            try:
                r=sess().get(s.url, headers={'Range':f'bytes={s.pos}-{end}'}, timeout=120); r.raise_for_status(); break
            except Exception as e:
                if t==4: raise
                import time; time.sleep(2*(t+1))
        b=r.content; s.pos+=len(b); s.n+=len(b); return b
    def readinto(s, b):
        d=s.read(len(b)); b[:len(d)]=d; return len(d)
def rows(path, sids, cols=None):
    f=HF(BASE+path); pf=pq.ParquetFile(f)
    md=pf.metadata; ci=pf.schema_arrow.get_field_index('source_id')
    want=[]
    for g in range(md.num_row_groups):
        st=md.row_group(g).column(ci).statistics
        if st is None or not st.has_min_max or any(st.min<=x<=st.max for x in sids): want.append(g)
    tabs=[]
    for g in want:
        t=pf.read_row_group(g, columns=cols)
        t=t.filter(pc.is_in(t['source_id'], value_set=pa.array(sids, pa.int64())))
        if t.num_rows: tabs.append(t)
    return (pa.concat_tables(tabs) if tabs else None), pf.schema_arrow, f.n, md.num_row_groups, len(want)
