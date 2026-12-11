"""Bản rút gọn của project cong-cu/bo_loc_ma.py (framework 30/11/2026): cùng định nghĩa chỉ báo (chi_bao), sự kiện (su_kien), ngành (NGANH). Dùng cho tinh_bang_xac_suat.py và chạy nhanh bộ lọc trong phiên làm việc."""
import sys, os, re, glob, argparse
import numpy as np, pandas as pd

STOP, TGT, H = 0.07, 0.14, 22
NGANH = {
    'Ngân hàng': ['BID', 'VPB', 'VIB', 'VCB', 'CTG', 'STB'], 'Chứng khoán': ['SSI', 'VND', 'VCI', 'HCM', 'CTS'],
    'Bất động sản': ['DIG', 'DXG', 'KDH', 'PDR', 'NLG'], 'Xây dựng, vật liệu': ['CII', 'CTD', 'HT1', 'LCG'],
    'Dầu khí': ['GAS', 'BSR', 'PVD', 'PVS', 'PLX'], 'Cảng, vận tải': ['VTO', 'GMD', 'HAH', 'PVT'],
    'Điện': ['NT2', 'PC1', 'REE', 'POW'], 'Thép': ['HPG', 'HSG', 'NKG', 'TLH'], 'Bán lẻ': ['MWG', 'PNJ', 'FRT', 'DGW'],
    'Hóa chất, phân bón': ['DGC', 'DPM', 'DCM', 'CSV'], 'Thủy sản': ['VHC', 'ANV', 'FMC', 'IDI'],
    'Khu công nghiệp': ['KBC', 'IDC', 'SZC', 'ITA'], 'Phòng thủ (thực phẩm, tiêu dùng)': ['VNM', 'MSN', 'SAB', 'KDC'],
    'Dệt may': ['TCM', 'MSH', 'STK', 'GIL'], 'Dược': ['DHG', 'IMP'],
}
MA_NGANH = {m: n for n, ds in NGANH.items() for m in ds}
PHONG_THU = 'Phòng thủ (thực phẩm, tiêu dùng)'
BIEN = {'HOSE': 0.07, 'HNX': 0.10, 'UPCOM': 0.15}
f0 = lambda v: f'{v:,.0f}'.replace(',', '.')
pc = lambda v: ('%+.1f%%' % (v * 100)).replace('.', ',')
p0 = lambda v: ('%.0f%%' % (v * 100))


def _num(s):
    s = str(s).strip().replace(',', '')
    if s in ('', '-', 'nan', 'None'): return np.nan
    m = {'K': 1e3, 'M': 1e6, 'B': 1e9}
    return float(s[:-1]) * m[s[-1]] if s[-1] in m else float(s.rstrip('%'))


def nap(f):
    x = pd.read_csv(f, dtype=str, encoding='utf-8-sig')
    cols = [c.strip().lower() for c in x.columns]
    x.columns = cols
    x = x.rename(columns={'time': 'date', 'ngay': 'date', 'volume': 'kl', 'vol': 'kl', 'khoi_luong': 'kl'})
    if 'kl' not in x: x['kl'] = np.nan
    for c in ['open', 'high', 'low']:
        if c not in x: x[c] = np.nan
    x['date'] = pd.to_datetime(x.date)
    for c in ['open', 'high', 'low', 'close', 'kl']: x[c] = x[c].map(_num)
    return x[['date', 'open', 'high', 'low', 'close', 'kl']].sort_values('date').drop_duplicates('date', keep='last').reset_index(drop=True)


def lam_sach(x, bien, bo_ngay=None, la_chi_so=False):
    ghi = []
    if bo_ngay is not None: x = x[x.date < pd.Timestamp(bo_ngay)].reset_index(drop=True)
    if not la_chi_so:
        while len(x) and (x.kl.iloc[-1] == 0 or pd.isna(x.kl.iloc[-1])): x = x.iloc[:-1]
    for c in ['open', 'high', 'low']: x[c] = x[c].fillna(x.close)
    hi = x[['open', 'close', 'high']].max(axis=1); lo = x[['open', 'close', 'low']].min(axis=1)
    x = x.assign(high=hi, low=lo).reset_index(drop=True)
    if la_chi_so: return x, ghi
    r = x.close.pct_change()
    for i in x.index[r.abs() > bien + 0.0005]:
        R = (x.high[i] / (1 + bien) + x.low[i] / (1 - bien)) / 2
        f = R / x.close[i - 1]
        x.loc[:i - 1, ['open', 'high', 'low', 'close']] *= f; x.loc[:i - 1, 'kl'] /= f
        ghi.append('%s: %s vượt biên, nhân giá trước đó với %.4f (ước tính sự kiện quyền)' % (x.date[i].date(), pc(r[i]), f))
    return x, ghi


def ten_ma(f):
    return re.sub(r'\.(csv|xlsx?)$', '', os.path.basename(f), flags=re.I).split()[-1].upper()


def chi_bao(d, vni):
    c = d.close; hh = lambda k: d.high.rolling(k).max(); ll = lambda k: d.low.rolling(k).min()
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
    W = pd.DataFrame({'ma30w': m30, 'ma30w_on': m30 >= m30.shift(4) * 0.995, 'ma30w_len': m30 > m30.shift(4), 'ma20w': m20w})
    j = pd.merge_asof(d[['date']], W.reset_index().rename(columns={'date': 'wd'}), left_on='date', right_on='wd')
    for k in ['ma30w', 'ma20w']: d[k] = j[k].values
    d['ma30w_on'] = j.ma30w_on.fillna(False).values.astype(bool); d['ma30w_len'] = j.ma30w_len.fillna(False).values.astype(bool)
    d['tang3_ma'] = (c > d.ma30w) & d.ma30w_on & d.ma30w.notna()
    d['tang0'] = d.v20 >= 5e5
    d['dd20'] = c / c.rolling(20).max() - 1
    b = vni.reindex(d.date).ffill().values; rs = pd.Series(c.values / b)
    d['rs63'] = (rs / rs.shift(63) - 1).values
    d['rs63_tang'] = (rs / rs.shift(63) > 1).values
    d['rs_dinh'] = (rs >= rs.shift(1).rolling(63, min_periods=40).max()).values
    bs = pd.Series(b); d['vni_dd20'] = (bs / bs.rolling(20).max() - 1).values
    d['yeu_hon'] = (d.dd20 < d.vni_dd20).values
    d['tang3'] = d.tang3_ma & d.rs63_tang
    return d


def su_kien(d):
    ev = []; c = d.close.values; lo = d.low.values; hi = d.high.values; kl = d.kl.values; n = len(d)
    pct = d.pct.values; vx = d.vx.values; pos = d.pos.values; v20 = d.v20.values; rng = d.rng.values; ar20 = d.ar20.values
    last_sos = -99
    for i in range(60, n):
        h20 = hi[i - 20:i].max(); brk = c[i] > h20; up3 = pos[i] >= 2 / 3; loai = None
        if brk and up3 and pct[i] >= 4 and vx[i] >= 1.5: loai = 'SOS chặt'
        elif brk and up3 and pct[i] >= 2.5 and vx[i] >= 1.2: loai = 'SOS nới'
        if loai:
            if i - last_sos > 3: ev.append((i, loai))
            last_sos = i
        lv = lo[i - 20:i].min()
        if lo[i] < lv and lo[i - 1] >= lo[i - 21:i - 1].min():
            for j in range(i, min(i + 3, n)):
                if c[j] >= lv and kl[i] <= v20[i]: ev.append((j, 'spring')); break
                if (j > i and c[j] < lv and c[j - 1] < lv) or (c[j] < lv and kl[j] > v20[j]): ev.append((j, 'phá vỡ thật')); break
        if hi[i] > h20 and c[i] < h20 and vx[i] >= 1.2:
            ev.append((i, 'upthrust sau tăng' if c[i] / c[i - 40] - 1 >= 0.15 else 'upthrust'))
        if c[i] > c[i - 1] and (rng[i] < 0.7 * ar20[i] or pos[i] < 1 / 3) and kl[i] < min(kl[i - 1], kl[i - 2]):
            ev.append((i, 'nến tăng không cầu'))
        if vx[i] >= 2.0 and abs(pct[i]) <= 1.5 and rng[i] < ar20[i]: ev.append((i, 'nỗ lực không kết quả'))
        if vx[i] >= 2.0 and rng[i] >= 1.5 * ar20[i] and pos[i] < 0.5 and c[i] / c[i - 40] - 1 >= 0.15: ev.append((i, 'cao trào mua'))
    lv = []
    for t in range(20, n):
        p = t - 10
        if lo[p] == lo[p - 10:p + 11].min() and not any(abs(lo[p] / L['m'] - 1) <= 0.02 for L in lv):
            lv.append(dict(m=lo[p], lan=1, cuoi=p))
        lv = [L for L in lv if not (c[t] < L['m'] * 0.97 or t - L['cuoi'] > 120)]
        cand = [L for L in lv if abs(lo[t] / L['m'] - 1) <= 0.02 and c[t] >= L['m'] * 0.99 and t - L['cuoi'] >= 5]
        if cand and c[max(0, t - 5):t].max() >= lo[t] * 1.03:
            L = max(cand, key=lambda z: z['lan']); L['lan'] += 1; L['cuoi'] = t; ev.append((t, 'chạm hỗ trợ lần %d' % L['lan']))
    E = pd.DataFrame(ev, columns=['i', 'loai']).sort_values('i').reset_index(drop=True)
    E['ngay'] = d.date.values[E.i] if len(E) else []
    return E


def dem_nhom(r):
    ichi = bool(r.tren_may) or bool(r.tk_up) or bool(r.chikou); xh = bool(r.dragon) or bool(r.ma_dung_thu_tu)
    dt = r.rs63_tang == True
    return int(ichi) + int(xh) + int(dt), dict(Ichimoku=ichi, **{'Xu hướng': xh, 'Dòng tiền (RS)': dt})


def ket_qua(d):
    lo = d.low.values; hi = d.high.values; cv = d.close.values; n = len(d); kq = [None] * n; r22 = np.full(n, np.nan)
    for i in range(n - H):
        e = cv[i]; o = 'treo'
        for j in range(i + 1, i + H + 1):
            if lo[j] <= e * (1 - STOP): o = 'lỗ'; break
            if hi[j] >= e * (1 + TGT): o = 'lãi'; break
        kq[i] = o; r22[i] = cv[i + H] / e - 1
    d['kq'] = kq; d['r22'] = r22
    return d


def xep_nganh_tu_file(thu_muc, bien, bo_ngay, cut=None):
    ds = {}
    for f in glob.glob(os.path.join(thu_muc, '*.csv')):
        m = ten_ma(f)
        if m not in MA_NGANH: continue
        x, _ = lam_sach(nap(f), BIEN['HNX'] if m in ('PVS', 'IDC') else bien, bo_ngay); x = x[x.date <= cut] if cut is not None else x
        ds[m] = x.set_index('date')
    R = pd.DataFrame({m: x.close.pct_change() for m, x in ds.items()}); V = pd.DataFrame({m: x.close * x.kl for m, x in ds.items()})
    du = R.notna().sum(axis=1) >= 0.8 * len(ds); ngay = du[du].index.max(); R = R[R.index <= ngay]; V = V[V.index <= ngay]
    rows = []
    for n_, ms in NGANH.items():
        ms = [m for m in ms if m in R]
        k = R[ms].notna().sum(axis=1) if ms else None
        if not ms or k.iloc[-1] < 2: continue
        sr = R[ms].mean(axis=1).where(k >= 2); lvl = (1 + sr.fillna(0)).cumprod().where(sr.notna())
        sv = V[ms].sum(axis=1, min_count=1).where(k >= 2)
        if lvl.iloc[-64:].isna().any(): continue
        v10 = sv.rolling(10, min_periods=8).sum()
        rows.append(dict(nganh=n_, r63=lvl.iloc[-1] / lvl.iloc[-64] - 1, gt10=v10.iloc[-1], gt10_truoc=v10.iloc[-11], so_ma=int(k.iloc[-1])))
    return pd.DataFrame(rows), 'tính từ %d file, phiên %s' % (len(ds), ngay.date())


def hang_nganh(T):
    T = T.sort_values('r63', ascending=False).reset_index(drop=True); n = len(T); k = max(int(np.floor(n / 3)), 1)
    T['hang'] = np.arange(1, n + 1); T['nhom'] = np.where(T.hang <= k, 'dẫn đầu', np.where(T.hang > n - k, 'cuối', 'giữa'))
    T['dong_tien'] = T.gt10 > T.gt10_truoc
    return T


def chay(a):
    san = a.san.upper(); bien = BIEN.get(san, 0.07)
    d, ghi = lam_sach(nap(a.ma), bien, a.bo_tu_ngay)
    vx, _ = lam_sach(nap(a.vni), 0.07, a.bo_tu_ngay, la_chi_so=True); vni = vx.set_index('date').close
    if d.date.iloc[-1] > vni.index[-1]: d = d[d.date <= vni.index[-1]].reset_index(drop=True)
    cut = d.date.iloc[-1]; vni = vni[vni.index <= cut]
    d = ket_qua(chi_bao(d, vni)); r = d.iloc[-1]; n = len(d); E = su_kien(d); ma = ten_ma(a.ma)
    print('BỘ LỌC MÃ %s — dữ liệu đến phiên %s (%d phiên).' % (ma, r.date.date(), n))
    if ghi: print('Ghi chú dữ liệu:', '; '.join(ghi))
    ket = []
    vm50 = vni.rolling(50).mean(); vw = vni.resample('W-FRI').last().dropna(); vm30w = vw.rolling(30).mean()
    v_tren = vni.iloc[-1] > vm50.iloc[-1]; v_ma50_len = vm50.iloc[-1] > vm50.iloc[-11]
    v52 = vni.iloc[-250:].max(); v20 = vni.iloc[-1] / vni.iloc[-21] - 1
    print('1) VN-Index %.2f: %s MA50 %s (MA50 %s); %s MA30 tuần %s; 20 phiên %s; cách đỉnh 1 năm %s.'
          % (vni.iloc[-1], 'TRÊN' if v_tren else 'DƯỚI', f0(vm50.iloc[-1]), 'đi lên' if v_ma50_len else 'đi xuống',
             'trên' if vw.iloc[-1] > vm30w.iloc[-1] else 'dưới', f0(vm30w.iloc[-1]), pc(v20), pc(vni.iloc[-1] / v52 - 1)))
    if not v_tren: ket.append(('cấm', 'VN-Index dưới MA50: cấm đầu cơ mới (đầu tư chỉ pilot)'))
    tg = None
    if a.dxy_13t is not None:
        dx, ee = a.dxy_13t / 100, a.eem_13t / 100; tg = bool(dx > 0.018 and ee <= -0.03)
        print('2) DXY 13 tuần %s, EEM 13 tuần %s -> cảnh báo thế giới %s.' % (pc(dx), pc(ee), 'BẬT' if tg else 'tắt'))
        if tg: ket.append(('giảm', 'cảnh báo thế giới bật'))
    ng = MA_NGANH.get(ma); k_nganh = '?'
    T, nguon = xep_nganh_tu_file(a.nganh_thu_muc, bien, a.bo_tu_ngay, cut)
    T = hang_nganh(T)
    print('3) Xếp hạng %d ngành 63 phiên (%s):' % (len(T), nguon))
    print('   ' + ' | '.join('%d. %s %s%s' % (x.hang, x.nganh, pc(x.r63), ' ↑tiền' if x.dong_tien else '') for x in T.itertuples()))
    pt = T[T.nganh == PHONG_THU]; phong_thu_dau = bool(len(pt) and pt.nhom.iloc[0] == 'dẫn đầu')
    if ng in set(T.nganh):
        x = T[T.nganh == ng].iloc[0]
        k_nganh = 'C' if x.nhom == 'cuối' else ('G' if x.nhom == 'giữa' else ('DT' if x.dong_tien else 'D'))
        print('   Ngành %s: hạng %d/%d, nhóm %s, dòng tiền 2 tuần %s.' % (ng, x.hang, len(T), x.nhom, 'TĂNG' if x.dong_tien else 'không tăng'))
        if x.nhom == 'cuối': ket.append(('cấm', 'ngành nhóm một phần ba cuối'))
    if phong_thu_dau: ket.append(('giảm', 'nhóm phòng thủ dẫn đầu'))
    t0 = r.v20 >= 5e5 and san != 'UPCOM'
    if not t0: ket.append(('cấm', 'trượt tầng 0 (KL TB20 %s cp < 500.000)' % f0(r.v20)))
    tren30 = r.close > r.ma30w
    if tren30 and r.ma30w_len: gd = 'giai đoạn 2 (giá trên MA30 tuần đi lên)'
    elif tren30 and r.ma30w_on: gd = 'giá trên MA30 tuần đi ngang (cuối GĐ1 hoặc GĐ3)'
    elif tren30: gd = 'giá vừa lên trên MA30 tuần còn dốc xuống'
    elif r.ma30w_on: gd = 'giá dưới MA30 tuần đi ngang (GĐ1 hoặc GĐ3)'
    else: gd = 'giai đoạn 4 (giá dưới MA30 tuần đi xuống)'
    print('4) Tầng 0: KL TB20 %s -> %s. Giá %s, MA30 tuần %s -> %s. RS 3 tháng %s%s.' % (
        f0(r.v20), 'đạt' if t0 else 'TRƯỢT', f0(r.close), f0(r.ma30w), gd, pc(r.rs63), ', RS ở đỉnh 3 tháng' if r.rs_dinh else ''))
    print('   Mây %s | Dragon %s | MA20>MA50 %s | Tenkan>Kijun %s | MA20 %s, MA50 %s, Kijun %s (cách %s).' % (
        'trên' if r.tren_may else ('trong' if r.trong_may else 'dưới'), 'có' if r.dragon else 'không', 'có' if r.ma_dung_thu_tu else 'không',
        'có' if r.tk_up else 'không', f0(r.ma20), f0(r.ma50), f0(r.kijun), pc(r.d_kijun)))
    if not r.tang3:
        thieu = [] if r.tang3_ma else ['giá trên MA30 tuần không dốc xuống']
        if not r.rs63_tang: thieu.append('RS 3 tháng tăng')
        ket.append(('cấm', 'trượt tầng 3 (thiếu: ' + ', '.join(thieu) + ')'))
    gan = E[E.i >= n - 3]; gan10 = E[E.i >= n - 10]
    print('5) Sự kiện 10 phiên:', ', '.join('%s %s' % (pd.Timestamp(t).strftime('%d/%m'), l) for t, l in zip(gan10.ngay, gan10.loai)) or 'không có')
    sos3 = gan[gan.loai.str.startswith('SOS')]; spr3 = gan[gan.loai == 'spring']; ht = gan[gan.loai.str.startswith('chạm hỗ trợ')]
    co_sos = len(sos3) > 0; sos_i = int(sos3.i.iloc[-1]) if co_sos else None
    nhom, ct = dem_nhom(r); nhom_tong = nhom + 1 if co_sos else nhom
    print('   Đếm nhóm %d/4 (%s).' % (nhom_tong, ', '.join('%s %s' % (k, 'có' if v else 'không') for k, v in ct.items())))
    cam = []
    if r.trong_may: cam.append('giá trong mây Ichimoku')
    if r.yeu_hon: cam.append('yếu hơn VN-Index 20 phiên (%s so với %s)' % (pc(r.dd20), pc(r.vni_dd20)))
    for l in ['phá vỡ thật', 'upthrust sau tăng', 'upthrust', 'nến tăng không cầu', 'nỗ lực không kết quả', 'cao trào mua']:
        if (gan.loai == l).any(): cam.append('%s trong 3 phiên gần nhất' % l)
    if r.d_kijun > 0.07 and not co_sos: cam.append('cách Kijun %s > 7%% (mua đuổi)' % pc(r.d_kijun))
    for c_ in cam: ket.append(('cấm', c_))
    kich = max(d.high.iloc[-20:].max(), r.close)
    if co_sos:
        if nhom_tong < 3: ket.append(('chờ', 'SOS nhưng chỉ %d/4 nhóm' % nhom_tong))
        if r.d_kijun > 0.07: ket.append(('giảm', 'SOS cách Kijun > 7%'))
    elif len(spr3): ket.append(('chờ', 'spring chỉ vào danh sách chờ'))
    elif len(ht): ket.append(('chờ', 'chạm hỗ trợ, chưa có tín hiệu'))
    else: ket.append(('chờ', 'chưa có SOS trong 3 phiên'))
    e = r.close; day_nen = d.low.iloc[-20:].min() if not co_sos else d.low.iloc[max(0, sos_i - 20):sos_i + 1].min()
    sl = min(e * (1 - STOP), day_nen * 0.985)
    if sl < e * 0.90: sl = e * 0.90
    R = e - sl
    can = {'MA20': r.ma20, 'MA50': r.ma50, 'Kijun': r.kijun, 'đỉnh mây': r.may_tren, 'MA30 tuần': r.ma30w, 'đỉnh 60 phiên': d.high.iloc[-61:-1].max(), 'đỉnh 1 năm': d.high.iloc[-251:-1].max()}
    tren = sorted([(v, k) for k, v in can.items() if pd.notna(v) and v > e * 1.005])
    rr = (tren[0][0] - e) / R if tren else np.nan
    print('   Nếu mua %s: cắt lỗ %s (%s); 2R %s. Cản: %s. R:R tới cản gần nhất %s.' % (
        f0(e), f0(sl), pc(sl / e - 1), f0(e + 2 * R), ', '.join('%s %s' % (k, f0(v)) for v, k in tren) or 'không có', ('%.1f' % rr) if tren else '—'))
    if tren and rr < 2: ket.append(('chờ', 'R:R tới cản gần nhất %.1f < 2 (đầu tư)' % rr))
    print('   Giá kích hoạt SOS: đóng cửa trên %s, tăng ≥ 2,5%%, KL ≥ %s cp.' % (f0(kich), f0(1.2 * r.v20)))
    moc = d[d.kq.notna() & d.tang0]
    if len(moc) > 200:
        Ei = E.merge(d[['kq', 'r22']], left_on='i', right_index=True); Ei = Ei[Ei.kq.notna()]; s = Ei[Ei.loai.str.startswith('SOS')]
        print('6) Riêng %s: mua ngày bất kỳ %s/22 phiên, %s chạm cắt lỗ; SOS %d lần: %s, %s chạm cắt lỗ, %s đạt +14%%.' % (
            ma, pc(moc.r22.mean()), p0((moc.kq == 'lỗ').mean()), len(s), pc(s.r22.mean()) if len(s) else '—',
            p0((s.kq == 'lỗ').mean()) if len(s) else '—', p0((s.kq == 'lãi').mean()) if len(s) else '—'))
    cams = [c for m, c in ket if m == 'cấm']; chos = [c for m, c in ket if m == 'chờ']; giams = [c for m, c in ket if m == 'giảm']
    print('KẾT LUẬN:', ('KHÔNG MUA. ' + '; '.join(cams)) if cams else (('CHỜ. ' + '; '.join(chos)) if chos else 'ĐỦ ĐIỀU KIỆN MUA LÔ 1'),
          ('| Giảm KL: ' + '; '.join(giams)) if giams else '')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('ma'); ap.add_argument('--vni', required=True); ap.add_argument('--san', default='HOSE')
    ap.add_argument('--dxy-13t', type=float); ap.add_argument('--eem-13t', type=float)
    ap.add_argument('--nganh-thu-muc'); ap.add_argument('--bo-tu-ngay')
    chay(ap.parse_args())
