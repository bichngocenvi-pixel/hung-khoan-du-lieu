# Kho dữ liệu project "Đầu tư chứng khoán" của Bích Ngọc

Dữ liệu là của chị Ngọc; không xóa hay sửa file trong `du_lieu_goc/`. File mới chị gửi thì thêm vào `du_lieu_goc/` (giữ tên gốc) và ghi một dòng vào README.

Dựng lại dữ liệu và chạy kiểm (khoảng 15 giây):

```
cd du_lieu_goc && mkdir -p giai_nen && for z in *.zip; do unzip -qo "$z" -d giai_nen; done && cd ../cong_cu
python3 -I du_lieu.py ../du_lieu_goc/giai_nen ../du_lieu_goc/cafef_vn30_khoplenh_khoingoai.csv.gz ../du_lieu_goc/vn30index_cafef.csv.gz ../du_lieu_goc/cophieu68_hvg_flc_hng.txt.gz B.pkl
python3 chay_ar.py && python3 kiem_a.py && python3 kiem_a_ngau_nhien.py
```

File sinh ra (`*.pkl`, `giai_nen/`, kết quả `.csv`) không đưa lên kho. Báo cáo phân tích lưu trong project claude.ai (thư mục `phan-tich/`), không lưu ở đây.
