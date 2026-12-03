"""F6 với trần ngành có sẵn trong framework (30% NAV = tối đa 3/10 mã một ngành) và danh mục tại phiên cuối."""
import sys, pickle, numpy as np, pandas as pd
import nhan_to as N
from kiem_a import rf_ngay, thuoc_do
B = pickle.load(open('B2.pkl', 'rb')); ngay = B['ngay']; MN = B['MA_NGANH']
q, p = N.doc_vndirect(sys.argv[1]); C, goc = N.bang_gia(B, p); CB = N.co_ban(q)
KQ = pickle.load(open('nhan_to_kq.pkl', 'rb')); FT = pickle.load(open('nhan_to_thang.pkl', 'rb')); nc = KQ['ngay_cuoi']
rf = rf_ngay(ngay[ngay >= '2012-01-01']).reindex(ngay); COLS = ['EY', 'BM', 'ROE', 'MOM']
def chon_tran(F, cuoi, n=10, tran=3):
    d = F[COLS].dropna(); d = d[[MN.get(m) not in cuoi for m in d.index]]
    s = d.rank(pct=True).mean(axis=1).sort_values(ascending=False); out = []; dem = {}
    for m in s.index:
        g = MN.get(m, m)
        if dem.get(g, 0) < tran: out.append(m); dem[g] = dem.get(g, 0) + 1
        if len(out) == n: break
    return out, s
ds = [chon_tran(FT[t], B['nganh_cuoi'][int(ngay.get_loc(t))])[0] for t in nc]
r = N.mo_phong(C, nc, ds, ngay[-1]); ew = KQ['RET']['Tỷ trọng đều VN30 | T0']
for ten, x0 in (('F6 trần ngành 3 mã T0', r), ('F6 trần ngành 3 mã T1', N.lop_t1(B, r, rf))):
    for g, (a, b) in N.GD.items():
        x = x0.loc[a:b].dropna(); d = thuoc_do(x, rf.reindex(x.index))
        e = (N.thang(x) - N.thang(ew)).loc[a:b].dropna()
        print(ten, g, 'cagr %.3f dd %.3f sharpe %.2f vượt EW/tháng %.4f t %.2f' % (d['cagr'], d['dd'], d['sharpe'], e.mean(), e.mean() / e.std() * np.sqrt(len(e))))
t = ngay[-1]; F = N.nhan_to_thang(B, C, goc, CB, t)
ds_now, s = chon_tran(F, B['nganh_cuoi'][len(ngay) - 1])
print('\nPhiên', t.date(), 'tầng 1 (VN-Index > MA50):', bool(B['tang1'][-1]), '| ngành nhóm cuối:', B['nganh_cuoi'][-1])
tb = F.copy(); tb['diem'] = s; tb['nganh'] = [MN.get(m, '') for m in tb.index]; tb['PE'] = 1 / tb.EY; tb['PB'] = 1 / tb.BM
print(tb.sort_values('diem', ascending=False)[['nganh', 'diem', 'PE', 'PB', 'ROE', 'MOM']].round(2).to_string())
print('Danh mục F6 có trần ngành:', ds_now)
