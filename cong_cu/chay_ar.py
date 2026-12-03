import pickle, time, sys, pandas as pd, numpy as np
from he_thong import *
t=time.time()
B=pickle.load(open('B.pkl','rb')); B=chuan_bi(B); print('chuan_bi', round(time.time()-t), 's', flush=True)
pickle.dump(B, open('B2.pkl','wb'))
GD={'2012–2020':('2012-02-06','2020-12-31'),'2021–2026':('2021-01-01','2026-11-25'),'2012–2026':(None,None)}
for ten,kw in [('A',{}),('R',dict(cau_truc_nen=False,thoat_ut=False))]:
    eq,ex,L=chay(B,**kw)
    for g,(a,b) in GD.items():
        r=tom_tat(eq,ex,L,a,b); print(ten,g,{k:round(v,3) for k,v in r.items()})
    print(L.ly_do.value_counts().to_dict())
    L.to_csv(f'lenh_{ten}.csv',index=False)
print(round(time.time()-t),'s')
