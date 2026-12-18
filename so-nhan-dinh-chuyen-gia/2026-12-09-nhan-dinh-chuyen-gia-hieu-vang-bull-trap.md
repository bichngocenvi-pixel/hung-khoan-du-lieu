# Nhận định TS. Nguyễn Chí Hiếu về vàng, "bẫy tăng giá" và kỳ họp Fed (~08–09/12/2026)

Làm sáng 09/12/2026 (khoảng 08:20 giờ Việt Nam). Bản ghi video do chị gửi; ngày đăng chưa rõ, nội dung nói kỳ họp Fed "tuần này". Quyết định FOMC (14:00 giờ New York ngày 09/12, khoảng 02:00 sáng 10/12 giờ Việt Nam) chưa có lúc ghi note này. Chi tiết từng luận điểm nằm ở `phan-tich/so-nhan-dinh-chuyen-gia.md`; file này giữ phần phương pháp và kịch bản Việt Nam.

## Hạn chế của đợt này
- WiData đã hết hạn mức tuần, làm mới lúc 00:00 Thứ Sáu 11/12/2026. Em lấy được chuỗi vàng, DXY, tỷ giá, Brent và liên ngân hàng trước khi hết. Chưa làm mới được: chuỗi VN-Index và MA/RSI/MACD, sức mạnh ngành (RS), khối ngoại theo phiên, SJC. Nên phần Elliott và chỉ báo của VN-Index bên dưới chưa gán nhãn.
- Các tìm kiếm tiếng Việt trả về chủ yếu bài 2025, không dùng.
- Số tính (biến động, xác suất, quy đổi, lãi kép) chạy bằng Python, ghi là "em tính".

## Kết quả đối chiếu (tóm tắt)
- Đúng: vàng ~3.778 so với 3.787–3.795 (WiData); đỉnh ~5.500 và mức giảm khoảng một phần ba (−32,1% từ 5.589,38); thất nghiệp 4,1% → 4,0%; Brent ~90; ngân hàng trung ương vẫn mua vàng; lịch sử vàng 1980 và 2011; kỳ vọng thị trường Fed tăng 25bp khoảng 92%.
- Một phần: lạm phát 3,6–3,7% (số tháng 9; PCE tháng 10 là 3,8%); Brent "gần 120" (đỉnh đóng cửa 111,75–113,43); anh không nhắc việc làm −6.000.
- Sai: trần nợ "đã chạm, tháng 12 phải nâng" (dự báo chạm trần khoảng 02–03/2027; hạn tháng 12 là hạn tài trợ tạm 11/12); "lạm phát 5% trong 10 năm mất ít nhất một nửa sức mua" (thực tế mất khoảng 39%).
- Nội dung không nhất quán: hai bộ xác suất khác nhau (50/20/30; rồi 30% đi ngang và 50% lên 4.000); vùng "tốt nhất" 3.800–4.000 chỉ cao hơn giá hiện tại 0,1–5,4%; kỳ vọng Fed tăng và USD mạnh mà vẫn cho 50% vàng lên; sàn 3.200 không nêu cơ sở.
- Chưa chấm: Fed tăng hay không (chờ), đóng cửa chính phủ từ 12/12 (chờ), kết quả bầu cử giữa kỳ (số ghế AP đổi liên tục, không ghi vào sổ).

## Ước lượng "xác suất" cho vàng (em tính, chỉ để ước cỡ)
- Chuỗi đóng cửa 01/09–08/12/2026, 70 lợi suất ngày: độ lệch chuẩn ngày 1,588%, quy năm khoảng 25,2%.
- Mô hình ngẫu nhiên không xu hướng, 63 phiên (đến 09/03/2027, mốc em đặt), xuất phát 3.795,2: dải 1σ khoảng 3.346–4.305. Đóng cửa ≥3.800 khoảng 49,6%; ≥4.000 khoảng 33,8%; ≤3.600 khoảng 33,8%; ≤3.200 khoảng 8,8% (chạm 3.200 giữa chừng khoảng 17,6%).
- Ý nghĩa: các "50% lên 4.000" hay "30% đi ngang" của anh gần với việc vàng đang biến động rất mạnh (một nhịp −9,0% trong 3 phiên 17–20/11, −13,0% từ 04/11 đến 20/11), hơn là kết quả của lập luận Fed. Mô hình bỏ qua đuôi dày và không nhìn thấy cú sốc chính sách, nên không thay cho phán đoán.
- Mẫu phản ứng với quyết định tăng lãi 16/09: vàng −0,7% đúng ngày, +2,7% sau hai phiên (16 → 18/09), −3,2% đến 30/09 (so 15/09); DXY +1,9%; USD/VND gần như không đổi (+0,1%). Một mẫu thì chưa kết luận được.
- Từ 15/09 đến 03/12: DXY +5,4% (99,34 → 104,68), vàng −12,2% (4.294 → 3.770,9). Cơ chế "USD mạnh, vàng yếu" khớp cả giai đoạn. Từ 20/11 đến 09/12 vàng hồi +7,1% dù DXY vẫn quanh 104–105 (DXY 103,31 ngày 15/11 theo sổ, 104,42 ngày 09/12).

## Nếu tiền đề của anh đúng, Việt Nam chịu tác động thế nào
Tiền đề: Fed tăng 25bp, USD giữ mạnh (DXY quanh 104–105), vàng đi ngang hoặc yếu trong vùng 3.200–4.000, Mỹ có rủi ro đóng cửa chính phủ ngắn.

Chuỗi truyền dẫn và số hiện có:
1. Tỷ giá. USD/VND bán ra 26.200 (09/12), đỉnh 26.490 (03/12). Truyền dẫn từ DXY không ổn định: 15–30/09 DXY +1,9% nhưng USD/VND +0,1%; 01/09–09/11 DXY +1,9% nhưng USD/VND −2,1%; 09/11–03/12 DXY +3,1% và USD/VND +3,1%. Nên không nên suy tuyến tính. Dự trữ 82,65 tỷ USD (tháng 8), khoảng 1,4 tháng nhập khẩu, nên đệm mỏng.
2. Thanh khoản. OMO 4,5%; liên ngân hàng qua đêm 7,16% (30/11) rồi 4,0% (07–08/12). Hai điểm dễ căng lại là cuối năm (31/12) và trước Tết 06/02/2027 (nhận định của em, chưa có dữ liệu mùa vụ trong tay).
3. Lãi suất huy động. Nhóm NHTM Nhà nước 5,4% (từ 5,9%), cao nhất niêm yết 12 tháng 7,0% (MBV). USD mạnh và tỷ giá nóng làm NHNN ít dư địa cho lãi suất giảm thêm.
4. Khối ngoại. Bán ròng khoảng −96.900 tỷ từ đầu năm (08/12). Dòng thụ động FTSE theo ước KIS cộng dồn 2.305 triệu USD, quy ra khoảng 60,4 nghìn tỷ ở 26.200 (em tính); đợt 22/03/2027 khoảng 12,1 nghìn tỷ. Nhỏ hơn mức bán ròng đã có, nên FTSE không tự bù nếu USD mạnh kéo dài.
5. Định giá. P/E 10,42, P/B 1,83, E/P 9,60% (08/12); P/E ở phân vị 1,1% trong 10 năm (04/12). Rẻ so lịch sử nhưng chưa phải tín hiệu mua vì thanh khoản thấp (~9.100 tỷ/phiên tuần 30/11–04/12).
6. Nhóm ngành nhạy: chứng khoán (margin ~460.000 tỷ, LNST quý 3 −43%, thu nhập margin +37,1%), BĐS và nhóm Vin (Vin đóng góp 53% phần lợi nhuận tăng thêm quý 3; khối ngoại bán VHM, VIC), ngân hàng (khối ngoại bán ACB, VCB, VPB), FPT (khối ngoại bán). Nhóm đệm hơn: xuất khẩu hưởng tỷ giá; khối ngoại mua ròng HPG, MSN, MBB, MWG. Chưa có RS ngành mới nên chưa xếp hạng.
7. Vàng trong nước. Mỗi 1% vàng thế giới khoảng 1,2 triệu đồng/lượng ở mức 3.800 (em tính). Chênh SJC so thế giới khoảng 15,9 triệu, tương ứng 13,2% (em tính, xem "Đính chính số").

Ba kịch bản (trọng số là phán đoán của em, tổng 1,0):
- A (0,5): Fed tăng 25bp, giọng diều hâu (nhắc tăng tiếp 03/2027), DXY ≥104–105. USD/VND thử lại 26.490, liên ngân hàng căng, khối ngoại tiếp tục bán, VN-Index đi ngang hoặc yếu, phân hóa mạnh. Vô hiệu nếu USD/VND bán ra không vượt 26.490 và liên ngân hàng qua đêm ≤4,5% đến hết 31/12.
- B (0,4): Fed tăng 25bp, nhấn mạnh dữ liệu việc làm yếu (−6.000) hoặc tín hiệu tạm dừng. DXY hạ, USD/VND về dưới 26.200, VN-Index hồi kỹ thuật theo kịch bản tháng 12 của MBS. Hồi dễ yếu vì thanh khoản thấp. Vô hiệu nếu USD/VND ≥26.490.
- C (0,1): đuôi — Fed giữ nguyên hoặc tăng 50bp. Phản ứng hai chiều, biến động cao. Không dựng kế hoạch giao dịch theo nhánh này.

Kế hoạch giao dịch: không đổi luật giữa kỳ sổ giấy. Mọi lệnh vẫn đi qua phễu 5 tầng, điểm vào/cắt lỗ/vô hiệu theo từng mã, R/R tối thiểu 1:2. Kịch bản chỉ để chọn thời điểm chờ. Mốc tham chiếu chỉ số lấy từ sổ: đóng cửa 04/12 là 1.659,55, điểm tạm 08/12 là 1.651,77; chưa gán điểm vào/ra vì chưa làm mới kỹ thuật.

## Đính chính số (cần xác nhận sau 11/12)
- Vàng đóng cửa 08/12: sổ 3.811,4; lấy lại 3.786,9 (chênh khoảng 0,6%).
- Vàng thế giới quy VND 08/12: sổ 122,46 triệu; lấy lại 121,083 (122,476 là số của 14–15/11 trong chuỗi vừa lấy).
- Chênh SJC so thế giới 08/12: sổ 14,6 triệu; tính lại 137,02 − 121,083 = 15,94 triệu (SJC 137,02 chưa lấy lại).
- Brent: sổ 113,43 (30/10) và 89,48 (08/12); lấy lại 111,75 và 89,68.
- Chưa rõ số nào sát hơn (có thể khác phiên chốt hoặc nguồn). Không sửa các dòng cũ.

## Việc làm tiếp
- Ngay sau FOMC: ghi kết quả và phản ứng vàng, DXY, USD/VND phiên 10/12.
- CPI Mỹ tháng 11 (10/12); hạn tài trợ tạm 11/12; đóng cửa chính phủ từ 12/12.
- Sau 00:00 11/12: kéo lại VN-Index (MA, RSI, MACD), RS ngành, khối ngoại, SJC, và chốt số trong mục Đính chính.
