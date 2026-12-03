"""Gộp dữ liệu cho kiểm tra framework trên rổ VN30 theo kỳ (dựng lại 03/12/2026).

Nguồn:
  - Giá 77 mã từng vào VN30, khớp lệnh, khối ngoại: CafeF (cafef_vn30_khoplenh_khoingoai.csv.gz), giá đóng cửa điều chỉnh gia_dc.
    OHLC điều chỉnh = giá gốc × hệ số (gia_dc / dong), hệ số giữ nguyên giữa hai sự kiện quyền.
  - Mã ngoài VN30 dùng để xếp hạng ngành, VN-Index, DXY, EEM: file Investing.com.
  - Chỉ số VN30: CafeF (vn30index_cafef.csv.gz).
  - Thành phần VN30 từng kỳ: phan-tich/2026-12-02-thanh-phan-vn30-2012-2026.md.
Chạy: python3 -I du_lieu.py <thư mục giải nén> <file khớp lệnh CafeF> <file VN30 index> <file cophieu68> <file ra .pkl>
"""
import sys, os, re, glob, pickle
import numpy as np, pandas as pd

CAT = '2026-11-25'  # chốt phiên như các lần kiểm 02/12/2026

RO_DAU = 'STB VIC SSI MSN FPT HAG KDC EIB DPM VNM REE OGC IJC VCB PNJ BVH ITA HPG CTG SJS QCG PVF PVD CII SBT VSH KDH DIG HVG GMD'.split()
KY = [  # (hiệu lực, thêm, loại)
    ('2012-07-23', 'DRC HSG MBB NTL', 'HVG KDH QCG SJS'), ('2013-01-21', 'CSM PGD', 'ITA NTL'),
    ('2013-07-22', 'PET PPC PVT', 'DIG PNJ PVF'), ('2014-01-27', 'ITA', 'SBT'), ('2014-07-28', 'FLC HCM', 'PET PGD'),
    ('2015-01-26', 'HVG KBC', 'CTG EIB'), ('2015-07-27', 'CTG EIB HHS SBT', 'CSM DRC IJC OGC VSH'), ('2016-01-25', 'NT2', ''),
    ('2016-07-25', 'BID GAS HNG MWG', 'EIB HHS HVG PVT'), ('2017-01-23', 'BMP CTD DHG', 'FLC HCM PPC'),
    ('2017-07-24', 'NVL ROS SAB', 'HAG HNG ITA'), ('2018-01-22', 'PLX VJC', 'KBC PVD'), ('2018-07-23', 'PNJ VPB VRE', 'BID BVH NT2'),
    ('2019-02-11', 'EIB HDB TCB VHM', 'BMP HSG KDC PLX'), ('2019-08-05', 'BID BVH', 'CII DHG'), ('2020-02-03', 'PLX POW', 'DPM GMD'),
    ('2020-08-03', 'KDH TCH', 'BVH CTD'), ('2021-02-01', 'BVH PDR TPB', 'EIB ROS SAB'), ('2021-08-02', 'ACB GVR SAB', 'REE SBT TCH'),
    ('2022-08-01', 'VIB', 'PNJ'), ('2023-02-06', 'BCM', 'KDH'), ('2023-08-07', 'SHB SSB', 'NVL PDR'), ('2025-02-03', 'LPB', 'POW'),
    ('2025-08-04', 'DGC', 'BVH'), ('2026-02-02', 'VPL', 'BCM'), ('2026-05-13', 'BSR', 'DGC'), ('2026-08-03', 'MCH TCX', 'PLX TPB'),
]
# Ngành: 15 ngành của bo_loc_ma.py + các mã VN30 cũ, thêm Săm lốp và Nông nghiệp. BVH, FPT, HHS, PVF, OGC: không xếp ngành.
NGANH = {
    'Ngân hàng': 'BID VPB VIB VCB CTG STB ACB HDB LPB MBB SHB SSB TCB EIB TPB', 'Chứng khoán': 'SSI VND VCI HCM CTS TCX',
    'Bất động sản': 'DIG DXG KDH PDR NLG VIC VHM VRE VPL NVL NTL SJS QCG TCH IJC FLC',
    'Xây dựng, vật liệu': 'CII CTD HT1 LCG ROS BMP', 'Dầu khí': 'GAS BSR PVD PVS PLX PET PGD',
    'Cảng, vận tải': 'VTO GMD HAH PVT VJC', 'Điện': 'NT2 PC1 REE POW PPC VSH', 'Thép': 'HPG HSG NKG TLH',
    'Bán lẻ': 'MWG PNJ FRT DGW', 'Hóa chất, phân bón': 'DGC DPM DCM CSV', 'Thủy sản': 'VHC ANV FMC IDI HVG',
    'Khu công nghiệp': 'KBC IDC SZC ITA GVR BCM', 'Phòng thủ (thực phẩm, tiêu dùng)': 'VNM MSN SAB KDC MCH',
    'Dệt may': 'TCM MSH STK GIL', 'Dược': 'DHG IMP', 'Săm lốp': 'DRC CSM', 'Nông nghiệp, mía đường': 'SBT HNG HAG',
}
NGANH = {k: v.split() for k, v in NGANH.items()}
MA_NGANH = {m: n for n, ds in NGANH.items() for m in ds}
HNX = {'PVS', 'IDC', 'VND', 'CTS'}  # có giai đoạn dài trên HNX; dùng biên 10% để không sửa nhầm phiên thật


def _num(s):
    s = str(s).strip().replace(',', '')
    if s in ('', '-', 'nan', 'None'): return np.nan
    m = {'K': 1e3, 'M': 1e6, 'B': 1e9}
    return float(s[:-1]) * m[s[-1]] if s[-1] in m else float(s.rstrip('%'))


def nap_investing(f):
    x = pd.read_csv(f, dtype=str, encoding='utf-8-sig').iloc[:, :7]
    x.columns = ['date', 'close', 'open', 'high', 'low', 'kl', 'pct']
    x['date'] = pd.to_datetime(x.date, format='%d/%m/%Y')
    for c in ['open', 'high', 'low', 'close', 'kl']: x[c] = x[c].map(_num)
    return x[['date', 'open', 'high', 'low', 'close', 'kl']].sort_values('date').drop_duplicates('date', keep='last').reset_index(drop=True)


def bien_do(d, san):
    """Biên độ theo sàn và thời kỳ: HOSE 5% trước 15/01/2013, 7% sau; HNX 7% trước 2013, 10% sau."""
    sau = d >= pd.Timestamp('2013-01-15')
    return np.where(sau, 0.10, 0.07) if san == 'HNX' else np.where(sau, 0.07, 0.05)


def lam_sach_investing(x, san, chi_sua=None):
    """Phiên vượt biên độ: coi là sự kiện quyền chưa điều chỉnh, nhân giá trước đó (như bo_loc_ma.py).
    chi_sua: mảng bool, chỉ xét các phiên này (dùng cho CafeF: đã có hệ số điều chỉnh, chỉ sửa phần sót)."""
    for c in ['open', 'high', 'low']: x[c] = x[c].fillna(x.close)
    x['high'] = x[['open', 'close', 'high']].max(axis=1); x['low'] = x[['open', 'close', 'low']].min(axis=1)
    b = bien_do(x.date, san); r = x.close.pct_change(); n = 0
    vuot = (r.abs() > b + 0.0005).values
    if chi_sua is not None: vuot = vuot & chi_sua
    for i in x.index[vuot]:
        bi = b[i]; R = (x.high[i] / (1 + bi) + x.low[i] / (1 - bi)) / 2; f = R / x.close[i - 1]
        x.loc[:i - 1, ['open', 'high', 'low', 'close']] *= f; x.loc[:i - 1, 'kl'] /= f; n += 1
    return x, n


def nap_cafef(f):
    k = pd.read_csv(f)
    k['date'] = pd.to_datetime(k.ngay, format='%d/%m/%Y')
    k = k.sort_values(['ma', 'date']).drop_duplicates(['ma', 'date'], keep='last')
    out, ghi = {}, []
    for m, x in k.groupby('ma'):
        x = x.reset_index(drop=True)
        x = x[(x.dong > 0) & (x.gia_dc > 0)].reset_index(drop=True)
        if len(x) < 30: continue
        lf = np.log(x.gia_dc.values / x.dong.values)
        # sự kiện quyền: hệ số đổi > 1,5% và giữ ở phiên sau (lọc nhiễu làm tròn gia_dc)
        d1 = np.abs(np.diff(lf, prepend=lf[0])); d2 = np.abs(np.r_[lf[1:], lf[-1]] - np.r_[lf[0], lf[:-1]])
        ev = np.where((d1 > 0.015) & (d2 > 0.015))[0]
        seg = np.zeros(len(x), int)
        for e in ev: seg[e:] += 1
        f = pd.Series(lf).groupby(seg).transform('median').values
        f = np.exp(f - f[-1])  # phiên cuối hệ số 1
        adj = pd.DataFrame({'date': x.date, 'open': x.mo * f, 'high': x.cao * f, 'low': x.thap * f, 'close': x.dong * f,
                            'kl': x.kl_khop / f, 'kl_goc': x.kl_khop, 'nn': x.nn_gt_rong.fillna(0)})
        adj['open'] = adj.open.where(adj.open > 0, adj.close)
        adj['high'] = adj[['open', 'close', 'high']].max(axis=1); adj['low'] = adj[['open', 'close', 'low']].where(adj[['open', 'close', 'low']] > 0).min(axis=1)
        out[m] = adj; ghi.append((m, len(ev)))
    return out, ghi


def thanh_phan(ngay):
    """Ma trận thành viên VN30 theo ngày (bool), rổ trước 06/02/2012 = rỗng."""
    ro = set(RO_DAU); moc = [(pd.Timestamp('2012-02-06'), set(ro))]
    for t, them, loai in KY:
        ro = (ro - set(loai.split())) | set(them.split()); assert len(ro) in (29, 30), (t, len(ro)); moc.append((pd.Timestamp(t), set(ro)))
    tat_ca = sorted(set().union(*[s for _, s in moc]))
    M = pd.DataFrame(False, index=ngay, columns=tat_ca)
    for k, (t, s) in enumerate(moc):
        t1 = moc[k + 1][0] if k + 1 < len(moc) else ngay[-1] + pd.Timedelta(days=1)
        M.loc[(ngay >= t) & (ngay < t1), sorted(s)] = True
    return M


def main(thu_muc, f_cafef, f_vn30, f_cp68, f_out):
    tep = {}
    for f in glob.glob(os.path.join(thu_muc, '**', '*.csv'), recursive=True):
        b = os.path.basename(f); b = re.sub(r'\.csv$', '', b); b = re.sub(r'\s*\(\d+\)$', '', b)
        ten = 'VNINDEX' if b.endswith('VN Index') else ('DXY' if 'la M' in b else b.split()[-1].upper())
        if ten not in tep or os.path.getsize(f) > os.path.getsize(tep[ten]): tep[ten] = f
    vni = nap_investing(tep['VNINDEX']); vni = vni[vni.date <= CAT].set_index('date')
    ngay = vni.index
    P, ghi_cf = nap_cafef(f_cafef)
    nguon = {m: 'CafeF' for m in P}; ghi_inv = {}
    k_nn = pd.read_csv(f_cafef, usecols=['ma', 'ngay', 'nn_gt_rong']); k_nn['date'] = pd.to_datetime(k_nn.ngay, format='%d/%m/%Y')
    # CafeF thiếu giá (chỉ có khối ngoại): ITA, HNG dùng Investing; HVG dùng cophieu68 (trước 2019, sạch)
    for m in ['ITA', 'HNG', 'HVG']:
        P.pop(m, None)
        if m == 'HVG':
            c = pd.read_csv(f_cp68, sep='|', comment='#', header=None, names='ma ngay gia kl mo cao thap nn_mua nn_ban nn_gt'.split())
            c = c[c.ma == m].copy(); c['date'] = pd.to_datetime(c.ngay, format='%d/%m/%Y'); c = c[c.date < '2019-01-01']
            x = pd.DataFrame({'date': c.date, 'open': c.mo, 'high': c.cao, 'low': c.thap, 'close': c.gia, 'kl': c.kl}).sort_values('date').reset_index(drop=True)
            for cc in ['open', 'high', 'low', 'close', 'kl']: x[cc] = pd.to_numeric(x[cc], errors='coerce')
            x, n = lam_sach_investing(x, 'HOSE'); nguon[m] = 'cophieu68'
        else:
            x, n = lam_sach_investing(nap_investing(tep[m]), 'HOSE'); nguon[m] = 'Investing'
        nn = k_nn[k_nn.ma == m].set_index('date').nn_gt_rong
        x['kl_goc'] = x.kl; x['nn'] = x.date.map(nn).fillna(0).values; P[m] = x; ghi_inv[m] = n
    for m in sorted(set(MA_NGANH) - set(P)):
        if m not in tep: continue
        x, n = lam_sach_investing(nap_investing(tep[m]), 'HNX' if m in HNX else 'HOSE')
        x['kl_goc'] = x.kl; x['nn'] = 0.0; P[m] = x; nguon[m] = 'Investing'; ghi_inv[m] = n
    MEM = thanh_phan(ngay)
    for m in [m for m in P if nguon[m] == 'CafeF']:  # phiên vượt biên còn sót sau hệ số CafeF
        x = P[m].copy(); r = x.close.pct_change().abs().values
        trong = x.date.map(MEM[m]).fillna(False).values.astype(bool) if m in MEM else np.zeros(len(x), bool)
        x, n = lam_sach_investing(x, 'HOSE', chi_sua=(r > 0.155) | trong); P[m] = x
        if n: ghi_inv[m + ' (CafeF)'] = n
    for m in list(P):
        x = P[m]; x = x[(x.date <= CAT)].set_index('date').reindex(ngay)
        P[m] = x
    v30 = pd.read_csv(f_vn30, comment='#', header=None, names='ngay,mo,cao,thap,dong,kl_khop,gt_khop,kl_tt,gt_tt'.split(','))
    v30['date'] = pd.to_datetime(v30.ngay, format='%d/%m/%Y'); v30 = v30.sort_values('date').drop_duplicates('date')
    v30 = v30[~v30.date.isin(pd.to_datetime(['2021-02-01', '2025-12-18']))].set_index('date').dong
    tuan = {}
    for k in ['DXY', 'EEM']:
        s = nap_investing(tep[k]).set_index('date').close.resample('W-FRI').last().dropna(); tuan[k] = s
    B = dict(ngay=ngay, vni=vni, P=P, nguon=nguon, MEM=MEM, v30=v30.reindex(ngay).ffill(), tuan=tuan,
             NGANH=NGANH, MA_NGANH=MA_NGANH, ghi=dict(cafef_su_kien=ghi_cf, investing_sua=ghi_inv))
    pickle.dump(B, open(f_out, 'wb'))
    print('phiên', ngay[0].date(), '-', ngay[-1].date(), len(ngay), '| mã', len(P), '| CafeF', sum(v == 'CafeF' for v in nguon.values()))


if __name__ == '__main__':
    main(*sys.argv[1:6])
