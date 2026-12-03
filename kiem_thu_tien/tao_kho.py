"""Tạo kho dữ liệu ban đầu cho kiểm thử tiến (chạy một lần, 03/12/2026, từ dữ liệu đã làm sạch trong phiên làm việc).
Kho: gia.csv.gz (giá đã làm sạch, đồng), gia_goc.csv.gz (giá đóng cửa gốc CafeF, nghìn đồng, để tính vốn hóa cho F6),
chi_so.csv.gz (VNINDEX, VN30), the_gioi.csv (DXY, EEM theo tuần, Investing), kn_ro.csv (khối ngoại ròng rổ VN30 theo kỳ, tỷ đồng)."""
import sys, pickle, numpy as np, pandas as pd
sys.path.insert(0, '/home/claude/scripts')
import du_lieu, he_thong
K = '/home/claude/hung-khoan-du-lieu/kiem_thu_tien/kho/'
ds, vni, ghi = du_lieu.nap_tat_ca()
g = pd.concat([x.assign(ma=m)[['ma', 'date', 'open', 'high', 'low', 'close', 'kl']] for m, x in ds.items() if m not in ('EEM', 'FLC')])
g = g.rename(columns={'date': 'ngay', 'open': 'mo', 'high': 'cao', 'low': 'thap', 'close': 'dong'})
for c in ['mo', 'cao', 'thap', 'dong']: g[c] = g[c].round(1)
g['kl'] = g.kl.round(0).astype('Int64'); g.to_csv(K + 'gia.csv.gz', index=False, date_format='%Y-%m-%d')
c = pd.read_csv('/home/claude/cafef/cafef_vn30_khoplenh_khoingoai.csv.gz', usecols=['ma', 'ngay', 'dong'])
c['ngay'] = pd.to_datetime(c.ngay, format='%d/%m/%Y'); c = c.dropna().drop_duplicates(['ma', 'ngay']).rename(columns={'dong': 'dong_goc'})
c.sort_values(['ma', 'ngay']).to_csv(K + 'gia_goc.csv.gz', index=False, date_format='%Y-%m-%d')
B = pickle.load(open('/home/claude/B3.pkl', 'rb'))
v30 = B['chuan']['Chỉ số VN30'] * 1  # chỉ số đã chuẩn hóa: lấy lại mức gốc
f = pd.read_csv('/home/claude/c68/vn30index_cafef.csv.gz', skiprows=1, header=None, names=['ngay', 'mo', 'cao', 'thap', 'dong', 'kl', 'gt', 'kltt', 'gttt'])
f['ngay'] = pd.to_datetime(f.ngay, format='%d/%m/%Y'); f = f.drop_duplicates('ngay').set_index('ngay').sort_index().dong
r = f.pct_change(); f = f.mask((r.abs() > 0.07) & (r.shift(-1).abs() > 0.07)).dropna()
cs = pd.concat([pd.DataFrame({'ma': 'VNINDEX', 'ngay': vni.index, 'dong': vni.close.values}),
                pd.DataFrame({'ma': 'VN30', 'ngay': f.index, 'dong': f.values})])
cs.to_csv(K + 'chi_so.csv.gz', index=False, date_format='%Y-%m-%d')
import glob
gg = lambda k: [x for x in glob.glob('/home/claude/raw3/*/*.csv') if k in x][0]
w = pd.DataFrame({'dxy': he_thong.doc_tuan(gg('#U0110#U00f4 la')), 'eem': he_thong.doc_tuan(gg('EEM'))}).dropna()
w.index.name = 'tuan'; w.to_csv(K + 'the_gioi.csv', date_format='%Y-%m-%d')
k = B['K'].ro_nn.shift(-1).dropna().round(1)  # B['K'] đã trễ 1 phiên: trả về đúng ngày
k.index.name = 'ngay'; k.rename('ro_nn').to_csv(K + 'kn_ro.csv', date_format='%Y-%m-%d')
import shutil; shutil.copy('/home/claude/vn30ls/vn30_thanh_phan_tung_ky.csv', K + 'vn30_thanh_phan_tung_ky.csv')
print(len(g), g.ma.nunique(), g.ngay.max(), len(c), len(cs), len(w), w.index.max(), len(k), k.index.max())
