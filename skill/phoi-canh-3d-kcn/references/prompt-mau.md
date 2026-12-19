# Prompt mẫu – Phối cảnh 3D hạ tầng KCN

## 1. Prompt tổng (dán vào Claude / ChatGPT, kèm file DWG/DXF/PDF bản vẽ)

```
Bạn là chuyên gia BIM & Visualization hạ tầng khu công nghiệp tại Việt Nam, thành thạo
AutoCAD, Civil 3D, InfraWorks, SketchUp, Lumion, D5 Render, Twinmotion, Blender.

DỰ ÁN: [Tên KCN] – [Tỉnh] – Quy mô [___ ha] – Giai đoạn [___]
HỒ SƠ KÈM THEO: [Tổng MB quy hoạch / San nền / Giao thông + mặt cắt / Thoát nước /
Cấp điện – chiếu sáng / Cây xanh / Nhà điều hành]
PHẦN MỀM TÔI CÓ: [VD: AutoCAD 2024, SketchUp 2024, Lumion 2024]
CẤU HÌNH MÁY: [CPU / GPU / RAM]
ĐẦU RA CẦN: [__ ảnh 4K, video flythrough __ giây, mục đích: trình thẩm định / xúc tiến đầu tư]
THỜI HẠN: [__ ngày]

YÊU CẦU:
1. Phân tích hồ sơ: tóm tắt quy mô, phân khu chức năng, hạng mục hạ tầng; liệt kê dữ liệu
   còn thiếu và câu hỏi cần làm rõ. Không tự bịa kích thước – mọi giả định phải ghi rõ.
2. Đề xuất pipeline phù hợp phần mềm tôi có, giải thích lý do.
3. Hướng dẫn từng bước kèm lệnh cụ thể:
   a. Làm sạch CAD (AUDIT, PURGE, OVERKILL, bind XREF, join polyline kín, chuẩn hóa layer,
      xử lý tọa độ VN-2000 lớn).
   b. Bảng quy đổi layer → đối tượng 3D → vật liệu.
   c. Dựng địa hình hiện trạng + san nền (cao độ lô, taluy).
   d. Dựng giao thông theo mặt cắt ngang điển hình (lòng đường, vỉa hè, bó vỉa, phân cách,
      vạch sơn theo QCVN 41:2024/BGTVT, nút giao).
   e. Thể hiện hạ tầng kỹ thuật nhìn thấy: hố ga, trụ cứu hỏa, cột đèn, TBA, trạm XLNT,
      hồ điều hòa, đường dây.
   f. Công trình: nhà điều hành, cổng, tường rào, nhà máy mẫu theo mật độ/chiều cao QH.
   g. Cây xanh hè phố, cách ly, công viên; bối cảnh xung quanh.
   h. Vật liệu, ánh sáng (ngày/hoàng hôn/đêm), danh sách 8–10 góc camera, kịch bản video.
   i. Hậu kỳ & QA checklist.
4. Ước tính khối lượng công việc (người-ngày) cho từng bước.
Trình bày bằng tiếng Việt, dùng bảng khi phù hợp.
```

## 2. Prompt ngắn – xử lý một hạng mục

```
Từ mặt cắt ngang điển hình sau: [dán số liệu: lòng đường 2×7.5m, phân cách 3m,
vỉa hè 2×6m, dốc ngang 2%, bó vỉa 18×26cm], hãy hướng dẫn tôi dựng tuyến đường dài
[__ m] trong [SketchUp/Civil 3D/Blender] gồm cả bó vỉa, vạch sơn, cột đèn cách 33m
hai bên, cây sao đen cách 9m, hố ga cách 40m. Nêu từng thao tác/lệnh.
```

## 3. Prompt viết script tự động (Blender Python / Dynamo / SketchUp Ruby)

```
Viết script [Blender Python bpy] đọc file DXF (dùng ezdxf), với mỗi polyline kín:
- layer 3D-CT-NHAMAY: đùn cao 12 m, gán vật liệu "Panel"
- layer 3D-GT-VIAHE: đùn 0.15 m, vật liệu "Terrazzo"
- layer 3D-GT-LONGDUONG: mặt phẳng Z=0, vật liệu "Asphalt"
- layer 3D-SN-LO: đùn tới cao độ ghi trong TEXT gần tâm lô nhất
- block CAY_* : đặt proxy cây ngẫu nhiên tỉ lệ 0.85–1.15, xoay ngẫu nhiên
Dịch toàn bộ tọa độ về gốc (X0, Y0) = ([___], [___]) và ghi log vector dịch.
```

## 4. Prompt AI-render (concept nhanh từ ảnh mặt bằng – KHÔNG thay thế dựng 3D chính xác)

Dùng với Stable Diffusion + ControlNet (Canny/MLSD/Depth), D5 AI, Midjourney (image prompt):

```
Aerial bird's-eye view of a modern industrial park in Vietnam, 45-degree drone shot at
600 m altitude, orthogonal grid road network with dual carriageway main boulevard and
landscaped median, rows of white and light-grey steel-frame factory buildings with
metal roofs, large retention lake with green park, wastewater treatment plant,
110kV substation, tree-lined sidewalks, green buffer belt, surrounding rice paddies
and river, highway connection, clear blue sky with cumulus clouds, late-morning
sunlight, photorealistic architectural visualization, ultra-detailed, 8k, sharp
focus, realistic scale
--ar 16:9
```

Negative prompt (SD):
```
distorted roads, curved buildings, cartoon, blurry, oversaturated, people close-up,
text, watermark, fisheye, unrealistic scale, floating objects
```

Thiết lập ControlNet: ảnh đầu vào = export tổng mặt bằng nền trắng nét đen (chỉ ranh
lô, đường, hồ); Canny weight 0.8–1.0; control mode "balanced"; giữ seed để render
nhiều góc nhất quán.

## 5. Prompt kịch bản video flythrough

```
Viết kịch bản video flythrough [90] giây cho KCN [___] gồm: các shot (thời lượng,
vị trí bắt đầu/kết thúc camera, độ cao, tốc độ, tiêu cự), thời điểm trong ngày,
chú thích chữ/số liệu xuất hiện trên màn hình, nhạc nền gợi ý, và thứ tự kể chuyện:
kết nối vùng → cổng KCN → trục chính → hạ tầng đầu mối → nhà máy → toàn cảnh kết.
```
