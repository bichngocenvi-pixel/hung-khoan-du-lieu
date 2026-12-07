# Quy trình chạy hằng ngày: kiểm thử tiến 6 sổ (bắt đầu 03/12/2026)

Kế hoạch: project claude.ai `phan-tich/2026-12-03-ke-hoach-kiem-thu-tien-6-so.md`. Mục tiêu: ít token nhất. Không giải thích dài với chị; tin nhắn cuối tối đa 6 dòng.

## CÁCH LẤY DỮ LIỆU TỪ 03/12/2026 (thay bước 1–3; chị không có máy tính, không dùng Chrome)

- Đọc CafeF bằng WebFetch, không dùng shell (shell bị chặn). URL: `https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol=<MÃ>&StartDate=<mm/dd/yyyy>&EndDate=<mm/dd/yyyy>&PageIndex=1&PageSize=30` (giá) và `.../GDKhoiNgoai.ashx?...` (khối ngoại, trường GTDGRong, đơn vị đồng).
- LUÔN hỏi theo khoảng (StartDate lùi 2–3 ngày so với ngày cần lấy), không hỏi đúng một ngày: hỏi một ngày hay trả rỗng. Prompt: trả nguyên văn từng trường, không làm tròn, không diễn giải.
- Lấy rút gọn: hằng ngày chỉ VNINDEX, VN30INDEX và 30 mã rổ VN30 (giá và khối ngoại). Thứ Sáu lấy đủ 106 mã, StartDate từ thứ Hai đầu tuần để bù các ngày thiếu.
- Chia cho vài tác vụ con (mỗi tác vụ khoảng 15 mã), trả dòng `P|ma|dd/mm/yyyy|mo|cao|thap|dong|kl` và `K` như cũ. Nếu bị giới hạn tốc độ thì gọi tuần tự.
- Kiểm trước khi nạp: giá đóng so với phiên trước không lệch quá 7%; thấp <= mở, đóng <= cao; tổng khối ngoại 30 mã của phiên trước phải khớp `kho/kn_ro.csv` (nếu lệch thì đọc lại). Mã nào lỗi thì để trống và ghi chú trong Sheet, không đoán số.
- HVG, PVF, ROS không có giá từ cuối 11/2026 (ngừng giao dịch). ITA đứng giá 2,3, khối lượng 0 thì lấy giá hôm trước.
- DXY và EEM: thứ Hai đọc Yahoo như bước 3 cũ bằng WebFetch.
- Lưu ý: 10 mã (DHG IJC MSN OGC PPC QCG SBT STB VNM VSH) trong `kho/gia.csv.gz` có các ngày trước 20/11/2026 tính theo nghìn đồng, sau đó tính theo đồng. Khi lọc từ gia.csv phải nhân 1000 các giá nhỏ hơn 1000.

## SỔ "THỦ CÔNG" (chị yêu cầu 03/12/2026, ngoài 6 sổ kiểm thử)

- Ghi ở tab Lệnh, cột Sổ = "Thủ công". Lệnh chọn tay bằng phân tích (sóng ngành, RS so VN-Index, Elliott, dòng tiền); không dùng làm bằng chứng cho 6 sổ và không lẫn vào tab Tổng kết.
- Mở 03/12: FRT 150,4 (cắt lỗ 144,5; TP 162,2), IDC 34,8 (cắt lỗ 33,0; TP 38,4), VPL 95,3 (cắt lỗ 91,0; TP 103,9). Mua tại giá ATC 03/12, giá vốn lấy giá mở cửa phiên sau như các sổ khác.
- Mỗi ngày: so giá thấp và đóng với cắt lỗ và TP của từng lệnh thủ công còn mở. Chạm cắt lỗ (đóng cửa dưới mốc) hoặc TP thì ghi ngày bán, giá bán, lý do (Cắt lỗ / Bán lô 1 tại 2R). Còn mở tới 03/06/2027 thì "Hết kỳ kiểm thử". Mỗi lần thoát, nhắn chị trong tin cuối.
- Chạm TP1 (giá cao trong phiên ≥ TP1, chị chốt 07/12/2026): chỉ bán lô 1 = 30% tại TP1, ghi vào cột Ghi chú (ngày, giá); KHÔNG điền Ngày bán hết / Giá bán bình quân. 70% còn lại giữ cắt lỗ ban đầu (đóng cửa dưới mốc) và chốt ở TP2 ghi trong Ghi chú; không xét lại TP1. Khi bán nốt: điền Ngày bán hết, Giá bán bình quân = 0,3×TP1 + 0,7×giá lô 2, Lý do = lý do của lô 2.
- Từ 04/12/2026 chị yêu cầu: mỗi phiên chạy `python3 loc_thu_cong.py` (bộ lọc: thanh khoản, giá trên MA50 dốc lên, RS 63 phiên > 1), chọn mã đạt có điểm vào và cắt lỗ gọn (R/R từ 1:2, khác ngành các lệnh đang mở nếu được), thêm lệnh Thủ công mới vào tab Lệnh (mua ATC phiên đó, TP1 = 2R, ghi chú lý do). Tối đa 10 lệnh Thủ công đang mở cùng lúc; đủ 10 thì chỉ theo dõi. Mỗi phiên tối đa 3 lệnh mới. Ghi báo cáo ngắn vào project (`phan-tich/<ngày>-so-thu-cong-...md`) khi có lệnh mới. Giá vốn là giá mở cửa phiên sau.

## Các bước (mỗi ngày giao dịch, sau 15:30). Bước 1–3 dùng cách lấy dữ liệu mới ở trên; Chrome không còn dùng.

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

## SỔ BÓNG (từ 05/12/2026, chị Ngọc đồng ý)

- Là R+TG+KN cộng một luật thoát: đóng cửa dưới đáy nến SOS (`thoat_sos='A'` trong `he_thong.py`, mặc định tắt). Chỉ để theo dõi song song; không phải sổ thứ 7 trong NAV, không ghi Sheet, không thay luật 6 sổ.
- `chay_hang_ngay.py` tự chạy và ghi `ket_qua/bong_nav.csv`, `ket_qua/bong_lenh.csv`, khóa `bong` trong `tom_tat.json` (`nav_bong`, `nav_goc`, `lenh_bong`, `lenh_goc`, `lenh_khac_nhau`). Lỗi ở phần này không làm hỏng phần còn lại (có `loi` trong `bong`).
- Tin nhắn hằng ngày: chỉ thêm một dòng khi `lenh_khac_nhau` > 0 (có lệnh bóng thoát khác R+TG+KN). Còn lại không nhắc.
- Đánh giá sau 03/06/2027 (đặt trước): so lãi trung bình mỗi lệnh và NAV của bóng với R+TG+KN. Dưới 25 lệnh thì kết luận "chưa đủ mẫu". Căn cứ: `phan-tich/2026-12-05-kiem-vpoc-va-day-nen-sos.md`.
