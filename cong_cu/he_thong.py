"""Bộ máy kiểm toàn quy trình track đầu cơ (framework/01, 02 bản 30/11/2026), dựng lại ngày 03/12/2026
theo mô tả ở phan-tich/2026-12-02-kiem-tra-toan-quy-trinh-vn30.md mục 2 và bo_loc_ma.py (định nghĩa chỉ báo, sự kiện).

chuan_bi(B)  -> thêm chỉ báo, sự kiện, xếp hạng ngành, cảnh báo thế giới, khối ngoại rổ vào B
chay(B, ...) -> (đường vốn, ngày, bảng lệnh)
"""
import numpy as np, pandas as pd

PHONG_THU = 'Phòng thủ (thực phẩm, tiêu dùng)'
PHI_MUA, PHI_BAN = 0.0015, 0.0020


# ---------------- chỉ báo (như bo_loc_ma.py) ----------------
def chi_bao(d, vni):
    c = d.close; hh = lambda k: d.high.rolling(k).max(); ll = lambda k: d.low.rolling(k).min()
    d['ma20'] = c.rolling(20).mean(); d['ma50'] = c.rolling(50).mean()
    d['eh'] = d.high.ewm(span=34, adjust=False).mean(); d['e89'] = c.ewm(span=89, adjust=False).mean()
    d['tenkan'] = (hh(9) + ll(9)) / 2; d['kijun'] = (hh(26) + ll(26)) / 2
    d['spanA'] = ((d.tenkan + d.kijun) / 2).shift(26); d['spanB'] = ((hh(52) + ll(52)) / 2).shift(26)
    d['v20'] = d.kl.rolling(20).mean(); d['v20_goc'] = d.kl_goc.rolling(20).mean()
    d['rng'] = d.high - d.low; d['ar20'] = d.rng.rolling(20).mean()
    d['pos'] = ((c - d.low) / d.rng).where(d.rng > 0, 0.5); d['vx'] = d.kl / d.v20; d['pct'] = c.pct_change() * 100
    top = np.maximum(d.spanA, d.spanB); bot = np.minimum(d.spanA, d.spanB)
    d['may_tren'] = top; d['may_duoi'] = bot
    d['tren_may'] = (c > top) & top.notna(); d['trong_may'] = (c <= top) & (c >= bot) & top.notna()
    d['ma_dung_thu_tu'] = (d.ma20 > d.ma50) & (d.ma20 > d.ma20.shift(5)) & (d.ma50 >= d.ma50.shift(5))
    d['dragon'] = (c > d.eh) & (c > d.e89) & (np.arange(len(d)) >= 89)
    d['tk_up'] = (d.tenkan > d.kijun) & (d.tenkan >= d.tenkan.shift(3)) & (d.kijun >= d.kijun.shift(3))
    d['chikou'] = c > d.high.shift(21).rolling(10).max()
    d['d_kijun'] = c / d.kijun - 1
    w = c.resample('W-FRI').last().dropna(); m30 = w.rolling(30).mean(); m20w = w.rolling(20).mean()
    W = pd.DataFrame({'ma30w': m30, 'ma30w_on': m30 >= m30.shift(4) * 0.995, 'ma20w': m20w, 'wclose': w})
    j = pd.merge_asof(pd.DataFrame({'date': d.index}), W.reset_index().rename(columns={'date': 'wd'}), left_on='date', right_on='wd')
    d['ma30w'] = j.ma30w.values; d['ma20w'] = j.ma20w.values
    d['ma30w_on'] = j.ma30w_on.fillna(False).values.astype(bool)
    d['tang3_ma'] = (c > d.ma30w) & d.ma30w_on & d.ma30w.notna()
    d['dd20'] = c / c.rolling(20).max() - 1
    b = vni.reindex(d.index).ffill().values; rs = pd.Series(c.values / b)
    d['rs63'] = (rs / rs.shift(63) - 1).values
    d['rs63_tang'] = (rs / rs.shift(63) > 1).values
    bs = pd.Series(b); d['vni_dd20'] = (bs / bs.rolling(20).max() - 1).values
    d['yeu_hon'] = (d.dd20 < d.vni_dd20).values
    d['tang3'] = d.tang3_ma & d.rs63_tang
    d['h20t'] = d.high.shift(1).rolling(20).max(); d['l21'] = d.low.rolling(21).min()   # đỉnh nền (20 phiên trước), đáy nền (20 phiên trước + phiên này)
    d['h60t'] = d.high.shift(1).rolling(60).max(); d['h250t'] = d.high.shift(1).rolling(250, min_periods=120).max()
    d['l3t'] = d.low.shift(1).rolling(3).min()
    d['cuoi_tuan'] = pd.Series(d.index, index=d.index).dt.to_period('W-FRI').ne(pd.Series(d.index, index=d.index).dt.to_period('W-FRI').shift(-1)).values
    return d


def su_kien(d):
    """Cờ sự kiện theo phiên (như bo_loc_ma.su_kien, bỏ phần chạm hỗ trợ)."""
    c = d.close.values; lo = d.low.values; hi = d.high.values; kl = d.kl.values; n = len(d)
    pct = d.pct.values; vx = d.vx.values; pos = d.pos.values; v20 = d.v20.values; rng = d.rng.values; ar20 = d.ar20.values
    F = {k: np.zeros(n, bool) for k in ['sos', 'pha_vo', 'upthrust', 'ut_sau_tang', 'khong_cau', 'no_luc', 'cao_trao']}
    last = -99
    for i in range(60, n):
        h20 = hi[i - 20:i].max(); brk = c[i] > h20; up3 = pos[i] >= 2 / 3
        if brk and up3 and ((pct[i] >= 4 and vx[i] >= 1.5) or (pct[i] >= 2.5 and vx[i] >= 1.2)):
            if i - last > 3: F['sos'][i] = True
            last = i
        lv = lo[i - 20:i].min()
        if lo[i] < lv and lo[i - 1] >= lo[i - 21:i - 1].min():
            for j in range(i, min(i + 3, n)):
                if c[j] >= lv and kl[i] <= v20[i]: break
                if (j > i and c[j] < lv and c[j - 1] < lv) or (c[j] < lv and kl[j] > v20[j]): F['pha_vo'][j] = True; break
        if hi[i] > h20 and c[i] < h20 and vx[i] >= 1.2:
            F['ut_sau_tang' if c[i] / c[i - 40] - 1 >= 0.15 else 'upthrust'][i] = True
        if c[i] > c[i - 1] and (rng[i] < 0.7 * ar20[i] or pos[i] < 1 / 3) and kl[i] < min(kl[i - 1], kl[i - 2]): F['khong_cau'][i] = True
        if vx[i] >= 2.0 and abs(pct[i]) <= 1.5 and rng[i] < ar20[i]: F['no_luc'][i] = True
        if vx[i] >= 2.0 and rng[i] >= 1.5 * ar20[i] and pos[i] < 0.5 and c[i] / c[i - 40] - 1 >= 0.15: F['cao_trao'][i] = True
    for k, v in F.items(): d[k] = v
    cam = F['pha_vo'] | F['upthrust'] | F['ut_sau_tang'] | F['khong_cau'] | F['no_luc'] | F['cao_trao']
    d['cam3'] = pd.Series(cam).rolling(3, min_periods=1).max().astype(bool).values
    return d


def chuan_bi(B):
    ngay = B['ngay']; vni = B['vni'].close; T = len(ngay)
    X = {}
    for m, x in B['P'].items():
        d = x.dropna(subset=['close']).copy()
        if len(d) < 120: continue
        d = su_kien(chi_bao(d, vni))
        boo = [k for k in d.columns if d[k].dtype == bool]
        d = d.reindex(ngay)
        for k in boo: d[k] = d[k].fillna(False).astype(bool)  # phiên không giao dịch: không có cờ
        X[m] = d
    B['X'] = X
    # biên độ HOSE theo ngày
    B['bien'] = np.where(ngay >= pd.Timestamp('2013-01-15'), 0.07, 0.05)
    # tầng 1
    m50 = vni.rolling(50).mean(); B['tang1'] = (vni > m50).values
    # xếp hạng ngành cuối tháng, áp cho tháng sau
    R = pd.DataFrame({m: X[m].close.pct_change(fill_method=None) for m in X})
    rows = {}
    for n_, ms in B['NGANH'].items():
        ms = [m for m in ms if m in R]
        if not ms: continue
        k = R[ms].notna().sum(axis=1); sr = R[ms].mean(axis=1).where(k >= 2)
        lvl = (1 + sr.fillna(0)).cumprod().where(sr.notna())
        rows[n_] = lvl / lvl.shift(63) - 1
    S = pd.DataFrame(rows)
    me = S.groupby(ngay.to_period('M')).tail(1)  # phiên cuối tháng
    nhom = {}
    for t, r in me.iterrows():
        r = r.dropna(); n = len(r)
        if n < 3: continue
        k = int(np.floor(n / 3)); o = r.sort_values(ascending=False).index
        nhom[t.to_period('M') + 1] = dict(dau=set(o[:k]), cuoi=set(o[n - k:]))
    p = ngay.to_period('M')
    B['nganh_cuoi'] = [nhom.get(q, dict(cuoi=set()))['cuoi'] for q in p]
    B['phong_thu_dau'] = np.array([PHONG_THU in nhom.get(q, dict(dau=set()))['dau'] for q in p])
    # cảnh báo thế giới: DXY > +1,8% và EEM ≤ −3% trong 13 tuần; số tuần kết thúc thứ Sáu dùng từ thứ Hai sau
    dx = B['tuan']['DXY']; ee = B['tuan']['EEM']
    w = pd.DataFrame({'dx': dx / dx.shift(13) - 1, 'ee': ee / ee.shift(13) - 1}).dropna()
    w['bat'] = (w.dx > 0.018) & (w.ee <= -0.03); w.index = w.index + pd.Timedelta(days=3)
    B['the_gioi'] = pd.merge_asof(pd.DataFrame({'d': ngay}), w[['bat']].reset_index().rename(columns={'date': 'd0'}),
                                  left_on='d', right_on='d0').bat.fillna(False).values.astype(bool)
    # khối ngoại ròng tổng rổ VN30 (thành phần tại thời điểm), 5 phiên đến phiên liền trước
    NN = pd.DataFrame({m: B['P'][m].nn for m in B['MEM'].columns if m in B['P']}).reindex(ngay).fillna(0)
    ro = (NN * B['MEM'][NN.columns]).sum(axis=1)
    B['kn_ro'] = ro
    B['kn_ban5'] = (ro.rolling(5).sum().shift(1) < 0).values
    B['kn_ban20'] = (ro.rolling(20).sum().shift(1) < 0).values
    return B


# ---------------- mô phỏng ----------------
def _arr(X, k):
    return {m: X[m][k].values for m in X}


def chay(B, cau_truc_nen=True, thoat_ut=True, the_gioi=None, kn=None, sos_thay=None, ro='theo_ky',
         loc=None, bat_dau='2012-02-06', ket_thuc=None, max_vt=4, ghi_lenh=True):
    """cau_truc_nen/thoat_ut=True: văn bản A. R: cả hai False.
    the_gioi: None | 'nua' | 'cam'. kn: None | 'ro5' | 'ro20'.
    sos_thay: dict mã -> mảng bool thay cờ SOS (vào lệnh ngẫu nhiên).
    loc: dict mã -> mảng bool, False = không được mở lệnh (bộ lọc chất lượng)."""
    X = B['X']; ngay = B['ngay']; T = len(ngay); MEM = B['MEM']
    ms = [m for m in X if m in MEM.columns]
    A = {k: _arr({m: X[m] for m in ms}, k) for k in
         ['open', 'high', 'low', 'close', 'ma20', 'ma50', 'kijun', 'may_tren', 'may_duoi', 'trong_may', 'ma30w', 'ma20w', 'h20t', 'l21',
          'h60t', 'h250t', 'l3t', 'v20_goc', 'tang3', 'yeu_hon', 'tren_may', 'tk_up', 'chikou', 'dragon', 'ma_dung_thu_tu', 'rs63_tang',
          'rs63', 'd_kijun', 'cam3', 'sos', 'ut_sau_tang', 'cao_trao', 'vx', 'cuoi_tuan']}
    if sos_thay is not None: A['sos'] = {m: sos_thay[m] for m in ms}
    mem = {m: MEM[m].values for m in ms}
    nganh = B['MA_NGANH']; i0 = int(ngay.searchsorted(pd.Timestamp(bat_dau)))
    i1 = T - 1 if ket_thuc is None else int(ngay.searchsorted(pd.Timestamp(ket_thuc), side='right')) - 1
    cash = 1.0; pos = {}; eq = np.full(T, np.nan); expo = np.full(T, np.nan); L = []; da_dung = set()
    last_px = {}

    def ban(p, i, sl_cp, gia, ly_do):
        nonlocal cash
        sl_cp = min(sl_cp, p['cp'])
        if sl_cp <= 0: return
        cash += sl_cp * gia * (1 - PHI_BAN); p['thu'] += sl_cp * gia * (1 - PHI_BAN); p['cp'] -= sl_cp
        if p['cp'] <= 1e-12: p['dong'] = (i, ly_do)

    def mua(p, i, gia_tri, gia):
        nonlocal cash
        gia_tri = min(gia_tri, cash / (1 + PHI_MUA))
        if gia_tri <= 0: return
        cash -= gia_tri * (1 + PHI_MUA); p['chi'] += gia_tri * (1 + PHI_MUA); p['cp'] += gia_tri / gia; p['cp_mua'] += gia_tri / gia

    for i in range(i0, i1 + 1):
        # ---- quản lý vị thế ----
        for m in list(pos):
            p = pos[m]; c = A['close'][m][i]
            if np.isnan(c):
                if i - p['cuoi_gia'] > 20: ban(p, i, p['cp'], last_px[m], 'mất dữ liệu')
                else: continue
            else:
                p['cuoi_gia'] = i; last_px[m] = c
                o, h, l = A['open'][m][i], A['high'][m][i], A['low'][m][i]
                j, e, R = p['j'], p['e'], p['R']; duoc_ban = i >= j + 2
                p['max_h'] = max(p['max_h'], h)
                ly = None
                if c < p['sl']: ly = 'đóng cửa dưới cắt lỗ'
                elif A['trong_may'][m][i] or (not np.isnan(A['may_duoi'][m][i]) and c < A['may_duoi'][m][i]): ly = 'quay lại mây'
                elif A['cuoi_tuan'][m][i] and not np.isnan(A['ma20w'][m][i]) and c < A['ma20w'][m][i]: ly = 'mất MA20 tuần'
                elif cau_truc_nen and c < p['top']: ly = 'dưới đỉnh nền đã phá'
                elif A['cao_trao'][m][i] and i > j:
                    if thoat_ut: ly = 'cao trào mua'
                    else: p['dung_mua'] = True
                elif A['ut_sau_tang'][m][i] and i > j:
                    if thoat_ut: ly = 'upthrust sau tăng'
                    else: p['dung_mua'] = True
                if ly is None and p['trail'] and not np.isnan(A['l3t'][m][i]) and c < A['l3t'][m][i]: ly = 'trailing đáy 3 phiên'
                k = i - (j + 2)
                if ly is None and k == 15 and (c < e or c < A['ma20'][m][i]): ly = 'time-stop 15 phiên'
                if not duoc_ban:
                    if ly: p['cho_ban'] = ly
                else:
                    if p.get('cho_ban') and ly is None: ly = p.pop('cho_ban')
                    # chốt lời bằng lệnh giới hạn trong phiên
                    if not p['ban1'] and h >= e + 2 * R:
                        ban(p, i, p['cp_mua'] / 3, max(o, e + 2 * R), 'chốt lô 1'); p['ban1'] = True; p['sl'] = max(p['sl'], p['gia_bq'])
                    if p['cp'] > 0 and not p['ban2'] and h >= p['tgt2']:
                        ban(p, i, p['cp_mua'] / 3, max(o, p['tgt2']), 'chốt lô 2'); p['ban2'] = True
                    if p['cp'] > 0 and ly: ban(p, i, p['cp'], c, ly)
                    elif p['cp'] > 0 and k == 10 and c < e + R and not p['ts10']:
                        ban(p, i, p['cp'] / 2, c, 'time-stop 10 phiên'); p['ts10'] = True
                if p['cp'] > 0:
                    if h >= e + R: p['trail'] = True
                    # mua thêm (chưa bán phần nào)
                    if not p['ban1'] and not p['ts10'] and not p.get('dung_mua') and p['cp_mua'] > 0:
                        if not p['lo2'] and i <= j + 10 and c > p['sos_h'] and c > p['gia_bq']:
                            mua(p, i, 0.5 * p['P'], c); p['lo2'] = True; p['gia_bq'] = p['chi'] / p['cp_mua']
                        elif p['lo2'] and not p['lo3'] and c >= e + R and not np.isnan(A['h20t'][m][i]) and c > A['h20t'][m][i] and A['vx'][m][i] >= 1.5:
                            mua(p, i, 0.2 * p['P'], c); p['lo3'] = True; p['gia_bq'] = p['chi'] / p['cp_mua']; p['sl'] = max(p['sl'], p['gia_bq'])
            if p['cp'] <= 1e-12:
                i_d, ly = p['dong']
                if ghi_lenh:
                    L.append(dict(ma=m, vao=ngay[p['j']], ra=ngay[i_d], ly_do=ly, chi=p['chi'], thu=p['thu'], lai_pct=p['thu'] / p['chi'] - 1,
                                  phien=i_d - p['j'], nua=p['nua'], lo2=p['lo2'], lo3=p['lo3'], ro_sau=None))
                del pos[m]
        # ---- vào lệnh mới ----
        cam_tt = not B['tang1'][i]
        if the_gioi == 'cam' and B['the_gioi'][i]: cam_tt = True
        if kn == 'ro5' and B['kn_ban5'][i]: cam_tt = True
        if kn == 'ro20' and B['kn_ban20'][i]: cam_tt = True
        ung = []
        if not cam_tt and len(pos) < max_vt:
            cuoi = B['nganh_cuoi'][i]; lim = B['bien'][i]
            for m in ms:
                if m in pos or not mem[m][i]: continue
                c = A['close'][m][i]
                if np.isnan(c): continue
                s = None
                for b in (i, i - 1, i - 2):
                    if b >= 0 and A['sos'][m][b]: s = b; break
                if s is None or (m, s) in da_dung: continue
                if loc is not None and not loc[m][i]: continue
                if not (A['v20_goc'][m][i] >= 5e5): continue
                if nganh.get(m) in cuoi: continue
                if not A['tang3'][m][i]: continue
                nh = 1 + int(bool(A['tren_may'][m][i] or A['tk_up'][m][i] or A['chikou'][m][i])) + int(bool(A['dragon'][m][i] or A['ma_dung_thu_tu'][m][i])) + int(A['rs63_tang'][m][i] == True)
                if nh < 3: continue
                cp = A['close'][m][i - 1]
                if not np.isnan(cp) and c / cp - 1 >= lim - 0.001: continue  # đóng cửa giá trần
                if A['trong_may'][m][i] or A['yeu_hon'][m][i] or A['cam3'][m][i]: continue
                day_nen = A['l21'][m][s]; sl = min(c * 0.93, day_nen * 0.985)
                if np.isnan(sl): continue
                sl = max(sl, c * 0.90); R = c - sl
                can = [A[k][m][i] for k in ['ma20', 'ma50', 'kijun', 'may_tren', 'ma30w', 'h60t', 'h250t']]
                tren = [v for v in can if not np.isnan(v) and v > c * 1.005]
                if tren and (min(tren) - c) / R < 2.5: continue
                ung.append((A['rs63'][m][i], m, s, sl, R))
        if ung:
            ung.sort(key=lambda z: -(z[0] if not np.isnan(z[0]) else -9))
            von = cash + sum(p['cp'] * last_px.get(mm, 0) for mm, p in pos.items())
            for rs, m, s, sl, R in ung:
                if len(pos) >= max_vt: break
                c = A['close'][m][i]
                nua = A['d_kijun'][m][s] > 0.07 or B['phong_thu_dau'][i] or (the_gioi == 'nua' and B['the_gioi'][i])
                P = von / max_vt * (0.5 if nua else 1.0)
                top = A['h20t'][m][s]; bot = A['l21'][m][s]
                p = dict(j=i, e=c, sl=sl, R=R, top=top, sos_h=A['high'][m][s], tgt2=max(top + 1.618 * (top - bot), c + 3 * R),
                         P=P, cp=0.0, cp_mua=0.0, chi=0.0, thu=0.0, ban1=False, ban2=False, lo2=False, lo3=False, ts10=False,
                         trail=False, max_h=c, cuoi_gia=i, nua=bool(nua))
                mua(p, i, 0.3 * P, c)
                if p['cp'] <= 0: continue
                p['gia_bq'] = p['chi'] / p['cp_mua']; pos[m] = p; last_px[m] = c; da_dung.add((m, s))
        v = sum(p['cp'] * last_px.get(m, 0) for m, p in pos.items())
        eq[i] = cash + v; expo[i] = v / eq[i]
    sel = slice(i0, i1 + 1)
    return pd.Series(eq[sel], index=ngay[sel]), pd.Series(expo[sel], index=ngay[sel]), pd.DataFrame(L)


# ---------------- thước đo ----------------
def cagr(s):
    s = s.dropna(); y = (s.index[-1] - s.index[0]).days / 365.25
    return (s.iloc[-1] / s.iloc[0]) ** (1 / y) - 1


def maxdd(s):
    s = s.dropna(); return (s / s.cummax() - 1).min()


def tstat(l):
    l = pd.Series(l).dropna()
    return l.mean() / (l.std() / np.sqrt(len(l))) if len(l) > 2 else np.nan


def tom_tat(eq, ex, L, a=None, b=None):
    e = eq.loc[a:b]; x = ex.loc[a:b]
    l = L[(L.vao >= pd.Timestamp(a or '1900')) & (L.vao <= pd.Timestamp(b or '2100'))] if len(L) else L
    return dict(cagr=cagr(e), dd=maxdd(e), dau_tu=x.mean(), lenh=len(l), thang=(l.lai_pct > 0).mean() if len(l) else np.nan,
                lai=l.lai_pct.mean() if len(l) else np.nan, t=tstat(l.lai_pct) if len(l) else np.nan)
