"""Tính bảng xác suất cho câu 6 của bộ lọc một mã ("mua xong có tăng ngay không?").

Dựng lại ngày 11/12/2026 vì script gốc (tinh_bang_xac_suat.py trong cong-cu-kiem-2008.zip) không còn.
Định nghĩa chỉ báo, sự kiện, ngành lấy từ bo_loc_ma_rut_gon.py (cùng định nghĩa với project cong-cu/bo_loc_ma.py).

Dữ liệu: kiem_thu_tien/kho (gia.csv.gz đã làm sạch, chi_so.csv.gz, the_gioi.csv), 106 mã.
Chạy:  cd bang_xac_suat && python3 -I tinh_bang_xac_suat.py ../kiem_thu_tien/kho bang_xac_suat_gon.csv

Mỗi dòng của bảng = một ô trạng thái, cộng dồn các ngày-mã:
  ky        A = 2008–2020, B = 2021 trở đi
  tin_hieu  S = SOS hôm nay; S3 = SOS 1–2 phiên trước (còn hạn 3 phiên); SP = spring hôm nay; HT = chạm hỗ trợ hôm nay; 0 = không
  tang3     1 = giá trên MA 30 tuần không dốc xuống và RS 3 tháng so với VN-Index tăng
  vni       1 = VN-Index trên MA50
  kijun     D = dưới hoặc bằng Kijun; G = trên 0–7%; X = trên > 7%
  nganh     DT = dẫn đầu + dòng tiền 2 tuần tăng; D = dẫn đầu; G = giữa; C = cuối; ? = mã ngoài 15 ngành hoặc ngành thiếu dữ liệu
  the_gioi  1 = DXY 13 tuần > +1,8% và EEM 13 tuần ≤ −3% (tuần chỉ biết từ thứ Hai sau đó); 0 = tắt; ? = chưa có số
Kết quả (mua giá đóng cửa ngày trạng thái; chỉ ngày có đủ 22 phiên sau và đạt tầng 0, KL TB20 ≥ 500.000 cp):
  n         số ngày-mã
  s_len7    chạm +7% trước −7% trong 10 phiên (cùng phiên chạm cả hai: tính là −7%)
  s_duong5  đóng cửa sau 5 phiên cao hơn giá mua
  s_ngang   10 phiên không chạm +7% lẫn −7%
  s_lai / s_lo / s_treo   trong 22 phiên: chạm +14% trước / chạm −7% trước (cùng phiên: lỗ) / không chạm
  s_r22     tổng lợi suất 22 phiên (phân số)
  n7, s_p7  số lần chạm +7% trong 22 phiên và tổng số phiên đến lúc chạm (s_p7/n7 = số phiên trung bình)
"""
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bo_loc_ma_rut_gon import chi_bao, su_kien, NGANH, MA_NGANH

KHO = sys.argv[1] if len(sys.argv) > 1 else '../kiem_thu_tien/kho'
RA = sys.argv[2] if len(sys.argv) > 2 else 'bang_xac_suat_gon.csv'
H, H10 = 22, 10

g = pd.read_csv(os.path.join(KHO, 'gia.csv.gz'), parse_dates=['ngay']).sort_values(['ma', 'ngay'])
g = g.rename(columns={'ngay': 'date', 'mo': 'open', 'cao': 'high', 'thap': 'low', 'dong': 'close'})
ds = {m: x.drop(columns='ma').drop_duplicates('date').reset_index(drop=True) for m, x in g.groupby('ma')}
cs = pd.read_csv(os.path.join(KHO, 'chi_so.csv.gz'), parse_dates=['ngay'])
vni = cs[cs.ma == 'VNINDEX'].drop_duplicates('ngay').set_index('ngay').dong.sort_index()
vni_tren = vni > vni.rolling(50).mean()

# thế giới: như kiem_thu_tien/he_thong.lop_the_gioi
w = pd.read_csv(os.path.join(KHO, 'the_gioi.csv'), parse_dates=['tuan']).set_index('tuan').sort_index()
w = w[~w.index.duplicated(keep='last')].dropna()
w['bat'] = (w.dxy / w.dxy.shift(13) - 1 > 0.018) & (w.eem / w.eem.shift(13) - 1 <= -0.03)
w = w[w.dxy.shift(13).notna()]; w.index = w.index + pd.Timedelta(days=7)

# ngành theo ngày: lợi suất 63 phiên của chỉ số tỷ trọng đều, dòng tiền 10 phiên so với 10 phiên trước
R = pd.DataFrame({m: x.set_index('date').close.pct_change() for m, x in ds.items() if m in MA_NGANH})
V = pd.DataFrame({m: x.set_index('date').eval('close * kl') for m, x in ds.items() if m in MA_NGANH})
R = R.sort_index(); V = V.reindex(R.index)
r63, dt = {}, {}
for n_, ms in NGANH.items():
    ms = [m for m in ms if m in R]
    k = R[ms].notna().sum(axis=1)
    sr = R[ms].mean(axis=1).where(k >= 2)
    lvl = (1 + sr.fillna(0)).cumprod().where(sr.notna())
    du = sr.notna().astype(int).rolling(64).sum() == 64
    r63[n_] = (lvl / lvl.shift(63) - 1).where(du)
    v10 = V[ms].sum(axis=1, min_count=1).where(k >= 2).rolling(10, min_periods=8).sum()
    dt[n_] = v10 > v10.shift(10)
r63 = pd.DataFrame(r63); dt = pd.DataFrame(dt)
nv = r63.notna().sum(axis=1); kk = np.maximum(np.floor(nv / 3), 1)
hang = r63.rank(axis=1, ascending=False, method='first')
ma_nganh = pd.DataFrame('?', index=r63.index, columns=r63.columns)
ma_nganh = ma_nganh.mask(hang.le(kk, axis=0), np.where(dt, 'DT', 'D'))
ma_nganh = ma_nganh.mask(hang.gt(kk, axis=0) & hang.le(nv - kk, axis=0), 'G')
ma_nganh = ma_nganh.mask(hang.gt(nv - kk, axis=0), 'C')
ma_nganh = ma_nganh.where(r63.notna(), '?').where(nv >= 6, '?')


def ket_qua_vec(d):
    c = d.close.values; hi = d.high.values; lo = d.low.values; n = len(d); m = n - H
    idx = np.arange(m)[:, None] + np.arange(1, H + 1)[None, :]
    e = c[:m, None]; HH = hi[idx] / e; LL = lo[idx] / e
    def dau(M):  # chỉ số phiên đầu tiên (0-based) thỏa M, H nếu không có
        return np.where(M.any(axis=1), M.argmax(axis=1), H)
    up7 = dau(HH >= 1.07); dn7 = dau(LL <= 0.93); up14 = dau(HH >= 1.14)
    out = pd.DataFrame(index=d.index[:m])
    out['len7'] = (up7 < H10) & (up7 < dn7)
    out['ngang'] = (up7 >= H10) & (dn7 >= H10)
    out['duong5'] = c[5:5 + m] > c[:m]
    out['lo'] = (dn7 < H) & (dn7 <= up14)
    out['lai'] = (up14 < H) & (up14 < dn7)
    out['treo'] = ~(out.lo | out.lai)
    out['r22'] = c[H:H + m] / c[:m] - 1
    out['n7'] = up7 < H
    out['p7'] = np.where(up7 < H, up7 + 1, 0)
    return out


rows = []
for m, x in ds.items():
    d = x.copy()
    if len(d) < 300: continue
    d = chi_bao(d, vni)
    E = su_kien(d)
    sos = set(E.i[E.loai.str.startswith('SOS')]); spr = set(E.i[E.loai == 'spring']); ht = set(E.i[E.loai.str.startswith('chạm hỗ trợ')])
    n = len(d); th = np.full(n, '0', dtype=object)
    for i in range(n):
        if i in sos: th[i] = 'S'
        elif (i - 1) in sos or (i - 2) in sos: th[i] = 'S3'
        elif i in spr: th[i] = 'SP'
        elif i in ht: th[i] = 'HT'
    d['tin_hieu'] = th
    d['tang3_k'] = d.tang3.astype(int).astype(str)
    d['vni_k'] = vni_tren.reindex(d.date).ffill().fillna(False).astype(int).astype(str).values
    d['kijun_k'] = np.where(d.d_kijun <= 0, 'D', np.where(d.d_kijun <= 0.07, 'G', 'X'))
    ng = MA_NGANH.get(m)
    d['nganh_k'] = ma_nganh[ng].reindex(d.date).fillna('?').values if ng else '?'
    j = pd.merge_asof(d[['date']], w[['bat']].reset_index().rename(columns={'tuan': 'date'}), on='date')
    d['tg_k'] = np.where(j.bat.isna(), '?', np.where(j.bat == True, '1', '0'))
    kq = ket_qua_vec(d)
    d = d.loc[kq.index].join(kq)
    d = d[d.tang0 & d.ma30w.notna() & pd.notna(d.rs63) & d.kijun.notna()]
    d['ky'] = np.where(d.date < pd.Timestamp('2021-01-01'), 'A', 'B')
    rows.append(d[['ky', 'tin_hieu', 'tang3_k', 'vni_k', 'kijun_k', 'nganh_k', 'tg_k', 'len7', 'duong5', 'ngang', 'lai', 'lo', 'treo', 'r22', 'n7', 'p7']].assign(ma=m))

D = pd.concat(rows, ignore_index=True)
D.columns = ['ky', 'tin_hieu', 'tang3', 'vni', 'kijun', 'nganh', 'the_gioi', 'len7', 'duong5', 'ngang', 'lai', 'lo', 'treo', 'r22', 'n7', 'p7', 'ma']
khoa = ['ky', 'tin_hieu', 'tang3', 'vni', 'kijun', 'nganh', 'the_gioi']
T = D.groupby(khoa).agg(n=('len7', 'size'), s_len7=('len7', 'sum'), s_duong5=('duong5', 'sum'), s_ngang=('ngang', 'sum'),
                        s_lai=('lai', 'sum'), s_lo=('lo', 'sum'), s_treo=('treo', 'sum'), s_r22=('r22', 'sum'),
                        n7=('n7', 'sum'), s_p7=('p7', 'sum')).reset_index()
T['s_r22'] = T.s_r22.round(3)
T.to_csv(RA, index=False)
tong = T[T.columns[7:]].sum()
print('Bảng: %d ô, %s ngày-mã, %d mã, dữ liệu giá %s – %s' % (len(T), f'{int(tong.n):,}', D.ma.nunique(),
      min(x.date.iloc[0] for x in ds.values()).date(), max(x.date.iloc[-1] for x in ds.values()).date()))
for ky in ['A', 'B', None]:
    s = T if ky is None else T[T.ky == ky]; s = s[s.columns[7:]].sum()
    print('Mốc %s: n %s | chạm +7%% trước −7%% trong 10 phiên %.0f%% | cao hơn sau 5 phiên %.0f%% | chạm cắt lỗ trong 22 phiên %.0f%% | lợi suất 22 phiên %+.1f%%'
          % (ky or 'cả giai đoạn', f'{int(s.n):,}', 100 * s.s_len7 / s.n, 100 * s.s_duong5 / s.n, 100 * s.s_lo / s.n, 100 * s.s_r22 / s.n))
