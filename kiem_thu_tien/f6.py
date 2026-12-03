"""Chọn mã theo nhân tố F6 (theo cong_cu/nhan_to.py, thiết kế phan-tich/2026-12-03-thiet-ke-kiem-xep-hang-nhan-to.md)."""
import gzip, numpy as np, pandas as pd
COLS = ['EY', 'BM', 'ROE', 'MOM']


def doc_vndirect(duong_dan):
    dong = gzip.open(duong_dan, 'rt', encoding='utf-8').read().splitlines()
    q = pd.DataFrame([l.split(',') for l in dong if l.startswith('Q,') and not l.startswith('Q,ma')],
                     columns='t ma nhom ky ln_me ln ln_ts von_chu cd_ksk cd_ksk_cu von_gop cfo'.split())
    for c in 'ln_me ln ln_ts von_chu cd_ksk cd_ksk_cu von_gop cfo'.split(): q[c] = pd.to_numeric(q[c], errors='coerce')
    q['ky'] = pd.to_datetime(q.ky)
    return q


def co_ban(q):
    q = q.copy()
    q['ln_m'] = q.ln_me.where(q.ln_me.notna(), q.ln - q.ln_ts.fillna(0))
    q['vc_m'] = q.von_chu - q.cd_ksk.fillna(0)
    q['so_cp'] = q.von_gop * 100
    q['hieu_luc'] = q.ky + pd.to_timedelta(np.where(q.ky.dt.month == 12, 90, 45), unit='D')
    out = {}
    for m, g in q.sort_values('ky').groupby('ma'):
        g = g.reset_index(drop=True); ttm = [np.nan] * len(g)
        for i in range(3, len(g)):
            w = g.ln_m[i - 3:i + 1]
            if 260 <= (g.ky[i] - g.ky[i - 3]).days <= 290 and w.notna().all(): ttm[i] = w.sum()
        g['ln_4q'] = ttm
        out[m] = g.set_index('hieu_luc')[['ky', 'ln_4q', 'vc_m', 'so_cp']]
    return out


def nhan_to(t, ms, C, goc, CB):
    """C: giá điều chỉnh theo ngày (DataFrame), goc: giá gốc nghìn đồng (DataFrame), CB: co_ban."""
    i = C.index.get_loc(t); rows = {}
    for m in ms:
        if m not in C or np.isnan(C[m].iloc[i]): continue
        r = dict(EY=np.nan, BM=np.nan, ROE=np.nan, MOM=np.nan)
        if i >= 252 and C[m].iloc[i - 252] > 0: r['MOM'] = C[m].iloc[i - 21] / C[m].iloc[i - 252] - 1
        if m in goc and m in CB:
            gg = goc[m].loc[:t].dropna()
            if len(gg) and (t - gg.index[-1]).days <= 10:
                cb = CB[m].loc[:t]
                if len(cb):
                    x = cb.iloc[-1]; vh = gg.iloc[-1] * 1000 * x.so_cp / 1e6
                    if vh > 0: r['EY'] = x.ln_4q / vh; r['BM'] = x.vc_m / vh
                    if x.vc_m > 0: r['ROE'] = x.ln_4q / x.vc_m
        rows[m] = r
    return pd.DataFrame(rows).T


def chon(F, nganh_cuoi, ma_nganh, n=10, tran=None):
    d = F[COLS].dropna() if len(F) else F
    if not len(d): return [], pd.Series(dtype=float)
    d = d[[ma_nganh.get(m) not in nganh_cuoi for m in d.index]]
    s = d.rank(pct=True).mean(axis=1).sort_values(ascending=False)
    if tran is None: return list(s.index[:n]), s
    out, dem = [], {}
    for m in s.index:
        g = ma_nganh.get(m, m)
        if dem.get(g, 0) < tran: out.append(m); dem[g] = dem.get(g, 0) + 1
        if len(out) == n: break
    return out, s
