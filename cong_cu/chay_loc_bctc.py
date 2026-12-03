"""Kiểm bộ lọc chất lượng BCTC (A: CFO 4 quý>0; B: nợ vay/vốn chủ<=1,5; C: lãi 4 quý>0 & (EBT+lãi vay)/lãi vay>=2).
Luật chốt TRƯỚC khi xem kết quả. Cờ có hiệu lực từ ngày công bố giả định (quý+45 ngày, Q4 +90).
Dùng: python3 -I chay_loc_bctc.py <co_chat_luong_rle.txt>"""
import pickle, sys, numpy as np, pandas as pd
from he_thong import *
B = pickle.load(open('B2.pkl', 'rb')); ngay = B['ngay']; T = len(ngay)
ms = [m for m in B['X'] if m in B['MEM'].columns]
F = {}
for l in open(sys.argv[1], encoding='utf-8').read().strip().split('\n'):
    t, *e = l.split(' '); nhom = t.split('*')[1] if '*' in t else 'N'; t = t.split('*')[0]
    F[t] = (nhom, [(pd.Timestamp('20' + x[:2] + '-' + x[2:4] + '-' + x[4:6]), x[6:]) for x in e])
def mang(m, dk):
    """dk: hàm (A,B,C ký tự)-> bool đạt. Không có dữ liệu/ngân hàng... -> True."""
    a = np.ones(T, bool)
    if m not in F or F[m][0] != 'N': return a
    ev = F[m][1]; idx = [int(ngay.searchsorted(d)) for d, _ in ev]
    for k, (d, s) in enumerate(ev):
        j = idx[k]; j2 = idx[k + 1] if k + 1 < len(ev) else T
        a[j:j2] = dk(*s)
    return a
bien = {
 'ABC (chính)': lambda A,B_,C: not (A=='0' or B_=='0' or C=='0'),
 'chỉ A (CFO)': lambda A,B_,C: A!='0',
 'chỉ B (đòn bẩy)': lambda A,B_,C: B_!='0',
 'chỉ C (lãi/bù lãi vay)': lambda A,B_,C: C!='0',
}
GD = {'2012–2020': ('2012-02-06','2020-12-31'), '2021–2026': ('2021-01-01','2026-11-25'), '2012–2026': (None,None)}
rows = []
def ghi(ten, kw, loc):
    eq, ex, L = chay(B, loc=loc, **kw)
    for g, (a, b) in GD.items():
        r = tom_tat(eq, ex, L, a, b); rows.append(dict(he=ten, giai_doan=g, **r))
    return L
for he, kw in [('A', {}), ('R', dict(cau_truc_nen=False, thoat_ut=False))]:
    L0 = ghi(he + ' không lọc', kw, None); L0['he'] = he
    for ten, dk in bien.items():
        loc = {m: mang(m, dk) for m in ms}
        chan = {m: 1 - loc[m].mean() for m in ms if F.get(m, ('X',))[0] == 'N'}
        L = ghi(he + ' ' + ten, kw, loc)
        if ten.startswith('ABC'): L.to_csv(f'lenh_{he}_locABC.csv', index=False)
    # đối chứng: chặn ngẫu nhiên cùng tỷ lệ theo mã (khối 20 phiên), 30 hạt
    dkc = bien['ABC (chính)']; base = {m: mang(m, dkc) for m in ms}
    out = []
    for sd in range(30):
        rg = np.random.default_rng(sd); loc = {}
        for m in ms:
            r = 1 - base[m].mean()
            if r == 0: loc[m] = base[m]; continue
            blk = rg.random(int(np.ceil(T / 20))) >= r
            loc[m] = np.repeat(blk, 20)[:T]
        eq, ex, L = chay(B, loc=loc, ghi_lenh=True, **kw)
        for g, (a, b) in GD.items():
            r = tom_tat(eq, ex, L, a, b); out.append(dict(he=he, giai_doan=g, **r))
    d = pd.DataFrame(out).groupby(['he','giai_doan']).agg(['mean','std']).round(4)
    d.to_csv(f'loc_ngau_nhien_{he}.csv')
    print(d[['cagr','dd','lenh','lai']].to_string(), flush=True)
R = pd.DataFrame(rows).round(4); R.to_csv('ket_qua_loc_bctc.csv', index=False); print(R.to_string())
