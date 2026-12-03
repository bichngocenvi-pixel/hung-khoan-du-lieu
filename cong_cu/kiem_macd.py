"""Kiểm MACD(12,26,9) trên rổ VN30 theo kỳ (tiêu chí chốt trước khi chạy, 03/12/2026):
M1: phiên SOS khi histogram MACD > 0 tốt hơn khi <= 0 (lợi suất 22 phiên).
M2: phiên MACD cắt lên đường tín hiệu tốt hơn mọi phiên (mã trong rổ, qua tầng 0).
M3: phiên SOS khi MACD > 0 (trên trục) tốt hơn khi <= 0.
Đạt: chênh lệch > 0 với t >= 2 (t tính trên trung bình theo tháng) ở cả 2012–2020 và 2021–2026."""
import pickle, numpy as np, pandas as pd
B = pickle.load(open('B2.pkl', 'rb')); ngay = B['ngay']; MEM = B['MEM']
rows = []
for m in MEM.columns:
    if m not in B['X']: continue
    X = B['X'][m].reindex(ngay); c = X['close']
    e12 = c.ewm(span=12, adjust=False).mean(); e26 = c.ewm(span=26, adjust=False).mean()
    macd = e12 - e26; sig = macd.ewm(span=9, adjust=False).mean(); h = macd - sig
    r22 = c.shift(-22) / c - 1
    ok = MEM[m].reindex(ngay).fillna(False).astype(bool) & (X['v20_goc'] >= 5e5) & c.notna() & r22.notna()
    sos = X['sos'].fillna(False).astype(bool)
    cat = (h > 0) & (h.shift(1) <= 0)
    d = pd.DataFrame(dict(ma=m, r22=r22, sos=sos, hist_duong=h > 0, macd_duong=macd > 0, cat_len=cat))[ok]
    rows.append(d)
D = pd.concat(rows).sort_index(); D['thang'] = D.index.to_period('M')
def chenh(a, b):
    ma = a.groupby('thang').r22.mean(); mb = b.groupby('thang').r22.mean()
    x = (ma - mb).dropna(); return a.r22.mean(), b.r22.mean(), len(a), x.mean() / x.std() * np.sqrt(len(x))
for g, (a, b) in {'2012–2020': ('2012-02-06', '2020-12-31'), '2021–2026': ('2021-01-01', '2026-11-25')}.items():
    S = D.loc[a:b]; s = S[S.sos]
    print(g, 'M1 SOS hist>0 / <=0: %.4f %.4f n=%d t=%.2f' % chenh(s[s.hist_duong], s[~s.hist_duong]))
    print(g, 'M2 cắt lên / mọi phiên: %.4f %.4f n=%d t=%.2f' % chenh(S[S.cat_len], S))
    print(g, 'M3 SOS MACD>0 / <=0: %.4f %.4f n=%d t=%.2f' % chenh(s[s.macd_duong], s[~s.macd_duong]))
