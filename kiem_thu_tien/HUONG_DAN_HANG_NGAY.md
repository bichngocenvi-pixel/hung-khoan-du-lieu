# Quy trình chạy hằng ngày: kiểm thử tiến 6 sổ (bắt đầu 03/12/2026)

Kế hoạch: project claude.ai `phan-tich/2026-12-03-ke-hoach-kiem-thu-tien-6-so.md`. Mục tiêu: ít token nhất. Không giải thích dài với chị; tin nhắn cuối tối đa 6 dòng.

## Các bước (mỗi ngày giao dịch, sau 15:30)

0. Kho: `git clone -b kiem-thu-tien https://github.com/bichngocenvi-pixel/hung-khoan-du-lieu` (hoặc `git pull` nếu đã có).

1. `cd kiem_thu_tien && python3 chuan_bi_lay.py` → in khoảng ngày cần lấy và ghi JS ra `/tmp/lay.js`. Nếu "từ" > "đến" (không có phiên mới) thì dừng, nhắn "không có phiên mới".
2. Chrome (Claude in Chrome): mở tab mới `https://cafef.vn/du-lieu/lich-su-giao-dich-vnindex-1.chn`, chạy nội dung `/tmp/lay.js` bằng javascript_tool (dán nguyên văn). Chờ khoảng 60–90 giây (`sleep` trong Bash), kiểm `window.__xong`.
   Đọc kết quả theo phần 900 ký tự: `window.__KQ.length` rồi `window.__KQ.slice(i*900,(i+1)*900)`; ghép các phần vào `/tmp/moi.txt` (giữ nguyên dòng). Đóng tab.
   Kết quả dài hơn 20 KB (máy tắt nhiều ngày): tải về bằng thẻ <a download> và nhắn chị gửi file thay vì đọc từng phần.
3. Thứ Hai (hoặc lần chạy đầu tuần): lấy DXY và EEM tuần. Mở `https://query1.finance.yahoo.com/v8/finance/chart/DX-Y.NYB?range=1mo&interval=1wk` và `.../EEM?range=1mo&interval=1wk`, đọc giá đóng cửa tuần đã kết thúc (bỏ tuần đang chạy). Ghi dòng `T|yyyy-mm-dd(thứ Hai đầu tuần)|dxy|eem` vào `/tmp/moi.txt`.
4. `python3 them_du_lieu.py /tmp/moi.txt` rồi `python3 chay_hang_ngay.py` → in JSON tóm tắt (cũng ở `ket_qua/tom_tat.json`).
5. Git (nhánh `kiem-thu-tien`, không đẩy lên main): `git checkout kiem-thu-tien && git add kho && git commit -m "Kiểm thử tiến: phiên <ngày>" && git push origin kiem-thu-tien`. Thư mục `ket_qua/` không đưa lên kho.
6. Sheet sổ lệnh (https://claude.ai/artifact/STkAoNxnVMSRZ3PQ6QSuaY, Claude Docs connector, đọc `guide topic.sheets` trước):
   - Tab "Thị trường": thêm một dòng (Ngày, VN-Index, MA50, DXY 13 tuần, EEM 13 tuần, KN rổ 5 phiên trước); chỉ ghi các cột nhập, không ghi đè cột công thức D, G, I.
   - Tab "NAV": thêm một dòng từ `nav` trong tóm tắt (đổi % sang số thập phân).
   - Tab "Lệnh": chỉ khi `lenh_moi_hom_nay` có mã hoặc có lệnh vừa đóng (xem `ket_qua/lenh.csv`).
   - Tab "Danh mục tháng": chỉ khi danh mục đổi (ngày quyết định mới trong `ket_qua/danh_muc.csv`).
7. Tin nhắn cuối cho chị (tối đa 6 dòng): ngày; VN-Index và tầng 1; cảnh báo thế giới; khối ngoại 5 phiên; SOS hôm nay (nếu có); lệnh mới/đóng; NAV 6 sổ so với VN30.

## Việc định kỳ khác

- Phiên cuối tháng: sau bước 6, lưu báo cáo tháng ngắn vào project (`phan-tich/<ngày>-kiem-thu-tien-thang-<mm>.md`).
- Sau mùa BCTC (quý 4: cuối 01–03/2027; quý 1: 04–05/2027): cập nhật BCTC 30 mã VN30 từ VNDirect (finfo) qua Chrome, thêm file vào `du_lieu_goc/` và sửa đường dẫn trong `chay_hang_ngay.py`.
- Kỳ rà soát VN30 (01/2027): thêm dòng rổ mới vào `kho/vn30_thanh_phan_tung_ky.csv`.
- Không sửa luật các sổ giữa kỳ.
