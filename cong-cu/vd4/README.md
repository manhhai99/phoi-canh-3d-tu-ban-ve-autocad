# Nút giao Vành đai 4 – QL18 từ VD4.dxf

Các bước, chạy theo thứ tự:

1. `ex.py` đọc VD4.dxf (VN-2000 kinh tuyến 105°) và chuyển sang khung local 107° → vd4.pkl.
2. `pair.py` ghép từng cặp mép đường (lớp 03.VD) có vạch sơn ở giữa, ra điểm tim đường và bề rộng.
3. `seg.py`, `ix1.py`, `ix2.py` nối các đoạn tim đường, lấp chỗ đứt và tìm các điểm giao cắt khác mức.
4. `ix5.py` gán cao độ cho các đoạn:
   - Lấy tầng cầu theo phương án cũ (GhepSDD, đã dịch -41 m, -13,5 m).
   - Ép tuyến chính VĐ4 nằm sát đất.
   - Tĩnh không tối thiểu 8 m.
   - Độ dốc dọc tối đa 5 %.
5. `ix6.py` làm trơn tuyến chính VĐ4 thành một tim đường liền.
6. `integ_ix.py model.json ix6.pkl` ghi vào model.json:
   - thay ramps và rpiers;
   - cắt mặt đường phẳng cũ;
   - thêm xe trên cầu (`rcars`);
   - bỏ đường điện nổi đoạn x < -250 vì đã đi ngầm.
7. `patch_rcars.py index.html` bổ sung cho viewer phần vẽ xe trên cầu.

File thiết kế không có cao độ, nên cao độ các nhánh là ước lượng.
