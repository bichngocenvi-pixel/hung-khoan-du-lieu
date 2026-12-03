"""Chỉ báo và sự kiện, định nghĩa giữ nguyên như cong-cu/bo_loc_ma.py (bản 30/11/2026)."""
import numpy as np, pandas as pd


def chi_bao(d, vni):
    d = d.copy(); c = d.close; hh = lambda k: d.high.rolling(k).max(); ll = lambda k: d.low.rolling(k).min()
    d['ma20'] = c.rolling(20).mean(); d['ma50'] = c.rolling(50).mean()
    d['eh'] = d.high.ewm(span=34, adjust=False).mean(); d['e89'] = c.ewm(span=89, adjust=False).mean()
    d['tenkan'] = (hh(9) + ll(9)) / 2; d['kijun'] = (hh(26) + ll(26)) / 2
    d['spanA'] = ((d.tenkan + d.kijun) / 2).shift(26); d['spanB'] = ((hh(52) + ll(52)) / 2).shift(26)
    d['v20'] = d.kl.rolling(20).mean(); d['rng'] = d.high - d.low; d['ar20'] = d.rng.rolling(20).mean()
    d['pos'] = ((c - d.low) / d.rng).where(d.rng > 0, 0.5); d['vx'] = d.kl / d.v20; d['pct'] = c.pct_change() * 100
    top = np.maximum(d.spanA, d.spanB); bot = np.minimum(d.spanA, d.spanB)
    d['may_tren'] = top; d['may_duoi'] = bot
    d['tren_may'] = (c > top) & top.notna(); d['trong_may'] = (c <= top) & (c >= bot) & top.notna()
    d['ma_dung_thu_tu'] = (d.ma20 > d.ma50) & (d.ma20 > d.ma20.shift(5)) & (d.ma50 >= d.ma50.shift(5))
    d['dragon'] = (c > d.eh) & (c > d.e89) & (np.arange(len(d)) >= 89)
    d['tk_up'] = (d.tenkan > d.kijun) & (d.tenkan >= d.tenkan.shift(3)) & (d.kijun >= d.kijun.shift(3))
    d['chikou'] = c > d.high.shift(21).rolling(10).max()
    d['d_kijun'] = c / d.kijun - 1
    w = d.set_index('date').close.resample('W-FRI').last().dropna(); m30 = w.rolling(30).mean(); m20w = w.rolling(20).mean()
    W = pd.DataFrame({'ma30w': m30, 'ma30w_on': m30 >= m30.shift(4) * 0.995, 'ma20w': m20w})
    j = pd.merge_asof(d[['date']], W.reset_index().rename(columns={'date': 'wd'}), left_on='date', right_on='wd')
    d['ma30w'] = j.ma30w.values; d['ma20w'] = j.ma20w.values
    d['ma30w_on'] = j.ma30w_on.fillna(False).values.astype(bool)
    d['tang3_ma'] = (c > d.ma30w) & d.ma30w_on & d.ma30w.notna()
    d['dd20'] = c / c.rolling(20).max() - 1
    b = vni.close.reindex(d.date).ffill().values; rs = pd.Series(c.values / b)
    d['rs63'] = (rs / rs.shift(63) - 1).values
    d['rs63_tang'] = (rs / rs.shift(63) > 1).values
    bs = pd.Series(b); d['vni_dd20'] = (bs / bs.rolling(20).max() - 1).values
    d['yeu_hon'] = (d.dd20 < d.vni_dd20).values
    d['tang3'] = d.tang3_ma & d.rs63_tang
    d['h20'] = d.high.shift(1).rolling(20).max(); d['l20'] = d.low.rolling(20).min()
    d['h60'] = d.high.shift(1).rolling(60).max(); d['h250'] = d.high.shift(1).rolling(250).max()
    d['low3'] = d.low.shift(1).rolling(3).min()
    d['tran'] = d.pct >= (d.bien * 100 - 0.3)   # đóng cửa ở giá trần (xấp xỉ)
    return d


def su_kien(d):
    """Mảng cờ theo phiên: sos, upthrust, upthrust sau tăng, nến tăng không cầu, nỗ lực không kết quả, cao trào mua, phá vỡ thật."""
    n = len(d); c = d.close.values; lo = d.low.values; hi = d.high.values; kl = d.kl.values
    pct = d.pct.values; vx = d.vx.values; pos = d.pos.values; v20 = d.v20.values; rng = d.rng.values; ar20 = d.ar20.values
    F = {k: np.zeros(n, bool) for k in ['sos', 'sos_chat', 'ut', 'ut_sau_tang', 'khong_cau', 'no_luc', 'cao_trao', 'pha_vo']}
    last = -99
    for i in range(60, n):
        h20 = hi[i - 20:i].max(); brk = c[i] > h20; up3 = pos[i] >= 2 / 3
        s = brk and up3 and pct[i] >= 2.5 and vx[i] >= 1.2
        if s:
            if i - last > 3: F['sos'][i] = True; F['sos_chat'][i] = pct[i] >= 4 and vx[i] >= 1.5
            last = i
        lv = lo[i - 20:i].min()
        if lo[i] < lv and lo[i - 1] >= lo[i - 21:i - 1].min():
            for j in range(i, min(i + 3, n)):
                if c[j] >= lv and kl[i] <= v20[i]: break
                if (j > i and c[j] < lv and c[j - 1] < lv) or (c[j] < lv and kl[j] > v20[j]): F['pha_vo'][j] = True; break
        if hi[i] > h20 and c[i] < h20 and vx[i] >= 1.2:
            if c[i] / c[i - 40] - 1 >= 0.15: F['ut_sau_tang'][i] = True
            else: F['ut'][i] = True
        if c[i] > c[i - 1] and (rng[i] < 0.7 * ar20[i] or pos[i] < 1 / 3) and kl[i] < min(kl[i - 1], kl[i - 2]): F['khong_cau'][i] = True
        if vx[i] >= 2.0 and abs(pct[i]) <= 1.5 and rng[i] < ar20[i]: F['no_luc'][i] = True
        if vx[i] >= 2.0 and rng[i] >= 1.5 * ar20[i] and pos[i] < 0.5 and c[i] / c[i - 40] - 1 >= 0.15: F['cao_trao'][i] = True
    for k, v in F.items(): d[k] = v
    return d


def nhom_tin_hieu(d):
    ichi = d.tren_may | d.tk_up | d.chikou; xh = d.dragon | d.ma_dung_thu_tu; dt = d.rs63_tang == True
    return ichi.astype(int) + xh.astype(int) + dt.astype(int)
