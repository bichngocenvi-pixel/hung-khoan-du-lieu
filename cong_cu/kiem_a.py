"""(a) Sharpe, Sortino và chuẩn cùng mức rủi ro cho track đầu cơ trên rổ VN30 theo kỳ, 06/02/2012 – 25/11/2026.

Lãi suất phi rủi ro: lãi suất tiền gửi Việt Nam theo năm (World Bank/IMF IFS qua indexmundi, 2012–2021;
Trading Economics 2022–2023; theglobaleconomy (NHNN, kỳ hạn 1 năm) 2024–2025; 2026 lấy bằng 2025).
"""
import pickle, numpy as np, pandas as pd
from he_thong import *

LS = {2012: 10.50, 2013: 7.14, 2014: 5.76, 2015: 4.75, 2016: 5.04, 2017: 4.81, 2018: 4.74, 2019: 4.98, 2020: 4.12,
      2021: 3.38, 2022: 3.82, 2023: 4.78, 2024: 4.75, 2025: 4.95, 2026: 4.95}
GD = {'2012–2020': ('2012-02-06', '2020-12-31'), '2021–2026': ('2021-01-01', '2026-11-25'), '2012–2026': ('2012-02-06', '2026-11-25')}


def rf_ngay(idx):
    return pd.Series([LS[d.year] / 100 for d in idx], index=idx) / 252


def thuoc_do(r, rf):
    """r: lợi suất ngày. Sharpe, Sortino năm hóa trên lợi suất vượt lãi tiền gửi."""
    x = (r - rf).dropna(); dn = np.minimum(x, 0)
    eq = (1 + r.fillna(0)).cumprod()
    y = (r.index[-1] - r.index[0]).days / 365.25
    return dict(cagr=eq.iloc[-1] ** (1 / y) - 1, dd=(eq / eq.cummax() - 1).min(), vol=r.std() * np.sqrt(252),
                sharpe=x.mean() / x.std() * np.sqrt(252), sortino=x.mean() / np.sqrt((dn ** 2).mean()) * np.sqrt(252))


if __name__ == '__main__':
    B = pickle.load(open('B2.pkl', 'rb'))
    R0 = dict(cau_truc_nen=False, thoat_ut=False)
    BT = [('A (văn bản hiện tại)', {}), ('R', R0), ('R + thế giới cấm', dict(the_gioi='cam', **R0)),
          ('R + khối ngoại rổ 5 phiên', dict(kn='ro5', **R0)), ('R + thế giới cấm + khối ngoại rổ 5 phiên', dict(the_gioi='cam', kn='ro5', **R0))]
    rows, RET = [], {}
    for ten, kw in BT:
        eq, ex, L = chay(B, **kw)
        r0 = eq.pct_change()
        rf = rf_ngay(eq.index)
        r_tg = r0 + (1 - ex.shift(1)) * rf  # tiền nhàn rỗi gửi ngân hàng
        RET[ten] = (r0, r_tg, ex)
        for g, (a, b) in GD.items():
            s = slice(a, b)
            rows.append(dict(ban=ten, gd=g, tien_nhan_roi='0%', dau_tu=ex.loc[s].mean(), **thuoc_do(r0.loc[s], rf.loc[s])))
            rows.append(dict(ban=ten, gd=g, tien_nhan_roi='gửi NH', dau_tu=ex.loc[s].mean(), **thuoc_do(r_tg.loc[s], rf.loc[s])))
    v30 = B['v30']; rv = v30.pct_change().loc['2012-02-06':]; rf = rf_ngay(rv.index)
    ex_R = RET['R'][2].reindex(rv.index)
    chuan = {'Chỉ số VN30 mua giữ': rv, '15% VN30 + 85% tiền gửi (cân lại hằng ngày)': 0.15 * rv + 0.85 * rf}
    for g, (a, b) in GD.items():
        s = slice(a, b); w = ex_R.loc[s].mean()
        chuan_g = dict(chuan); chuan_g['VN30 theo tỷ trọng bình quân của R + tiền gửi (%.0f%%)' % (w * 100)] = w * rv + (1 - w) * rf
        chuan_g['VN30 cùng tỷ trọng từng ngày với R + tiền gửi'] = ex_R.shift(1).fillna(0) * rv + (1 - ex_R.shift(1).fillna(0)) * rf
        for ten, r in chuan_g.items():
            rows.append(dict(ban='Chuẩn: ' + ten, gd=g, tien_nhan_roi='', dau_tu=np.nan, **thuoc_do(r.loc[s], rf.loc[s])))
    T = pd.DataFrame(rows); T.to_csv('ket_qua_a.csv', index=False)
    pickle.dump(RET, open('ret_a.pkl', 'wb'))
    pd.set_option('display.width', 250); pd.set_option('display.max_rows', 200)
    print(T.round(3).to_string())
