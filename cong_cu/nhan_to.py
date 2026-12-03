"""Kiểm chọn mã bằng xếp hạng nhân tố trên rổ VN30 theo kỳ (thiết kế chốt trước:
phan-tich/2026-12-03-thiet-ke-kiem-xep-hang-nhan-to.md trong project).

Dùng: python3 nhan_to.py <vndirect_bctc_gia_77ma_*.csv.gz>   (cần B2.pkl do chay_ar.py sinh, cùng thư mục)
File VNDirect: dòng 'Q,...' BCTC quý (triệu đồng), dòng 'P,...' giá cuối tháng (nghìn đồng; FLC đủ từng phiên).
"""
import sys, gzip, pickle, numpy as np, pandas as pd
from he_thong import chay
from kiem_a import rf_ngay, thuoc_do

N_GIU = 10; PHI_MUA = 0.0015; PHI_BAN = 0.0020
GD = {'2013–2020 (trong mẫu)': ('2013-01-01', '2020-12-31'), '2021–2026 (ngoài mẫu)': ('2021-01-01', '2026-11-25'),
      '2013–2026': ('2013-01-01', '2026-11-25')}
TO_HOP = {'F1 Giá trị (EY+BM)': ['EY', 'BM'], 'F2 Hiệu quả (ROE)': ['ROE'], 'F3 Động lượng (MOM)': ['MOM'],
          'F4 Giá trị + hiệu quả (EY+ROE)': ['EY', 'ROE'], 'F5 Tổng hợp (EY+BM+ROE+MOM)': ['EY', 'BM', 'ROE', 'MOM'],
          'F6 F5, bỏ ngành nhóm cuối': ['EY', 'BM', 'ROE', 'MOM']}


def doc_vndirect(duong_dan):
    dong = gzip.open(duong_dan, 'rt', encoding='utf-8').read().splitlines()
    q = pd.DataFrame([l.split(',') for l in dong if l.startswith('Q,') and not l.startswith('Q,ma')],
                     columns='t ma nhom ky ln_me ln ln_ts von_chu cd_ksk cd_ksk_cu von_gop cfo'.split())
    p = pd.DataFrame([l.split(',') for l in dong if l.startswith('P,') and not l.startswith('P,ma')],
                     columns='t ma ngay dong_cua dong_cua_dc'.split())
    for c in 'ln_me ln ln_ts von_chu cd_ksk cd_ksk_cu von_gop cfo'.split():
        q[c] = pd.to_numeric(q[c], errors='coerce')
    for c in 'dong_cua dong_cua_dc'.split():
        p[c] = pd.to_numeric(p[c], errors='coerce')
    q['ky'] = pd.to_datetime(q.ky); p['ngay'] = pd.to_datetime(p.ngay)
    return q, p


def co_ban(q):
    """Mỗi mã: bảng theo ngày có hiệu lực: lợi nhuận mẹ 4 quý, vốn chủ mẹ, số cổ phiếu (triệu đồng, cổ phiếu)."""
    q = q.copy()
    q['ln_m'] = q.ln_me.where(q.ln_me.notna(), q.ln - q.ln_ts.fillna(0))
    q['vc_m'] = q.von_chu - q.cd_ksk.fillna(0)
    q['so_cp'] = q.von_gop * 100  # triệu đồng / 10.000 đ mỗi cổ phiếu
    q['hieu_luc'] = q.ky + pd.to_timedelta(np.where(q.ky.dt.month == 12, 90, 45), unit='D')
    out = {}
    for m, g in q.sort_values('ky').groupby('ma'):
        g = g.reset_index(drop=True)
        ttm = [np.nan] * len(g)
        for i in range(3, len(g)):
            span = (g.ky[i] - g.ky[i - 3]).days
            w = g.ln_m[i - 3:i + 1]
            if 260 <= span <= 290 and w.notna().all():
                ttm[i] = w.sum()
        g['ln_4q'] = ttm
        out[m] = g.set_index('hieu_luc')[['ky', 'ln_4q', 'vc_m', 'so_cp', 'nhom']]
    return out


def bang_gia(B, p):
    ngay = B['ngay']
    C = pd.DataFrame({m: B['P'][m]['close'].reindex(ngay) for m in B['MEM'].columns if m in B['P']})
    f = p[p.ma == 'FLC'].set_index('ngay').dong_cua_dc
    if len(f):
        C['FLC'] = f.reindex(ngay)
    C = C.ffill(limit=30)
    goc = {m: g.set_index('ngay').dong_cua.sort_index() for m, g in p.groupby('ma')}
    return C, goc


def nhan_to_thang(B, C, goc, CB, t):
    """Nhân tố tại phiên cuối tháng t cho các mã trong rổ VN30."""
    i = int(B['ngay'].get_loc(t)); mem = B['MEM'].loc[t]
    rows = {}
    for m in C.columns:
        if not mem.get(m, False) or np.isnan(C[m].iloc[i]):
            continue
        r = dict(EY=np.nan, BM=np.nan, ROE=np.nan, MOM=np.nan)
        if i >= 252 and C[m].iloc[i - 252] > 0:
            r['MOM'] = C[m].iloc[i - 21] / C[m].iloc[i - 252] - 1
        g = goc.get(m)
        if g is not None and m in CB:
            gg = g.loc[:t]
            if len(gg) and (t - gg.index[-1]).days <= 10:
                cb = CB[m].loc[:t]
                if len(cb):
                    x = cb.iloc[-1]
                    vh = gg.iloc[-1] * 1000 * x.so_cp / 1e6  # vốn hóa, triệu đồng
                    if vh > 0:
                        r['EY'] = x.ln_4q / vh
                        r['BM'] = x.vc_m / vh
                    if x.vc_m > 0:
                        r['ROE'] = x.ln_4q / x.vc_m
        rows[m] = r
    return pd.DataFrame(rows).T


def chon(F, cols, cuoi=None, ma_nganh=None, n=N_GIU):
    d = F[cols].dropna()
    if cuoi is not None:
        d = d[[ma_nganh.get(m) not in cuoi for m in d.index]]
    if len(d) == 0:
        return []
    s = d.rank(pct=True).mean(axis=1)
    return list(s.sort_values(ascending=False).index[:n])


def mo_phong(C, ngay_cuoi, danh_sach, ngay_het):
    """Lợi suất ngày của danh mục tỷ trọng đều, đổi cuối tháng, giữ nguyên trong tháng (trôi tỷ trọng), có phí."""
    r = C.pct_change().fillna(0)
    out = []; w_cu = pd.Series(dtype=float)
    moc = list(ngay_cuoi) + [ngay_het]
    for k, t in enumerate(ngay_cuoi):
        ten = danh_sach[k]; t2 = moc[k + 1]
        seg = r.loc[(r.index > t) & (r.index <= t2)]
        if not len(ten) or not len(seg):
            if len(seg):
                out.append(pd.Series(0.0, index=seg.index))
            w_cu = pd.Series(dtype=float); continue
        w_moi = pd.Series(1 / len(ten), index=ten)
        tat_ca = w_moi.index.union(w_cu.index)
        d = w_moi.reindex(tat_ca, fill_value=0) - w_cu.reindex(tat_ca, fill_value=0)
        phi = PHI_MUA * d.clip(lower=0).sum() + PHI_BAN * (-d.clip(upper=0)).sum()
        v = (1 + seg[ten]).cumprod().mean(axis=1)
        rr = v.pct_change(); rr.iloc[0] = v.iloc[0] - 1
        rr.iloc[0] = (1 + rr.iloc[0]) * (1 - phi) - 1
        out.append(rr)
        vv = (1 + seg[ten]).prod(); w_cu = vv / vv.sum()
    return pd.concat(out)


def lop_t1(B, r, rf):
    """Chỉ nắm khi VN-Index trên MA50 (tín hiệu phiên trước); ngoài ra gửi tiền; phí khi đổi trạng thái."""
    h = pd.Series(B['tang1'], index=B['ngay']).shift(1).reindex(r.index).fillna(False).astype(bool)
    x = np.where(h, r, rf.reindex(r.index))
    doi = h.astype(int).diff().fillna(0)
    x = x - np.where(doi > 0, PHI_MUA, 0) - np.where(doi < 0, PHI_BAN, 0)
    return pd.Series(x, index=r.index)


def thang(r):
    return (1 + r).resample('ME').prod() - 1


if __name__ == '__main__':
    B = pickle.load(open('B2.pkl', 'rb')); ngay = B['ngay']
    q, p = doc_vndirect(sys.argv[1]); CB = co_ban(q); C, goc = bang_gia(B, p)
    s = pd.Series(ngay, index=ngay)
    ngay_cuoi = [d for d in s.groupby([ngay.year, ngay.month]).max() if pd.Timestamp('2012-12-31') <= d < ngay[-1]]
    ngay_het = ngay[-1]
    FT = {t: nhan_to_thang(B, C, goc, CB, t) for t in ngay_cuoi}
    pickle.dump(FT, open('nhan_to_thang.pkl', 'wb'))
    du = pd.DataFrame({t: F.notna().sum() for t, F in FT.items()}).T
    print('Số mã có nhân tố mỗi tháng (trung bình):', du.mean().round(1).to_dict(), flush=True)
    rf_all = rf_ngay(ngay[ngay >= '2012-01-01']).reindex(ngay)
    DS = {}
    for ten, cols in TO_HOP.items():
        DS[ten] = [chon(FT[t], cols, B['nganh_cuoi'][int(ngay.get_loc(t))] if ten.startswith('F6') else None, B['MA_NGANH'])
                   for t in ngay_cuoi]
    DS['Tỷ trọng đều VN30'] = [list(FT[t].index) for t in ngay_cuoi]
    RET = {}
    for ten, ds in DS.items():
        r = mo_phong(C, ngay_cuoi, ds, ngay_het); RET[ten + ' | T0'] = r
        if ten.startswith('F'):
            RET[ten + ' | T1'] = lop_t1(B, r, rf_all)
    # Lớp K: hệ thống R, chỉ mở lệnh ở mã thuộc nửa trên xếp hạng
    ms = [m for m in B['X'] if m in B['MEM'].columns]
    LENH = {}
    for ten, cols in TO_HOP.items():
        loc = {m: np.zeros(len(ngay), bool) for m in ms}
        for k, t in enumerate(ngay_cuoi):
            i0 = int(ngay.get_loc(t)) + 1; i1 = int(ngay.get_loc(ngay_cuoi[k + 1])) + 1 if k + 1 < len(ngay_cuoi) else len(ngay)
            nua = chon(FT[t], cols, B['nganh_cuoi'][i0 - 1] if ten.startswith('F6') else None, B['MA_NGANH'],
                       n=max(1, int(FT[t][cols].dropna().shape[0] / 2)))
            for m in nua:
                if m in loc:
                    loc[m][i0:i1] = True
        eq, ex, L = chay(B, cau_truc_nen=False, thoat_ut=False, loc=loc)
        r0 = eq.pct_change(); r_k = (r0 + (1 - ex.shift(1)) * rf_all.reindex(eq.index)).loc['2013-01-01':]
        RET[ten + ' | K'] = r_k; LENH[ten] = L
    eq, ex, L = chay(B, cau_truc_nen=False, thoat_ut=False)
    RET['Hệ thống R (không lọc) | K'] = (eq.pct_change() + (1 - ex.shift(1)) * rf_all.reindex(eq.index)).loc['2013-01-01':]
    RET['Chỉ số VN30 (chỉ số giá)'] = B['v30'].pct_change().reindex(ngay).loc['2013-01-01':]
    ew_m = thang(RET['Tỷ trọng đều VN30 | T0'])
    rows = []
    for ten, r in RET.items():
        for g, (a, b) in GD.items():
            x = r.loc[a:b].dropna(); rf = rf_all.reindex(x.index)
            d = thuoc_do(x, rf)
            ex_m = (thang(x) - ew_m).loc[a:b].dropna()
            d['vuot_ew_thang'] = ex_m.mean(); d['t_vuot_ew'] = ex_m.mean() / ex_m.std() * np.sqrt(len(ex_m))
            rows.append(dict(ban=ten, gd=g, **d))
    T = pd.DataFrame(rows); T.to_csv('ket_qua_nhan_to.csv', index=False)
    # Danh mục ngẫu nhiên 10 mã (lợi suất tháng gần đúng, cùng cách tính phí)
    M = {}
    moc = list(ngay_cuoi) + [ngay_het]
    for k, t in enumerate(ngay_cuoi):
        M[t] = (C.loc[moc[k + 1]] / C.loc[t] - 1)
    def cagr_thang(ds, a, b, phi=False):  # so với ngẫu nhiên: trước phí (ngẫu nhiên đổi gần hết mã mỗi tháng)
        v = []; cu = set()
        for k, t in enumerate(ngay_cuoi):
            if not (pd.Timestamp(a) <= moc[k + 1] <= pd.Timestamp(b) + pd.Timedelta(days=31)):
                cu = set(ds[k]); continue
            moi = set(ds[k]); n = max(len(moi), 1)
            doi = len(moi - cu) / n if cu else 1.0
            v.append(M[t].reindex(list(moi)).fillna(0).mean() - (doi * (PHI_MUA + PHI_BAN) if phi else 0)); cu = moi
        v = np.array(v); return (np.prod(1 + v)) ** (12 / len(v)) - 1
    rng = np.random.default_rng(0); NG = []
    for s_ in range(1000):
        NG.append([list(rng.choice(FT[t].index, size=min(N_GIU, len(FT[t])), replace=False)) for t in ngay_cuoi])
    PH = []
    for g, (a, b) in GD.items():
        ng = np.array([cagr_thang(ds, a, b) for ds in NG])
        for ten in list(TO_HOP) + ['Tỷ trọng đều VN30']:
            c = cagr_thang(DS[ten], a, b)
            PH.append(dict(ban=ten, gd=g, cagr_thang=c, hon_ngau_nhien=(ng < c).mean(), ngau_nhien_trung_vi=np.median(ng),
                           ngau_nhien_p5=np.percentile(ng, 5), ngau_nhien_p95=np.percentile(ng, 95)))
    PH = pd.DataFrame(PH); PH.to_csv('nhan_to_ngau_nhien.csv', index=False)
    pd.set_option('display.width', 250); pd.set_option('display.max_rows', 300); pd.set_option('display.max_columns', 20)
    print(T.round(3).to_string()); print(PH.round(3).to_string())
    # Chọn theo trong mẫu
    ung = T[(T.gd == '2013–2020 (trong mẫu)') & T.ban.str.startswith('F')].sort_values('sharpe', ascending=False)
    print('\nXếp hạng Sharpe trong mẫu:\n', ung[['ban', 'sharpe', 'cagr', 'dd']].round(3).to_string())
    print('\nDanh mục 10 mã tại', ngay_cuoi[-1].date())
    for ten in TO_HOP:
        print(' ', ten, DS[ten][-1])
    pickle.dump(dict(RET=RET, DS=DS, ngay_cuoi=ngay_cuoi, LENH=LENH), open('nhan_to_kq.pkl', 'wb'))
