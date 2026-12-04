"""Bộ lọc sổ Thủ công: thanh khoản 20 phiên >= 10 tỷ/ngày, đóng cửa > MA50 đang dốc lên, RS 63 phiên so VN-Index > 1.
In bảng mã đạt, sắp theo RS. Dùng: python3 loc_thu_cong.py"""
import os, pandas as pd
d0 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kho')
g = pd.read_csv(os.path.join(d0, 'gia.csv.gz'), parse_dates=['ngay']); c = pd.read_csv(os.path.join(d0, 'chi_so.csv.gz'), parse_dates=['ngay'])
g = g[g.ngay >= '2025-06-01'].copy()
for k in 'mo cao thap dong'.split(): g.loc[g[k] < 1000, k] *= 1000   # 10 mã đổi đơn vị 20/11/2026
vn = c[c.ma == 'VNINDEX'].set_index('ngay').dong; last = g.ngay.max(); rows = []
for m, d in g.groupby('ma'):
    d = d.sort_values('ngay').set_index('ngay')
    if len(d) < 130 or d.index[-1] != last: continue
    cl = d.dong; ma50 = cl.rolling(50).mean(); ma20 = cl.rolling(20).mean(); tv = (cl * d.kl).rolling(20).mean() / 1e9
    v = vn.reindex(cl.index).ffill(); rs = (cl / cl.shift(63)) / (v / v.shift(63))
    ml = cl.ewm(span=12).mean() - cl.ewm(span=26).mean(); h = ml - ml.ewm(span=9).mean()
    dl = cl.diff(); rsi = 100 - 100 / (1 + dl.clip(lower=0).ewm(alpha=1/14).mean() / (-dl.clip(upper=0)).ewm(alpha=1/14).mean())
    rows.append(dict(ma=m, dong=cl.iloc[-1]/1000, ma20=ma20.iloc[-1]/1000, ma50=ma50.iloc[-1]/1000, slope=ma50.iloc[-1]/ma50.iloc[-6]-1, tv=tv.iloc[-1], rs=rs.iloc[-1], macd_h=h.iloc[-1], rsi=rsi.iloc[-1],
                     cach_dinh=cl.iloc[-1]/d.cao.rolling(120).max().iloc[-1]-1, vol=d.kl.iloc[-1]/d.kl.rolling(20).mean().iloc[-1], day20=d.thap.iloc[-20:].min()/1000))
r = pd.DataFrame(rows); f = r[(r.tv >= 10) & (r.dong > r.ma50) & (r.slope > 0) & (r.rs > 1)].sort_values('rs', ascending=False)
pd.set_option('display.width', 200); print(last.date()); print(f.round(3).to_string(index=False))
