"""Nạp, làm sạch dữ liệu Investing.com cho kiểm tra toàn quy trình VN30 (02/12/2026)."""
import glob, os, re
import numpy as np, pandas as pd

CUT = pd.Timestamp('2026-11-25')   # phiên cuối dùng chung (bỏ 26/11 lỗi và phiên tải trong giờ)

VN30 = 'ACB BID BSR CTG FPT GAS GVR HDB HPG LPB MBB MCH MSN MWG SAB SHB SSB SSI STB TCB TCX VCB VHM VIB VIC VJC VNM VPB VPL VRE'.split()

NGANH = {
    'Ngân hàng': ['BID', 'VPB', 'VIB', 'VCB', 'CTG', 'STB', 'ACB', 'HDB', 'LPB', 'MBB', 'SHB', 'SSB', 'TCB', 'EIB', 'TPB', 'PVF'],
    'Chứng khoán': ['SSI', 'VND', 'VCI', 'HCM', 'CTS', 'TCX'],
    'Bất động sản': ['DIG', 'DXG', 'KDH', 'PDR', 'NLG', 'VIC', 'VHM', 'VRE', 'VPL',
                     'FLC', 'HAG', 'IJC', 'NTL', 'NVL', 'OGC', 'QCG', 'SJS', 'TCH'],
    'Xây dựng, vật liệu': ['CII', 'CTD', 'HT1', 'LCG', 'BMP', 'ROS'],
    'Dầu khí': ['GAS', 'BSR', 'PVD', 'PVS', 'PLX', 'PET', 'PGD'],
    'Cảng, vận tải': ['VTO', 'GMD', 'HAH', 'PVT', 'VJC'],
    'Điện': ['NT2', 'PC1', 'REE', 'POW', 'PPC', 'VSH'], 'Thép': ['HPG', 'HSG', 'NKG', 'TLH'],
    'Bán lẻ': ['MWG', 'PNJ', 'FRT', 'DGW'], 'Hóa chất, phân bón': ['DGC', 'DPM', 'DCM', 'CSV'],
    'Thủy sản': ['VHC', 'ANV', 'FMC', 'IDI', 'HVG'], 'Khu công nghiệp': ['KBC', 'IDC', 'SZC', 'ITA', 'GVR', 'BCM'],
    'Phòng thủ': ['VNM', 'MSN', 'SAB', 'KDC', 'MCH'], 'Dệt may': ['TCM', 'MSH', 'STK', 'GIL'], 'Dược': ['DHG', 'IMP'],
    'Săm lốp': ['DRC', 'CSM'], 'Nông nghiệp, mía đường': ['SBT', 'HNG'],
}
MA_NGANH = {m: n for n, ds in NGANH.items() for m in ds}

# Giai đoạn sàn: (từ ngày, sàn). Trước mốc đầu tiên = sàn ghi ở 'truoc'.
SAN = {
    # UPCoM -> HOSE
    'GVR': [('2020-03-17', 'HOSE')], 'LPB': [('2020-11-09', 'HOSE')], 'MCH': [('2025-12-25', 'HOSE')],
    'BSR': [('2025-01-17', 'HOSE')], 'NT2': [('2015-01-05', 'HOSE')], 'POW': [('2019-01-14', 'HOSE')],
    'MSH': [('2020-07-01', 'HOSE')], 'TCI': [('2023-12-05', 'HOSE')], 'VIB': [('2020-10-07', 'HOSE')],
    'DCM': [('2017-03-31', 'HOSE')], 'NLG': [('2015-12-29', 'HOSE')], 'IDC': [('2019-01-11', 'HNX')],
    # HNX -> HOSE
    'ACB': [('2020-12-09', 'HOSE')], 'SHB': [('2021-10-11', 'HOSE')], 'KBC': [('2010-01-01', 'HOSE')],
    'CTS': [('2017-06-01', 'HOSE')], 'DGC': [('2020-07-01', 'HOSE')], 'VND': [('2021-09-01', 'HOSE')],
}
TRUOC = {'GVR': 'UPCOM', 'LPB': 'UPCOM', 'MCH': 'UPCOM', 'BSR': 'UPCOM', 'NT2': 'UPCOM', 'POW': 'UPCOM', 'MSH': 'UPCOM',
         'TCI': 'UPCOM', 'VIB': 'UPCOM', 'DCM': 'UPCOM', 'NLG': 'UPCOM', 'IDC': 'UPCOM',
         'ACB': 'HNX', 'SHB': 'HNX', 'KBC': 'HNX', 'CTS': 'HNX', 'DGC': 'HNX', 'VND': 'HNX', 'PVS': 'HNX'}
BO_DAU = {'VHM': '2018-05-23', 'VPL': '2025-05-13'}   # phiên lỗi đầu file


def _num(s):
    s = str(s).strip().replace(',', '')
    if s in ('', '-', 'nan'): return np.nan
    m = {'K': 1e3, 'M': 1e6, 'B': 1e9}
    return float(s[:-1]) * m[s[-1]] if s[-1] in m else float(s.rstrip('%'))


def nap(f):
    x = pd.read_csv(f, dtype=str, encoding='utf-8-sig').iloc[:, :6]
    x.columns = ['date', 'close', 'open', 'high', 'low', 'kl']
    x['date'] = pd.to_datetime(x.date, format='%d/%m/%Y')
    for c in x.columns[1:]: x[c] = x[c].map(_num)
    return x.sort_values('date').drop_duplicates('date', keep='last').reset_index(drop=True)


def san_theo_ngay(ma, dates):
    d = pd.DatetimeIndex(dates); s = np.array([TRUOC.get(ma, 'HOSE')] * len(d), dtype=object)
    for tu, ten in SAN.get(ma, []): s[d >= pd.Timestamp(tu)] = ten
    return s


def bien_do(san, dates):
    d = pd.DatetimeIndex(dates); moi = d >= pd.Timestamp('2013-01-15')
    b = np.where(san == 'HOSE', np.where(moi, 0.07, 0.05), np.where(san == 'HNX', np.where(moi, 0.10, 0.07), np.where(moi, 0.15, 0.10)))
    return b


def lam_sach(x, ma):
    x = x[x.date <= CUT].copy()
    if ma in BO_DAU: x = x[x.date >= pd.Timestamp(BO_DAU[ma])]
    x = x.reset_index(drop=True)
    for c in ['open', 'high', 'low']: x[c] = x[c].fillna(x.close)
    x['high'] = x[['open', 'close', 'high']].max(axis=1); x['low'] = x[['open', 'close', 'low']].min(axis=1)
    x['san'] = san_theo_ngay(ma, x.date); x['bien'] = bien_do(x.san.values, x.date)
    r = x.close.pct_change(); so = 0
    for i in x.index[(r.abs() > x.bien + 0.0005)]:
        if i == 0: continue
        b = x.bien[i]; R = (x.high[i] / (1 + b) + x.low[i] / (1 - b)) / 2; f = R / x.close[i - 1]
        x.loc[:i - 1, ['open', 'high', 'low', 'close']] *= f; x.loc[:i - 1, 'kl'] /= f; so += 1
    x['niem_yet'] = x.san != 'UPCOM'
    return x, so


def ten_ma(f):
    b = os.path.basename(f)[:-4]; b = re.sub(r'\s*\(\d+\)$', '', b)
    return b.split('s#U1eed ')[-1].strip()


NGUON_CAFEF = ('IJC', 'PVF', 'QCG', 'ROS', 'SBT')   # không có file Investing: dùng giá gốc CafeF
NGUON_C68 = ('HVG',)   # cophieu68: chỉ HVG đến hết 2018. FLC trên cophieu68 hỏng (giá về 0), HNG có dòng lặp: không dùng
DOI_NGUON = []                   # đã hủy niêm yết HOSE: cophieu68 (nếu có file)


def nap_cafef(ma, f='/home/claude/cafef/cafef_vn30_khoplenh_khoingoai.csv.gz'):
    global _CF
    if '_CF' not in globals():
        _CF = pd.read_csv(f, usecols=['ma', 'ngay', 'dong', 'mo', 'cao', 'thap', 'kl_khop'])
        _CF['ngay'] = pd.to_datetime(_CF.ngay, format='%d/%m/%Y')
    x = _CF[(_CF.ma == ma) & _CF.dong.notna() & (_CF.dong > 0)]
    x = x.rename(columns={'ngay': 'date', 'dong': 'close', 'mo': 'open', 'cao': 'high', 'thap': 'low', 'kl_khop': 'kl'})
    return x[['date', 'close', 'open', 'high', 'low', 'kl']].sort_values('date').drop_duplicates('date').reset_index(drop=True)


def nap_c68(ma, f='/home/claude/c68/cophieu68_hvg_flc_hng.txt.gz'):
    if not os.path.exists(f): return None
    x = pd.read_csv(f, sep='|', skiprows=1, header=None, dtype=str,
                    names=['ma', 'date', 'close', 'kl', 'open', 'high', 'low', 'nn_mua', 'nn_ban', 'nn_gt'])
    x = x[x.ma == ma].copy()
    x['date'] = pd.to_datetime(x.date, format='%d/%m/%Y')
    for c in ['close', 'kl', 'open', 'high', 'low']: x[c] = pd.to_numeric(x[c].str.replace(',', ''), errors='coerce')
    x = x[x.close > 0].copy(); x['kl'] = x.kl.astype(float)
    return x[['date', 'close', 'open', 'high', 'low', 'kl']].sort_values('date').drop_duplicates('date').reset_index(drop=True)


def nap_tat_ca(thu_muc=('raw1', 'raw2', 'raw3')):
    files = {}
    for t in thu_muc:
        for f in glob.glob(os.path.join('/home/claude', t, '*', '*.csv')):
            m = ten_ma(f)
            if m != 'VN Index' and not re.fullmatch(r'[A-Z0-9]{3}', m): continue
            n = sum(1 for _ in open(f, encoding='utf-8-sig'))
            if m not in files or n > files[m][1]: files[m] = (f, n)
    vni = nap(files.pop('VN Index')[0]); vni = vni[vni.date <= CUT].set_index('date')
    ds, ghi = {}, {}
    for m, (f, _) in files.items():
        x, so = lam_sach(nap(f), m); ds[m] = x; ghi[m] = so
    for m in NGUON_CAFEF:
        x = nap_cafef(m)
        if len(x): ds[m], ghi[m] = lam_sach(x, m)
    # mã có file Investing bắt đầu muộn hơn CafeF trên 60 ngày: dùng cả chuỗi giá gốc CafeF
    DOI_NGUON.clear()
    for m in list(ds):
        if m == 'VPL': continue   # VPL 2008–2012 trên CafeF là Vinpearl cũ, khác công ty
        x = nap_cafef(m)
        if len(x) and x.date.min() < ds[m].date.min() - pd.Timedelta(days=60) and x.date.max() >= ds[m].date.max() - pd.Timedelta(days=10):
            ds[m], ghi[m] = lam_sach(x, m); DOI_NGUON.append(m)
    for m in NGUON_C68:
        x = nap_c68(m)
        if x is None or not len(x): continue
        x = x[x.date < '2019-01-01'].reset_index(drop=True)
        cu = ds.get(m)
        if cu is None or len(x) > len(cu): ds[m], ghi[m] = lam_sach(x, m)
    return ds, vni, ghi


def nap_kho(kho):
    """Đọc kho kiểm thử tiến: trả ds (đã làm sạch lại), vni (close), ghi."""
    global CUT
    g = pd.read_csv(os.path.join(kho, 'gia.csv.gz'), parse_dates=['ngay'])
    g = g.sort_values(['ma', 'ngay']).drop_duplicates(['ma', 'ngay'], keep='last')
    cs = pd.read_csv(os.path.join(kho, 'chi_so.csv.gz'), parse_dates=['ngay']).drop_duplicates(['ma', 'ngay'], keep='last')
    vni = cs[cs.ma == 'VNINDEX'].set_index('ngay').sort_index()[['dong']].rename(columns={'dong': 'close'})
    vni.index.name = 'date'
    CUT = vni.index.max()
    ds, ghi = {}, {}
    for m, x in g.groupby('ma'):
        x = x.rename(columns={'ngay': 'date', 'mo': 'open', 'cao': 'high', 'thap': 'low', 'dong': 'close'})[['date', 'open', 'high', 'low', 'close', 'kl']]
        x['kl'] = x.kl.astype(float)
        ds[m], ghi[m] = lam_sach(x.reset_index(drop=True), m)
    return ds, vni, ghi
