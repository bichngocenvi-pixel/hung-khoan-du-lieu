"""Kiểm độ bền cho F5, F6 (không dùng để chọn lại): vào lệnh trễ 1 phiên, giữ 5/15 mã, đổi theo quý,
BCTC trễ thêm 30 ngày; bảng theo năm. Dùng sau nhan_to.py: python3 nhan_to_do_ben.py <file vndirect>"""
import sys, pickle, numpy as np, pandas as pd
import nhan_to as N
from kiem_a import rf_ngay, thuoc_do
B = pickle.load(open('B2.pkl', 'rb')); ngay = B['ngay']
q, p = N.doc_vndirect(sys.argv[1]); C, goc = N.bang_gia(B, p)
KQ = pickle.load(open('nhan_to_kq.pkl', 'rb')); FT = pickle.load(open('nhan_to_thang.pkl', 'rb'))
nc = KQ['ngay_cuoi']; het = ngay[-1]
rf = rf_ngay(ngay[ngay >= '2012-01-01']).reindex(ngay)
COLS = ['EY', 'BM', 'ROE', 'MOM']
def ds(ft, n=10, f6=True, ngay_cuoi=nc):
    return [N.chon(ft[t], COLS, B['nganh_cuoi'][int(ngay.get_loc(t))] if f6 else None, B['MA_NGANH'], n=n) for t in ngay_cuoi]
def tom(r, ten):
    out = {}
    for g, (a, b) in N.GD.items():
        x = r.loc[a:b].dropna(); d = thuoc_do(x, rf.reindex(x.index)); out[g] = (round(d['cagr'], 3), round(d['dd'], 3), round(d['sharpe'], 2))
    print(ten, out, flush=True)
ew = N.mo_phong(C, nc, [list(FT[t].index) for t in nc], het)
for f6 in (True, False):
    tag = 'F6' if f6 else 'F5'
    base = ds(FT, f6=f6)
    # 1. vào lệnh trễ 1 phiên: chọn ở cuối tháng, khớp đóng cửa phiên sau
    nc1 = [ngay[int(ngay.get_loc(t)) + 1] for t in nc]
    r = N.mo_phong(C, nc1, base, het); tom(r, tag + ' trễ 1 phiên T0'); tom(N.lop_t1(B, r, rf), tag + ' trễ 1 phiên T1')
    for n in (5, 15):
        r = N.mo_phong(C, nc, ds(FT, n, f6), het); tom(r, f'{tag} giữ {n} mã T0'); tom(N.lop_t1(B, r, rf), f'{tag} giữ {n} mã T1')
    ncq = [t for t in nc if t.month in (1, 4, 7, 10)]
    r = N.mo_phong(C, ncq, ds(FT, 10, f6, ncq), het); tom(r, tag + ' đổi theo quý T0'); tom(N.lop_t1(B, r, rf), tag + ' đổi theo quý T1')
# BCTC trễ thêm 30 ngày
q2 = q.copy(); CB2 = N.co_ban(q2)
for m in CB2: CB2[m].index = CB2[m].index + pd.Timedelta(days=30)
FT2 = {t: N.nhan_to_thang(B, C, goc, CB2, t) for t in nc}
r = N.mo_phong(C, nc, ds(FT2), het); tom(r, 'F6 BCTC trễ thêm 30 ngày T0'); tom(N.lop_t1(B, r, rf), 'F6 BCTC trễ thêm 30 ngày T1')
# theo năm
R = KQ['RET']; v30 = R['Chỉ số VN30 (chỉ số giá)']
Y = pd.DataFrame({k: (1 + R[k].dropna()).groupby(R[k].dropna().index.year).prod() - 1 for k in
                  ['F6 F5, bỏ ngành nhóm cuối | T0', 'F6 F5, bỏ ngành nhóm cuối | T1', 'Tỷ trọng đều VN30 | T0']})
Y['VN30'] = (1 + v30.dropna()).groupby(v30.dropna().index.year).prod() - 1
print((Y * 100).round(1).to_string())
# vòng quay
cu = set(); doi = []
for d in KQ['DS']['F6 F5, bỏ ngành nhóm cuối']:
    if cu: doi.append(len(set(d) - cu))
    cu = set(d)
print('F6: số mã đổi mỗi tháng trung bình', np.mean(doi))
