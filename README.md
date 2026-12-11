# Gói dữ liệu và công cụ kiểm framework chứng khoán (03/12/2026)

Dùng cho project "Đầu tư chứng khoán". Gói này để đưa vào kho GitHub riêng `chung-khoan-du-lieu`, hoặc gửi lại trong chat mới thay cho mười file lẻ.

## Thư mục

- `du_lieu_goc/`: file gốc chị tải về (Investing, CafeF, cophieu68), giữ nguyên tên.
- `cong_cu/`: script.

## Chạy lại (khoảng 15 giây)

```
cd cong_cu
python3 -I du_lieu.py ../du_lieu_goc/giai_nen ../du_lieu_goc/cafef_vn30_khoplenh_khoingoai.csv.gz ../du_lieu_goc/vn30index_cafef.csv.gz ../du_lieu_goc/cophieu68_hvg_flc_hng.txt.gz B.pkl
python3 chay_ar.py              # chỉ báo, sự kiện, ngành -> B2.pkl; chạy bản A và R
python3 kiem_a.py               # Sharpe, Sortino, chuẩn cùng mức rủi ro
python3 kiem_a_ngau_nhien.py    # 30 lần vào lệnh ngẫu nhiên
```

Trước khi chạy, giải nén `Du_lieu_lich_su_2.zip`, `VN30.zip`, `Ma_bo_sung.zip` vào `du_lieu_goc/giai_nen/`.

- `bctc_vndirect_co_chat_luong_rle.txt` (03/12/2026): cờ chất lượng BCTC (A: CFO 4 quý>0, B: nợ vay/vốn chủ≤1,5, C: lãi>0 & bù lãi vay≥2) của 77 mã (47 mã từng ra khỏi VN30 + 30 mã rổ hiện tại), dạng `ngày_hiệu_lực(yymmdd)+ABC`, 1=đạt 0=trượt x=thiếu; hiệu lực = quý+45 ngày (Q4 +90). Mã `*B/*S/*I` là ngân hàng/CK/bảo hiểm (không lọc). Chạy: `python3 chay_loc_bctc.py <file>` trong cong_cu (cần B2.pkl do chay_ar.py sinh).

- `vndirect_bctc_gia_77ma_2026-12-03.csv.gz` (03/12/2026, chị gửi lại sau khi em tải từ VNDirect qua Chrome): dòng `Q` = BCTC quý 77 mã (lợi nhuận mẹ 23000, lợi nhuận 23003, lợi ích CĐ thiểu số 23500, vốn chủ 14000, CĐ không kiểm soát 14240/15000, vốn góp 14110, CFO 32000; triệu đồng); dòng `P` = giá gốc và giá điều chỉnh cuối tháng (nghìn đồng), FLC đủ từng phiên. Giá gốc từ 01/2013. Dùng cho `cong_cu/nhan_to.py`.

## Nguồn giá

- 77 mã từng vào VN30: giá điều chỉnh CafeF (gia_dc), khớp lệnh, khối ngoại.
- ITA, HNG: Investing. HVG: cophieu68 trước 2019. FLC: không có giá dùng được.
- Mã ngoài VN30 (chỉ để xếp hạng ngành), VN-Index, DXY, EEM: Investing.

## Còn thiếu

- BCTC quý gốc từng khoản mục của 77 mã: đã tải từ VNDirect nhưng chỉ lưu cờ chất lượng đã tính (chị không cần giữ bản gốc).
- Giá FLC giai đoạn 07/2014 – 01/2017.

## Tài liệu tham khảo lớn (chuyển từ project claude.ai ngày 03/12/2026)

- `tai_lieu/Giau-tu-chung-khoan-John-Boik (1).md` (436 KB)
- `tai_lieu/1. Stan Weinstein's - Secrets For Profiting in Bull and Bear Mark (1).md` (496 KB)

Chuyển để giải phóng dung lượng project (đã dùng 98%). Nội dung giữ nguyên từng byte. Tóm tắt áp dụng cho Việt Nam vẫn nằm trong project.

## Kiểm thử tiến 6 sổ (từ 03/12/2026)

- `kiem_thu_tien/`: kho dữ liệu cập nhật hằng ngày (`kho/`), chương trình (`chay_hang_ngay.py`, `them_du_lieu.py`, `chuan_bi_lay.py`, `lay_du_lieu.js`), kết quả (`ket_qua/`). Quy trình: `kiem_thu_tien/HUONG_DAN_HANG_NGAY.md`.
- `kho/` tạo ngày 03/12/2026 bằng `tao_kho.py` từ dữ liệu đã làm sạch (giá đến 25/11/2026), sau đó bổ sung bằng `them_du_lieu.py`.

## Bảng xác suất câu 6 (11/12/2026)

- `bang_xac_suat/bang_xac_suat_gon.csv`: bảng trạng thái cho câu 6 của bộ lọc một mã (`--bang`), 104 mã của kho `kiem_thu_tien/kho` (TCX, VPL chưa đủ 300 phiên), giá 2008 – 25/11/2026, 254.697 ngày-mã đạt tầng 0. Thay bảng cũ 67 mã (171.593 ngày-mã).
- Tính lại: `cd bang_xac_suat && python3 -I tinh_bang_xac_suat.py ../kiem_thu_tien/kho bang_xac_suat_gon.csv` (khoảng 6 giây). Định nghĩa cột ghi ở đầu script. Đề xuất chạy lại mỗi quý sau khi kho có thêm dữ liệu.
- Script gốc không còn nên đã dựng lại; kiểm khớp với bảng cũ: mốc mua ngày bất kỳ 32% chạm +7% trước −7% trong 10 phiên, 49% cao hơn sau 5 phiên, 43% chạm cắt lỗ trong 22 phiên (bảng cũ 32%, 50%, 43%); trạng thái SOS tốt 46% (bảng cũ 47%).
- `bang_xac_suat/bo_loc_ma_rut_gon.py`: bản rút gọn của project `cong-cu/bo_loc_ma.py` (chỉ báo, sự kiện, ngành), script trên dùng lại.
