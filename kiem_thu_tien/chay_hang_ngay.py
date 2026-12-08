"""Kiểm thử tiến 6 sổ lệnh giấy (kế hoạch: phan-tich/2026-12-03-ke-hoach-kiem-thu-tien-6-so.md).
Dùng: python3 chay_hang_ngay.py [kho] [ngay_bat_dau=2026-12-03]
Chạy lại toàn bộ trên kho mỗi ngày; chỉ tính lệnh và danh mục từ ngày bắt đầu. Ghi ket_qua/*.csv và in tóm tắt ngắn."""
import sys, os, json, numpy as np, pandas as pd
DIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, DIR)
from he_thong import chuan_bi, chay, VN30
from du_lieu import NGANH, MA_NGANH
import f6
KHO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DIR, 'kho')
BD = pd.Timestamp(sys.argv[2] if len(sys.argv) > 2 else '2026-12-03')
OUT = os.path.join(DIR, 'ket_qua'); os.makedirs(OUT, exist_ok=True)
PHI_MUA, PHI_BAN = 0.0015, 0.0020

B = chuan_bi(KHO); D = B['D']; A = B['A']; vni = B['vni']; t_cuoi = D[-1]
if t_cuoi < BD: print('Chưa đến ngày bắt đầu kiểm thử (%s); dữ liệu đến %s.' % (BD.date(), t_cuoi.date()))
# ---------- sổ đầu cơ ----------
SO_DC = {'A': dict(ro='tat_ca'),
         'R+TG+KN': dict(ro='tat_ca', cau_truc_nen=False, thoat_ut=False, the_gioi='cam', kn='ro5')}
LENH, NAV = [], {}
for ten, kw in SO_DC.items():
    eq, dt, L = chay(B, tu_ngay=BD, **kw)
    NAV[ten] = eq[eq.index >= BD - pd.Timedelta(days=7)]
    if len(L):
        L = L[L.vao >= BD].copy(); L.insert(0, 'so', ten); LENH.append(L)
LENH = pd.concat(LENH) if LENH else pd.DataFrame()
# ---------- sổ bóng (từ 05/12/2026): R+TG+KN thêm luật thoát khi đóng cửa dưới đáy nến SOS ----------
# Chỉ theo dõi, không vào NAV/lệnh của 6 sổ, không ghi Sheet. Lỗi ở đây không được làm hỏng phần còn lại.
BONG = {}
try:
    kw0 = dict(ro='tat_ca', cau_truc_nen=False, thoat_ut=False, the_gioi='cam', kn='ro5')
    _, _, Lg = chay(B, tu_ngay=BD, **kw0); eqb, _, Lb = chay(B, tu_ngay=BD, thoat_sos='A', **kw0)
    eqg, _, _ = chay(B, tu_ngay=BD, **kw0)
    def _n(e): e = e[e.index >= BD - pd.Timedelta(days=7)]; e = e[e.index >= BD]; return e / e.iloc[0] if len(e) else e
    nb, ng = _n(eqb), _n(eqg)
    pd.DataFrame({'R+TG+KN': ng, 'bóng: R+TG+KN + đáy SOS': nb}).round(4).to_csv(os.path.join(OUT, 'bong_nav.csv'), date_format='%Y-%m-%d')
    Lb = Lb[Lb.vao >= BD] if len(Lb) else Lb; Lg = Lg[Lg.vao >= BD] if len(Lg) else Lg
    if len(Lb): Lb.to_csv(os.path.join(OUT, 'bong_lenh.csv'), index=False, date_format='%Y-%m-%d')
    khac = 0
    if len(Lb) and len(Lg):
        mg = Lb.merge(Lg, on=['ma', 'vao'], how='outer', suffixes=('_b', '_g'), indicator=True)
        khac = int(((mg._merge != 'both') | (mg.ra_b != mg.ra_g)).sum())
    elif len(Lb) != len(Lg): khac = abs(len(Lb) - len(Lg))
    BONG = dict(nav_bong=round(float(nb.iloc[-1]) * 100 - 100, 2) if len(nb) else None, nav_goc=round(float(ng.iloc[-1]) * 100 - 100, 2) if len(ng) else None,
                lenh_bong=int(len(Lb)), lenh_goc=int(len(Lg)), lenh_khac_nhau=khac)
except Exception as e:
    BONG = dict(loi=str(e)[:120])
# ---------- sổ danh mục tháng ----------
C = pd.DataFrame({m: A[m].close for m in B['ALL']})
NY = pd.DataFrame({m: A[m].niem_yet.fillna(False).astype(bool) for m in B['ALL']})
V20 = pd.DataFrame({m: A[m].v20 for m in B['ALL']}); RS = pd.DataFrame({m: A[m].rs63 for m in B['ALL']})
R = C.pct_change().where(NY)
gg = pd.read_csv(os.path.join(KHO, 'gia_goc.csv.gz'), parse_dates=['ngay']).drop_duplicates(['ma', 'ngay'], keep='last')
GOC = {m: g.set_index('ngay').dong_goc.sort_index() for m, g in gg.groupby('ma')}
CB = f6.co_ban(f6.doc_vndirect(os.path.join(DIR, '..', 'du_lieu_goc', 'vndirect_bctc_gia_77ma_2026-12-03.csv.gz')))
nd = pd.Series(D, index=D); me = list(nd.groupby(D.to_period('M')).max())
QD = [d for d in D if d >= BD][:1] + [d for d in me if d > BD and d < t_cuoi]   # ngày ra quyết định: ngày đầu + cuối tháng
if len(D) and D[-1] in me and D[-1] > BD and (D[-1] + pd.offsets.BDay(1)).month != D[-1].month: QD.append(D[-1])   # phiên cuối tháng là hôm nay (sửa 08/12: chỉ khi ngày làm việc kế tiếp sang tháng mới)
QD = sorted(set(QD))
def cuoi(t): nh = B['NH'][D.get_loc(t)] or {}; return {n for n, g in nh.items() if g == 'cuối'}
def xoay(t):
    r = B['S'].loc[t].dropna().sort_values(ascending=False); n3 = len(r) // 3; out = []
    for ng in r.index[:n3]:
        ms = [m for m in NGANH[ng] if m in C and NY.at[t, m] and V20.at[t, m] >= 5e5 and not np.isnan(RS.at[t, m])]
        out += sorted(ms, key=lambda m: -RS.at[t, m])[:2]
    return out
def f6_chon(t, tran):
    ms = [m for m in B['MEM'].columns if B['MEM'].at[t, m]]
    F = f6.nhan_to(t, ms, C, GOC, CB); return f6.chon(F, cuoi(t), MA_NGANH, 10, tran)
DM = []; 
for t in QD:
    DM += [dict(so='Xoay ngành', ngay=t, ma=m) for m in xoay(t)]
    a, s = f6_chon(t, 3); DM += [dict(so='F6-T', ngay=t, ma=m, diem=round(s[m], 3)) for m in a]
    b, s = f6_chon(t, None); DM += [dict(so='F6-L', ngay=t, ma=m, diem=round(s[m], 3)) for m in b]
DM = pd.DataFrame(DM)
t1 = (vni.close > vni.ma50).shift(1).fillna(False)   # tầng 1 phiên trước
def mo_phong(so, dung_t1=False):
    if not len(DM) or so not in set(DM.so): return pd.Series(dtype=float)
    val, w_cu, out = 1.0, pd.Series(dtype=float), {}
    ngay = [d for d in D if d >= QD[0]]
    for k, t in enumerate(QD):
        t2 = QD[k + 1] if k + 1 < len(QD) else D[-1]
        ten = list(DM[(DM.so == so) & (DM.ngay == t)].ma)
        w = pd.Series(1 / len(ten), index=ten) if ten else pd.Series(dtype=float)
        u = w.index.union(w_cu.index); d = w.reindex(u, fill_value=0) - w_cu.reindex(u, fill_value=0)
        val *= 1 - PHI_MUA * d.clip(lower=0).sum() - PHI_BAN * (-d.clip(upper=0)).sum(); out[t] = val
        seg = [x for x in ngay if t < x <= t2]
        cur = w.copy(); nam = True
        for x in seg:
            dang = (not dung_t1) or bool(t1[x])
            if dang != nam: val *= 1 - (PHI_MUA if dang else PHI_BAN) * cur.sum(); nam = dang
            if dang and len(cur):
                rr = R.loc[x, cur.index].fillna(0); val *= 1 + (cur * rr).sum(); cur = cur * (1 + rr) / (1 + (cur * rr).sum())
            out[x] = val
        w_cu = cur if nam else pd.Series(dtype=float)
    return pd.Series(out)
NAV['Xoay ngành'] = mo_phong('Xoay ngành'); NAV['F6-T'] = mo_phong('F6-T', dung_t1=True); NAV['F6-L'] = mo_phong('F6-L')
v30 = B['chuan']['Chỉ số VN30']; NAV['Chỉ số VN30'] = v30[v30.index >= BD]
# ---------- ghi kết quả ----------
nav = pd.DataFrame({k: s / s[s.index >= BD].iloc[0] for k, s in NAV.items() if len(s) and len(s[pd.DatetimeIndex(s.index) >= BD])})
nav = nav[pd.DatetimeIndex(nav.index) >= BD] if len(nav) else nav; nav.round(4).to_csv(os.path.join(OUT, 'nav.csv'), date_format='%Y-%m-%d')
if len(LENH): LENH.to_csv(os.path.join(OUT, 'lenh.csv'), index=False, date_format='%Y-%m-%d')
DM.to_csv(os.path.join(OUT, 'danh_muc.csv'), index=False, date_format='%Y-%m-%d')
# tín hiệu SOS hôm nay và lý do loại (sổ A)
i = len(D) - 1; tin = []
from he_thong import loc
import he_thong
cfgA = he_thong.MoPhong(B, ro='tat_ca').cfg
for m in B['ALL']:
    x = B['X'][m]
    if x['sos'][i] and not np.isnan(x['close'][i]):
        o, ly = loc(x, m, i, i, cfgA, vni.close.values, vni.ma50.values, B['NH'][i], bool(B['TG'].bat.fillna(False).iloc[i]),
                    {k: B['K'][k].values[i] for k in B['K']}, B.get('DTN'))
        tin.append('%s %s' % (m, 'ĐẠT phễu A' if o else ly))
K = B['K'].iloc[-1]; tg = B['TG'].iloc[-1]
tt = dict(ngay=str(t_cuoi.date()), vni=round(float(vni.close.iloc[-1]), 2), ma50=round(float(vni.ma50.iloc[-1]), 1),
          tang1=bool(vni.close.iloc[-1] > vni.ma50.iloc[-1]), the_gioi=bool(tg.bat), dxy13=round(float(tg.dx13) * 100, 1), eem13=round(float(tg.ee13) * 100, 1),
          kn5_ty=None if pd.isna(K.ro_nn5) else round(float(K.ro_nn5)), sos=tin,
          nav={k: round(float(v) * 100 - 100, 2) for k, v in nav.iloc[-1].items()} if len(nav) else {},
          lenh_mo=[] if not len(LENH) else [f"{r.so} {r.ma} {r.vao.date()}" for r in LENH[LENH.ly_do == 'còn giữ cuối kỳ'].itertuples()] if 'ly_do' in LENH else [],
          lenh_moi_hom_nay=[] if not len(LENH) else [f"{r.so} {r.ma}" for r in LENH[LENH.vao == t_cuoi].itertuples()],
          danh_muc={so: list(DM[(DM.so == so) & (DM.ngay == DM[DM.so == so].ngay.max())].ma) for so in DM.so.unique()} if len(DM) else {},
          f6t_dang_nam=bool(t1.iloc[-1]), bong=BONG)
json.dump(tt, open(os.path.join(OUT, 'tom_tat.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(tt, ensure_ascii=False))
