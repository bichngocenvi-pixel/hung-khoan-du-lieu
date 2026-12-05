"""Mô phỏng TOÀN BỘ quy trình đầu cơ của framework/01 (bản 30/11/2026) trên rổ VN30, 2008 – 25/11/2026.

Tài khoản riêng cho track đầu cơ (trong tài khoản thật track này tối đa 20% NAV):
  - tối đa 4 vị thế; mỗi vị thế dự kiến 1/4 vốn track (một nửa khi có lớp giảm khối lượng);
  - mua 3 lô 30/50/20; bán 3 lô (2R / mục tiêu nền 1,618 / trailing); time-stop 10 và 15 phiên;
    mốc cấu trúc; cổ phiếu chỉ bán được từ phiên T+2; phí và thuế 0,35% một vòng.
Mọi lệnh khớp ở giá đóng cửa phiên ra quyết định (trừ chốt lời bằng lệnh giới hạn trong phiên).
"""
import numpy as np, pandas as pd
import os
from du_lieu import nap_kho, VN30, NGANH, MA_NGANH
from chi_bao import chi_bao, su_kien, nhom_tin_hieu

PHI_MUA, PHI_BAN = 0.0015, 0.0020
MAC_DINH = dict(tang1=True, tang2=True, tang3=True, nhom=True, cam=True, rr=True, nua=True, tran=True,
                lo=True, thoat='framework', trail='day3', cau_truc_nen=True, hoa_von_2R=True, time_stop=True,
                mua_mo_cua=False, so_vt=4, ngau_nhien=None, thoat_ut=True, nua_kijun=True,
                ro='theo_ky', the_gioi=False, kn=None, song_nganh=False, tu_ngay=None, thoat_sos=None)
CAM = ('pha_vo', 'ut', 'ut_sau_tang', 'khong_cau', 'no_luc', 'cao_trao')


def doc_tuan(f):
    x = pd.read_csv(f, dtype=str, encoding='utf-8-sig').iloc[:, :2]; x.columns = ['date', 'close']
    x['date'] = pd.to_datetime(x.date, format='%d/%m/%Y'); x['close'] = x.close.str.replace(',', '').astype(float)
    return x.sort_values('date').drop_duplicates('date').set_index('date').close


def lop_the_gioi(D, kho):
    w = pd.read_csv(os.path.join(kho, 'the_gioi.csv'), parse_dates=['tuan']).set_index('tuan').sort_index()
    w = w[~w.index.duplicated(keep='last')].dropna()
    w['dx13'] = w.dxy / w.dxy.shift(13) - 1; w['ee13'] = w.eem / w.eem.shift(13) - 1
    w['bat'] = (w.dx13 > 0.018) & (w.ee13 <= -0.03)
    w.index = w.index + pd.Timedelta(days=7)   # tuần bắt đầu ngày S chỉ biết đủ từ thứ Hai sau đó
    j = pd.merge_asof(pd.DataFrame({'date': pd.DatetimeIndex(D).values}), w.reset_index().rename(columns={'index': 'date', 'tuan': 'date'}), on='date')
    return j.set_index('date')


def lop_khoi_ngoai(D, kho):
    k = pd.read_csv(os.path.join(kho, 'kn_ro.csv'), parse_dates=['ngay']).drop_duplicates('ngay', keep='last').set_index('ngay').ro_nn
    ro_nn = k.reindex(D)
    K = pd.DataFrame({'ro_nn': ro_nn})
    K['ro_nn5'] = ro_nn.rolling(5, min_periods=3).sum(); K['ro_nn20'] = ro_nn.rolling(20, min_periods=10).sum()
    return K.shift(1)   # khối ngoại công bố sau phiên: dùng số liệu phiên liền trước


def chuan_bi(kho):
    ds, vni, ghi = nap_kho(kho)
    D = vni.index; vni = vni.copy(); vni['ma50'] = vni.close.rolling(50).mean()
    R = pd.DataFrame({m: x.set_index('date').close.pct_change().where(x.set_index('date').niem_yet)
                      for m, x in ds.items() if m in MA_NGANH}).reindex(D)
    S = {}
    for n_, ms in NGANH.items():
        ms = [m for m in ms if m in R]; k = R[ms].notna().sum(axis=1)
        sr = R[ms].mean(axis=1).where(k >= 2); lvl = (1 + sr.fillna(0)).cumprod().where(sr.notna())
        S[n_] = lvl / lvl.shift(63) - 1
    GT = pd.DataFrame({m: (x.set_index('date').close * x.set_index('date').kl).where(x.set_index('date').niem_yet)
                       for m, x in ds.items() if m in MA_NGANH}).reindex(D)
    DTN = {}
    for n_, ms in NGANH.items():
        ms = [m for m in ms if m in GT]
        g = GT[ms].sum(axis=1, min_count=1); g10 = g.rolling(10, min_periods=8).sum()
        DTN[n_] = (g10 > g10.shift(10)).values
    S = pd.DataFrame(S); me = S.groupby(S.index.to_period('M')).tail(1); nhom = {}
    for t, r in me.iterrows():
        r = r.dropna().sort_values(ascending=False)
        if len(r) < 6: continue
        k = int(np.floor(len(r) / 3))
        nhom[t.to_period('M') + 1] = {n_: ('dẫn đầu' if i < k else ('cuối' if i >= len(r) - k else 'giữa')) for i, n_ in enumerate(r.index)}
    NH = [nhom.get(p) for p in D.to_period('M')]
    # rổ VN30 theo từng kỳ
    ls = pd.read_csv(os.path.join(kho, 'vn30_thanh_phan_tung_ky.csv'))
    ls['d'] = pd.to_datetime(ls.hieu_luc.str.split('~').str[0], format='mixed'); ls = ls.sort_values('d')
    U = sorted(set(' '.join(ls.ro_30_ma).split()) | set(VN30))
    U = [m for m in U if m in ds]
    ALL = sorted(m for m in ds if m not in ('FLC', 'EEM'))
    U = sorted(set(U) | set(ALL))
    MEM = pd.DataFrame(False, index=D, columns=U)
    for i, r in enumerate(ls.itertuples()):
        den = ls.d.iloc[i + 1] if i + 1 < len(ls) else D[-1] + pd.Timedelta(days=1)
        for m in r.ro_30_ma.split():
            if m in MEM: MEM.loc[(D >= r.d) & (D < den), m] = True
    A = {}
    for m in U:
        d = su_kien(chi_bao(ds[m], vni)); d['nhom'] = nhom_tin_hieu(d)
        A[m] = d.set_index('date').reindex(D)
    K = lop_khoi_ngoai(D, kho); KM = {}
    TG = lop_the_gioi(D, kho)
    rv = vni.close.pct_change().fillna(0)
    rr = pd.DataFrame({m: A[m].close.pct_change().where(A[m].niem_yet.fillna(False).astype(bool)) for m in U})
    ro_ky = rr.where(MEM.shift(1, fill_value=False)).mean(axis=1).fillna(0)
    tim = (vni.close.shift(1) > vni.ma50.shift(1)).astype(float) * rv
    chuan = pd.DataFrame({'VN-Index mua giữ': (1 + rv).cumprod(),
                          'VN30 hiện tại tỷ trọng đều, mua giữ': (1 + rr[VN30].mean(axis=1).fillna(0)).cumprod(),
                          'Rổ VN30 theo kỳ tỷ trọng đều': (1 + ro_ky).cumprod(),
                          'VN-Index, chỉ giữ khi trên MA50': (1 + tim).cumprod()})
    cs = pd.read_csv(os.path.join(kho, 'chi_so.csv.gz'), parse_dates=['ngay']).drop_duplicates(['ma', 'ngay'], keep='last')
    v = cs[cs.ma == 'VN30'].set_index('ngay').sort_index().dong.reindex(D).ffill()
    chuan['Chỉ số VN30'] = v / v.dropna().iloc[0]
    X = {m: {k: A[m][k].values for k in A[m].columns} for m in U}
    for m in U:
        for k in ['niem_yet', 'sos', 'tang3', 'trong_may', 'yeu_hon', 'tran', 'cao_trao', 'ut_sau_tang'] + list(CAM):
            X[m][k] = pd.Series(X[m][k]).fillna(False).astype(bool).values
        X[m]['kn20'] = np.full(len(D), np.nan)
    MEMv = {t: [m for m in U if MEM.iat[t, MEM.columns.get_loc(m)]] for t in range(len(D))}
    return dict(D=D, vni=vni, X=X, NH=NH, chuan=chuan, ghi=ghi, S=S, A=A, U=U, MEM=MEM, MEMv=MEMv, K=K, TG=TG, ALL=ALL, DTN=DTN, ds=ds)


def dung_lo(x, si, c):
    day = x['l20'][si] if not np.isnan(x['l20'][si]) else c * 0.9
    return max(min(c * 0.93, day * 0.985), c * 0.90)


def loc(x, m, t, si, cfg, vc, vm, nh, tg=False, K=None, dtn=None):
    c = x['close'][t]
    if not x['niem_yet'][t] or not (x['v20'][t] >= 5e5): return None, 'tầng 0'
    if cfg['tang1'] and not (vc[t] > vm[t]): return None, 'tầng 1'
    ng = MA_NGANH.get(m)
    if cfg['tang2'] and nh and ng in nh and nh[ng] == 'cuối': return None, 'tầng 2'
    if cfg['song_nganh'] and not (nh and ng in nh and nh[ng] == 'dẫn đầu' and dtn is not None and dtn[ng][t]): return None, 'không trong sóng ngành'
    if cfg['tang3'] and not x['tang3'][t]: return None, 'tầng 3'
    if cfg['nhom'] and 1 + x['nhom'][t] < 3: return None, 'đếm nhóm'
    if cfg['tran'] and x['tran'][t]: return None, 'đóng cửa trần'
    if cfg['cam']:
        if x['trong_may'][t]: return None, 'cấm: trong mây'
        if x['yeu_hon'][t]: return None, 'cấm: yếu hơn VN-Index'
        for k in CAM:
            if x[k][max(0, t - 2):t + 1].any(): return None, 'cấm: ' + k
    sl = dung_lo(x, si, c)
    if cfg['rr']:
        can = [v for v in (x['ma20'][t], x['ma50'][t], x['kijun'][t], x['may_tren'][t], x['ma30w'][t], x['h60'][t], x['h250'][t])
               if not np.isnan(v) and v > c * 1.005]
        if can and (min(can) - c) / (c - sl) < 2.5: return None, 'R:R < 2,5'
    kn = cfg['kn']
    if cfg['the_gioi'] == 'cam' and tg: return None, 'cảnh báo thế giới: cấm'
    if kn == 'ro5' and K is not None and K['ro_nn5'] < 0: return None, 'khối ngoại: rổ bán ròng 5 phiên'
    if kn == 'ro20' and K is not None and K['ro_nn20'] < 0: return None, 'khối ngoại: rổ bán ròng 20 phiên'
    if kn == 'ro500' and K is not None and K['ro_nn'] <= -500: return None, 'khối ngoại: rổ bán ròng ≥ 500 tỷ'
    if kn == 'ma20' and x['kn20'][t] < 0: return None, 'khối ngoại: mã bán ròng 20 phiên'
    nua = cfg['nua'] and ((cfg['nua_kijun'] and x['d_kijun'][t] > 0.07) or bool(nh and nh.get('Phòng thủ') == 'dẫn đầu'))
    if cfg['the_gioi'] is True and tg: nua = True
    if kn == 'ma20_nua' and x['kn20'][t] < 0: nua = True
    if kn == 'ro5_nua' and K is not None and K['ro_nn5'] < 0: nua = True
    return dict(sl=sl, nua=nua), 'đạt'


class MoPhong:
    def __init__(self, B, **kw):
        self.cfg = {**MAC_DINH, **kw}; self.B = B; self.X = B['X']; self.D = B['D']
        self.cash = 1.0; self.pos = {}; self.lenh = []; self.da_dung = set(); self.ly_do_loai = {}

    # ---- giao dịch ----
    def mua(self, m, t, gt, gia):
        gt = min(gt, self.cash / (1 + PHI_MUA))
        if gt <= 1e-9: return 0.0
        q = gt / gia; P = self.pos[m]
        self.cash -= q * gia * (1 + PHI_MUA); P['lots'].append([q, gia, t]); P['chi'] += q * gia * (1 + PHI_MUA)
        P['sh_mua'] += q; P['gia_mua'] += q * gia
        return q

    def ban(self, m, t, sl, gia, ly):
        P = self.pos[m]; con = sl
        for L in P['lots']:
            if con <= 1e-12: break
            if L[2] > t - 2: continue           # T+2: chưa về tài khoản
            q = min(L[0], con); L[0] -= q; con -= q
            self.cash += q * gia * (1 - PHI_BAN); P['thu'] += q * gia * (1 - PHI_BAN); P['ban'].append((t, q, gia, ly))
        P['lots'] = [L for L in P['lots'] if L[0] > 1e-12]

    def sh(self, m): return sum(L[0] for L in self.pos[m]['lots'])

    def mo(self, m, t, gia, o):
        c = self.cfg; x = self.X[m]; si = o['si']
        sl = dung_lo(x, si, gia); R0 = gia - sl
        eq = self.cash + self.gia_tri(t); slot = eq / c['so_vt'] * (0.5 if o['nua'] else 1.0)
        top = x['h20'][si]; h = top - x['l20'][si]
        self.pos[m] = dict(lots=[], chi=0.0, thu=0.0, ban=[], sh_mua=0.0, gia_mua=0.0, t0=t, si=si, e0=gia, R0=R0, stop=sl,
                           slot=slot, nua=o['nua'], sos_h=x['high'][si], sos_l=x['low'][si], nen_tren=top, t2=max(top + 1.618 * h, gia + 3 * R0),
                           b1=False, b2=False, m2=False, m3=False, ts2=False, max_c=gia, thoat=None)
        self.mua(m, t, (0.30 if c['lo'] else 1.0) * slot, gia)

    def dong(self, m, t):
        P = self.pos.pop(m)
        x = self.X[m]; ly = P['ban'][-1][3] if P['ban'] else 'cuối kỳ'
        self.lenh.append(dict(ma=m, vao=self.D[P['t0']], ra=self.D[t], so_phien=t - P['t0'], e0=P['e0'], R0=P['R0'],
                              chi=P['chi'], thu=P['thu'], lai=P['thu'] - P['chi'], lai_pct=P['thu'] / P['chi'] - 1,
                              lai_R=(P['thu'] - P['chi']) / (P['chi'] / P['e0'] * P['R0']) if P['chi'] else 0,
                              ly_do=ly, nua=P['nua'], m2=P['m2'], m3=P['m3'], b1=P['b1'], b2=P['b2'],
                              r63=x['close'][P['si']] / x['close'][P['si'] - 63] - 1 if P['si'] >= 63 else np.nan,
                              vn30=bool(self.B['MEM'][m].iat[P['t0']]) if m in self.B['MEM'] else False,
                              nganh=MA_NGANH.get(m, ''), nhom_nganh=(self.B['NH'][P['t0']] or {}).get(MA_NGANH.get(m, ''), ''),
                              dt_nganh=bool(self.B['DTN'][MA_NGANH[m]][P['t0']]) if MA_NGANH.get(m) in self.B.get('DTN', {}) else False))

    def gia_tri(self, t):
        v = 0.0
        for m, P in self.pos.items():
            c = self.X[m]['close'][t]
            if np.isnan(c): c = P.get('c_cuoi', P['e0'])
            else: P['c_cuoi'] = c
            v += sum(L[0] for L in P['lots']) * c
        return v

    # ---- quản lý một vị thế trong phiên t ----
    def quan_ly(self, m, t):
        c_ = self.cfg; P = self.pos[m]; x = self.X[m]; c = x['close'][t]
        if np.isnan(c): return
        if P['thoat']: self.ban(m, t, self.sh(m), c, P['thoat']); return
        e0, R0 = P['e0'], P['R0']; du = t - P['t0'] >= 2
        if c_['thoat'] == 'don_gian':
            if not du: return
            ly = None
            if x['low'][t] <= e0 * 0.93: ly, g = 'cắt lỗ −7%', min(e0 * 0.93, x['open'][t])
            elif x['high'][t] >= e0 * 1.14: ly, g = 'chốt +14%', max(e0 * 1.14, x['open'][t])
            elif t - P['t0'] >= 22: ly, g = 'hết 22 phiên', c
            if ly: self.ban(m, t, self.sh(m), g, ly); P['thoat'] = ly
            return
        if du and not P['b1'] and x['high'][t] >= e0 + 2 * R0:
            self.ban(m, t, self.sh(m) / 3, max(e0 + 2 * R0, x['open'][t]), 'bán lô 1 tại 2R'); P['b1'] = True
        if du and P['b1'] and not P['b2'] and x['high'][t] >= P['t2']:
            self.ban(m, t, self.sh(m) / 2, max(P['t2'], x['open'][t]), 'bán lô 2 tại mục tiêu nền'); P['b2'] = True
        P['max_c'] = max(P['max_c'], c)
        avg = P['gia_mua'] / P['sh_mua']
        if c_['hoa_von_2R'] and P['max_c'] >= e0 + 2 * R0: P['stop'] = max(P['stop'], avg)
        ly = None
        if c < P['stop']: ly = 'đóng cửa dưới cắt lỗ'
        elif not np.isnan(x['may_tren'][t]) and c <= x['may_tren'][t]: ly = 'cấu trúc: quay lại mây'
        elif not np.isnan(x['ma20w'][t]) and c < x['ma20w'][t]: ly = 'cấu trúc: mất MA20 tuần'
        elif c_['cau_truc_nen'] and c < P['nen_tren']: ly = 'cấu trúc: dưới đỉnh nền'
        elif c_['thoat_ut'] and x['cao_trao'][t]: ly = 'cao trào mua'
        elif c_['thoat_ut'] and x['ut_sau_tang'][t]: ly = 'upthrust sau tăng'
        elif c_['thoat_sos'] == 'A' and c < P['sos_l']: ly = 'dưới đáy nến SOS'   # chỉ sổ bóng (05/12/2026); mặc định tắt
        elif P['max_c'] >= e0 + R0 and c_['trail'] == 'day3' and c < x['low3'][t]: ly = 'trailing đáy 3 phiên'
        elif P['max_c'] >= e0 + R0 and c_['trail'] == 'ma20' and c < x['ma20'][t]: ly = 'trailing MA20'
        if ly is None and c_['time_stop']:
            s = t - (P['t0'] + 2)
            if s == 10 and not (c >= e0 + R0 or c > P['sos_h']): self.ban(m, t, self.sh(m) / 2, c, 'time-stop 10 phiên (bán 50%)')
            if s >= 15 and not P['ts2']:
                P['ts2'] = True
                if c < avg or c < x['ma20'][t]: ly = 'time-stop 15 phiên'
        if ly:
            P['thoat'] = ly; self.ban(m, t, self.sh(m), c, ly); return
        if c_['lo']:
            if not P['m2'] and t > P['t0'] and t <= P['si'] + 10 and c > P['sos_h'] and c > avg:
                self.mua(m, t, 0.5 * P['slot'], c); P['m2'] = True
            elif P['m2'] and not P['m3'] and c >= e0 + R0 and c > x['h20'][t] and x['vx'][t] >= 1.5:
                self.mua(m, t, 0.2 * P['slot'], c); P['m3'] = True
                P['stop'] = max(P['stop'], P['gia_mua'] / P['sh_mua'])

    def chay(self):
        c_ = self.cfg; D = self.D; n = len(D); X = self.X
        vc = self.B['vni'].close.values; vm = self.B['vni'].ma50.values; NH = self.B['NH']
        rng = np.random.default_rng(c_['ngau_nhien']) if c_['ngau_nhien'] is not None else None
        eq = np.ones(n); dt = np.zeros(n); cho = []
        TGv = self.B['TG'].bat.fillna(False).values; Kv = {k: self.B['K'][k].values for k in self.B['K']}
        for t in range(n):
            for m, o in cho:
                g = X[m]['open'][t]
                if not np.isnan(g) and len(self.pos) < c_['so_vt'] and m not in self.pos: self.mo(m, t, g, o)
            cho = []
            for m in list(self.pos):
                self.quan_ly(m, t)
                if self.sh(m) <= 1e-12 and self.pos[m]['sh_mua'] > 0: self.dong(m, t)
            if len(self.pos) < c_['so_vt'] and t >= 60 and (c_['tu_ngay'] is None or D[t] >= pd.Timestamp(c_['tu_ngay'])):
                ung = []
                ds_ma = VN30 if c_['ro'] == 'hien_tai' else (self.B['ALL'] if c_['ro'] == 'tat_ca' else self.B['MEMv'][t])
                tg = bool(TGv[t]); Kt = {k: Kv[k][t] for k in Kv}
                for m in ds_ma:
                    if m in self.pos: continue
                    x = X[m]
                    if np.isnan(x['close'][t]): continue
                    si = next((i for i in (t, t - 1, t - 2) if x['sos'][i]), None)
                    if si is None or (m, si) in self.da_dung: continue
                    o, ly = loc(x, m, t, si, c_, vc, vm, NH[t], tg, Kt, self.B.get('DTN'))
                    if si == t: self.ly_do_loai[ly] = self.ly_do_loai.get(ly, 0) + 1
                    if o: ung.append((m, si, o, x['rs63'][t] if rng is None else rng.random()))
                ung.sort(key=lambda z: -z[3])
                for m, si, o, _ in ung:
                    if len(self.pos) + len(cho) >= c_['so_vt']: break
                    self.da_dung.add((m, si)); o['si'] = si
                    if c_['mua_mo_cua']:
                        if t + 1 < n: cho.append((m, o))
                    else: self.mo(m, t, X[m]['close'][t], o)
            eq[t] = self.cash + self.gia_tri(t); dt[t] = 1 - self.cash / eq[t]
        for m in list(self.pos):
            P = self.pos[m]; c = P.get('c_cuoi', P['e0'])
            q = self.sh(m); self.cash += q * c * (1 - PHI_BAN); P['thu'] += q * c * (1 - PHI_BAN); P['ban'].append((n - 1, q, c, 'còn giữ cuối kỳ'))
            P['lots'] = []; self.dong(m, n - 1)
        return pd.Series(eq, index=D), pd.Series(dt, index=D), pd.DataFrame(self.lenh)


def chay(B, **kw):
    return MoPhong(B, **kw).chay()


# ---------------- thước đo ----------------
def cagr(s):
    y = (s.index[-1] - s.index[0]).days / 365.25
    return (s.iloc[-1] / s.iloc[0]) ** (1 / y) - 1 if y > 0 else np.nan


def maxdd(s):
    return (s / s.cummax() - 1).min()


def do(eq, dt, L, tu, den):
    s = eq[(eq.index >= tu) & (eq.index <= den)]
    l = L[(L.vao >= tu) & (L.vao <= den)] if len(L) else L
    r = dict(cagr=cagr(s), dd=maxdd(s), tong=s.iloc[-1] / s.iloc[0] - 1, dau_tu=dt[(dt.index >= tu) & (dt.index <= den)].mean())
    if len(l):
        th = l[l.lai > 0]; th_ = l[l.lai <= 0]
        r.update(so_lenh=len(l), thang=len(th) / len(l), lai_tb=l.lai_pct.mean(), thang_tb=th.lai_pct.mean() if len(th) else np.nan,
                 thua_tb=th_.lai_pct.mean() if len(th_) else np.nan, R_tb=l.lai_R.mean(), phien=l.so_phien.median(),
                 he_so=(th.lai.sum() / -th_.lai.sum()) if len(th_) and th_.lai.sum() < 0 else np.nan)
    else: r.update(so_lenh=0)
    return r
