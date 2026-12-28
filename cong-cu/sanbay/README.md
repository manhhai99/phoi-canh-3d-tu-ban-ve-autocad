# Cảng HKQT Gia Bình theo mặt bằng dự kiến quy hoạch tầm nhìn 2050

Nguồn là ảnh mặt bằng 1510×926 px do người dùng gửi. Ảnh này không lưu trong kho.

## Khớp ảnh vào toạ độ local

Ảnh được khớp với ranh sân bay trong model bằng biến đổi đồng dạng.
Tham số T = [s, th, tx, ty] ≈ [6.0992, 0.0092084, 1591.78, -6076.65]:

- X = s(cos th·x − sin th·y) + tx
- Y = −s(sin th·x + cos th·y) + ty

## Cách dựng

`apt_build.py` tách màu trên ảnh:

| Màu trên ảnh | Thành phần dựng |
|---|---|
| Xám | đường lăn và sân đỗ |
| Hồng cá hồi | nhà ga, cao 26 m |
| Tím | nhà cầu và nhà phụ trợ, cao 14 m |
| Xanh lam | máy bay |
| Đen | bãi đỗ xe |

Ba đường cất hạ cánh lấy theo các điểm ngưỡng đánh dấu trên ảnh. Kết quả ghi ra `apt_new.json`.

`integ_apt.py model.json apt_new.json` thay các phần sau trong `qhv`: `twy`, `apron`, `park`, `apt` (đường CHC, máy bay, đài chỉ huy) và nhà trong ranh sân bay.
