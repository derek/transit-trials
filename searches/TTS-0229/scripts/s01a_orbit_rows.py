import glob, pandas as pd, numpy as np, pyarrow.parquet as pq, pyarrow as pa
from multiprocessing import Pool
C=pd.read_csv('/mnt/project-files/discovery-gaia-dr4/wobble/dr4_run/candidates_labelled.csv.gz')
ids=pa.array(C.source_id.astype('int64').unique())
def one(f):
    t=pq.read_table(f); import pyarrow.compute as pc
    return t.filter(pc.is_in(t['source_id'],value_set=ids)).to_pandas()
if __name__=='__main__':
    fs=sorted(glob.glob('nss/*.parquet'))
    print(pq.read_schema(fs[0]).names)
    with Pool(4) as p: o=pd.concat(p.map(one,fs),ignore_index=True)
    print(len(o), o.source_id.nunique(), o.solution_type.value_counts().to_dict())
    o.to_parquet('cand_orbits.parquet')
