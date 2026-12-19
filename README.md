# Phối cảnh 3D từ bản vẽ AutoCAD

Phối cảnh 3D các khu công nghiệp (KCN) tại Bắc Ninh, dựng từ bản vẽ quy hoạch AutoCAD (DXF) trên nền ảnh vệ tinh Google Earth. Mỗi dự án gồm mô hình 3D xem trên trình duyệt (three.js), bộ ảnh phối cảnh và video bay toàn cảnh.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `du-an/phoi-canh-kcn-que-vo/` | KCN Quế Võ mở rộng 2 – GĐ1 + GĐ2 (có thêm `anh-chi-tiet/`) |
| `du-an/phoi-canh-kcn-nam-son-hap-linh/` | KCN Nam Sơn – Hạp Lĩnh và KCN Nam Sơn – Hạp Lĩnh mở rộng |
| `du-an/phoi-canh-kcn-que-vo-qvmr/` | KCN Quế Võ và KCN Quế Võ mở rộng |
| `du-an/phoi-canh-vung-kcn/` | Toàn vùng 6 KCN (video có chú thích tên KCN và nhạc nền) |
| `skill/phoi-canh-3d-kcn/` | Skill Claude Code hướng dẫn quy trình dựng phối cảnh KCN |
| `cong-cu/` | Script Python / Node dùng để trích xuất DXF, dựng mô hình, nút giao, ghép ảnh vệ tinh, render ảnh/video, đóng dấu chữ, chú thích và nhạc nền |

Trong mỗi dự án:

- `index.html` + `model.json` + `vendor/` + `sat/`: mô hình 3D tương tác (ảnh vệ tinh chia ô trong `sat/`).
- `anh-phoi-canh/`: ảnh phối cảnh 2400×1350, có chữ "Mạnh Hải & AI".
- `video/*-nhe.mp4`: video bay toàn cảnh 1600×900.

## Xem mô hình 3D

Trình duyệt chặn đọc file cục bộ, nên cần chạy một máy chủ web nhỏ trong thư mục dự án:

```bash
cd du-an/phoi-canh-vung-kcn
```

```bash
python3 -m http.server 8000
```

Sau đó mở http://localhost:8000 trên trình duyệt.

## Ghi chú

- Hệ toạ độ VN-2000 TM-3 kinh tuyến trục 107°; bản vẽ ở múi 105°30′ được chuyển đổi bằng pyproj.
- Nút giao VĐ4 – QL18 / cao tốc Nội Bài – Hạ Long dựng lại theo bản vẽ GhepSDD QV-QVMR và dùng chung cho mọi bản phối cảnh. Cao độ các nhánh là giả định (VĐ4 cầu cạn 9 m, nhánh vòng 16,5 m), không lấy từ hồ sơ thiết kế.
- Video full HD (1920×1080, 217–375 MB mỗi file) vượt giới hạn 100 MB của GitHub nên không lưu ở đây, chỉ lưu bản nhẹ.
- Bản vẽ gốc (DXF, PDF, ảnh Google Earth gốc) không đưa vào kho này.
- Các script trong `cong-cu/` được viết trong quá trình làm việc, còn đường dẫn tuyệt đối tới thư mục tạm; cần sửa đường dẫn trước khi chạy lại.
