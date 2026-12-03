import pickle, sys, numpy as np, pandas as pd
B = pickle.load(open('B2.pkl','rb')); ngay = B['ngay']; T=len(ngay)
F={}
for l in open('bctc/co_chat_luong_rle.txt',encoding='utf-8').read().strip().split('\n'):
    t,*e=l.split(' '); g=t.split('*')[1] if '*' in t else 'N'; t=t.split('*')[0]
    F[t]=(g,[(pd.Timestamp('20'+x[:2]+'-'+x[2:4]+'-'+x[4:6]),x[6:]) for x in e])
def co(m,d):
    if m not in F or F[m][0]!='N': return None
    s=None
    for dd,x in F[m][1]:
        if dd<=d: s=x
    return s
for he in 'AR':
    L=pd.read_csv(f'lenh_{he}.csv',parse_dates=['vao','ra'])
    L['f']=[co(m,d) for m,d in zip(L.ma,L.vao)]
    L['chan']=L.f.map(lambda s: isinstance(s,str) and '0' in s)
    L['co_du_lieu']=L.f.notna()
    print(he,'tổng',len(L),'có dữ liệu BCTC',L.co_du_lieu.sum(),'bị chặn',L.chan.sum())
    for k,g in L.groupby('chan'): print('  chan=',k,'n',len(g),'lãi TB %.2f%%'%(100*g.lai_pct.mean()),'thắng %.0f%%'%(100*(g.lai_pct>0).mean()),'tổng lãi cộng dồn %.2f'%g.lai_pct.sum())
    g=L[L.co_du_lieu&~L.chan]; print('  có dữ liệu & đạt: n',len(g),'lãi TB %.2f%%'%(100*g.lai_pct.mean()))
    print('  chặn theo mã:',L[L.chan].groupby('ma').lai_pct.agg(['count','mean']).round(3).to_dict('index'))
    # t-test chênh lệch chặn vs không chặn (trong nhóm có dữ liệu)
    a=L[L.chan].lai_pct; b=L[L.co_du_lieu&~L.chan].lai_pct
    se=np.sqrt(a.var()/len(a)+b.var()/len(b)); print('  chênh (chặn − đạt) %.2f%% , t=%.2f'%(100*(a.mean()-b.mean()),(a.mean()-b.mean())/se))
