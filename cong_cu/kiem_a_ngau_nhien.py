"""30 lần vào lệnh ngẫu nhiên (cùng phễu, cùng cách thoát R), tiền nhàn rỗi gửi ngân hàng: phân bố Sharpe, Sortino."""
import pickle, numpy as np, pandas as pd
from he_thong import *
from kiem_a import rf_ngay, thuoc_do, GD
B = pickle.load(open('B2.pkl', 'rb')); X = B['X']; MEM = B['MEM']
ms = [m for m in X if m in MEM.columns]
n_sos = sum(int((X[m].sos.values & MEM[m].values).sum()) for m in ms)
n_ng = sum(int((MEM[m].values & X[m].close.notna().values).sum()) for m in ms)
p = n_sos / n_ng; print('tần suất SOS', round(p, 4))
rows = []
for seed in range(30):
    rg = np.random.default_rng(seed)
    S = {m: (rg.random(len(B['ngay'])) < p) & X[m].close.notna().values for m in ms}
    for ten, kw in [('R', {}), ('R + thế giới cấm + khối ngoại rổ 5 phiên', dict(the_gioi='cam', kn='ro5'))]:
        eq, ex, L = chay(B, cau_truc_nen=False, thoat_ut=False, sos_thay=S, **kw)
        rf = rf_ngay(eq.index); r = eq.pct_change() + (1 - ex.shift(1)) * rf
        for g, (a, b) in GD.items():
            s = slice(a, b); l = L[(L.vao >= a) & (L.vao <= b)] if len(L) else L
            rows.append(dict(seed=seed, ban=ten, gd=g, dau_tu=ex.loc[s].mean(), lenh=len(l), lai=l.lai_pct.mean() if len(l) else np.nan, **thuoc_do(r.loc[s], rf.loc[s])))
T = pd.DataFrame(rows); T.to_csv('ngau_nhien_a.csv', index=False)
q = T.groupby(['ban', 'gd'])[['sharpe', 'sortino', 'cagr', 'dd', 'dau_tu', 'lenh', 'lai']].quantile([0.05, 0.5, 0.95]).unstack()
pd.set_option('display.width', 250); print(q.round(3).to_string())
