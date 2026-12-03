"""In đoạn JS sẵn để dán vào Chrome: lấy các phiên sau phiên cuối trong kho đến hôm nay."""
import os, sys, pandas as pd
DIR = os.path.dirname(os.path.abspath(__file__)); kho = os.path.join(DIR, 'kho')
cs = pd.read_csv(os.path.join(kho, 'chi_so.csv.gz'), parse_dates=['ngay'])
cuoi = cs[cs.ma == 'VNINDEX'].ngay.max()
tu = cuoi + pd.Timedelta(days=1); den = pd.Timestamp.now(tz='Asia/Ho_Chi_Minh').tz_localize(None).normalize()
ls = pd.read_csv(os.path.join(kho, 'vn30_thanh_phan_tung_ky.csv')); ls['d'] = pd.to_datetime(ls.hieu_luc.str.split('~').str[0], format='mixed')
ro = ls.sort_values('d').ro_30_ma.iloc[-1]
ma = open(os.path.join(DIR, 'ma.txt')).read().strip()
js = open(os.path.join(DIR, 'lay_du_lieu.js')).read()
js = js.replace('__TU__', tu.strftime('%m/%d/%Y')).replace('__DEN__', den.strftime('%m/%d/%Y')).replace('__MA__', ma).replace('__RO__', ro)
open('/tmp/lay.js', 'w').write(js)
print('Phiên cuối trong kho:', cuoi.date(), '| cần lấy từ', tu.date(), 'đến', den.date(), '| JS ở /tmp/lay.js')
