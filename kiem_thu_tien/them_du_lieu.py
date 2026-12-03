"""Thêm dữ liệu mới (văn bản do lay_du_lieu.js trả về) vào kho.
Dùng: python3 them_du_lieu.py <file_van_ban> [kho]
Dòng P|ma|dd/mm/yyyy|mo|cao|thap|dong|kl (giá nghìn đồng, gốc); K|dd/mm/yyyy|ty; T|yyyy-mm-dd|dxy|eem (tuần)."""
import sys, os, pandas as pd
f = sys.argv[1]; kho = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), 'kho')
P, Kn, T = [], [], []
for l in open(f, encoding='utf-8').read().splitlines():
    a = l.strip().split('|')
    if a[0] == 'P' and len(a) == 9: a = a[:7] + a[8:]          # bản cũ có thêm giá điều chỉnh
    if a[0] == 'P' and len(a) == 8 and a[6] not in ('', 'null', 'None'): P.append(a[1:])
    elif a[0] == 'K' and len(a) == 3: Kn.append(a[1:])
    elif a[0] == 'T' and len(a) == 4: T.append(a[1:])
def gop(ten, moi, khoa, parse=['ngay']):
    p = os.path.join(kho, ten)
    cu = pd.read_csv(p, parse_dates=parse)
    x = pd.concat([cu, moi]).drop_duplicates(khoa, keep='last').sort_values(khoa)
    x.to_csv(p, index=False, date_format='%Y-%m-%d'); return len(x) - len(cu)
if P:
    p = pd.DataFrame(P, columns='ma ngay mo cao thap dong kl'.split())
    p['ngay'] = pd.to_datetime(p.ngay, format='%d/%m/%Y')
    for c in 'mo cao thap dong kl'.split(): p[c] = pd.to_numeric(p[c], errors='coerce')
    cs = p[p.ma.isin(['VNINDEX', 'VN30INDEX'])].copy(); cs['ma'] = cs.ma.replace({'VN30INDEX': 'VN30'})
    gp = p[~p.ma.isin(['VNINDEX', 'VN30INDEX'])].copy()
    for c in ['mo', 'cao', 'thap', 'dong']: gp[c] = (gp[c] * 1000).round(1)
    gp['kl'] = gp.kl.round(0).astype('Int64')
    print('giá: thêm', gop('gia.csv.gz', gp[['ma', 'ngay', 'mo', 'cao', 'thap', 'dong', 'kl']], ['ma', 'ngay']), 'dòng')
    gg = p[~p.ma.isin(['VNINDEX', 'VN30INDEX'])][['ma', 'ngay', 'dong']].rename(columns={'dong': 'dong_goc'})
    print('giá gốc: thêm', gop('gia_goc.csv.gz', gg, ['ma', 'ngay']))
    print('chỉ số: thêm', gop('chi_so.csv.gz', cs[['ma', 'ngay', 'dong']], ['ma', 'ngay']), '; phiên mới nhất', p.ngay.max().date())
if Kn:
    k = pd.DataFrame(Kn, columns=['ngay', 'ro_nn']); k['ngay'] = pd.to_datetime(k.ngay, format='%d/%m/%Y'); k['ro_nn'] = k.ro_nn.astype(float)
    print('khối ngoại: thêm', gop('kn_ro.csv', k, ['ngay']))
if T:
    t = pd.DataFrame(T, columns=['tuan', 'dxy', 'eem']); t['tuan'] = pd.to_datetime(t.tuan)
    for c in ['dxy', 'eem']: t[c] = t[c].astype(float)
    print('thế giới: thêm', gop('the_gioi.csv', t, ['tuan'], parse=['tuan']))
