# Tham chiếu kỹ thuật (compensation, build, bố cục file)

Trang này là bản chi tiết. Giới thiệu ngắn nằm ở [README.md](../README.md).

Máy in: **Sparkx i7**, profile mặc định, layer **0.2 mm**, đầu in **0.4 mm**, vật liệu giả định **PLA**.
Mọi số nằm trong `common\common_calib.py` (nhóm `Clearances / fits`). Kích thước danh nghĩa là số chuẩn
(vòng bi 6908 = 60, trục 40, chốt 6…), **kích thước thực vẽ ra = danh nghĩa + COMP**.

## 0. Quy ước đơn vị (hệ SI)

* **Chiều dài: mm** – mọi kích thước, tọa độ, đường kính, khoảng cách (z = 0 là mặt motor, trục z hướng lên).
* **Góc: độ (°)** – góc áp lực 20°, góc đặt chốt / vít / lỗ vít chặn sun. Code tự đổi sang radian khi gọi hàm toán.
* **Thể tích: mm³** (log build).
* **Không đơn vị:** số răng, số lượng, môđun bánh răng `GEAR_MODULE = 1` (hiểu là 1 mm).
* Không dùng inch, cm hay đơn vị khác. Khi thêm macro mới, giữ đúng quy ước này và ghi chú đơn vị nếu không phải mm.

## 1. Build lại tất cả bằng 1 lệnh

```
python build_enviroment\build_all.py
```

* Sửa bất kỳ file `.py` nào (calib, 2D, 3D) rồi chạy lệnh trên là xong.
* Nếu FreeCAD đang mở (có FreeCADMCP RPC cổng 9875) thì build ngay trong cửa sổ đó, các file mở sẵn được cập nhật.
  Nếu không, script tự mở FreeCAD, build, rồi tự đóng (~2 phút).
* FreeCAD không ở đường dẫn mặc định: đặt `FREECAD_EXE` (vd. `$env:FREECAD_EXE="D:\FreeCAD\bin\FreeCAD.exe"`).
* Kết quả: `build_enviroment\build.log` (dòng cuối `BUILD_RESULT OK`), lỗi sẽ in traceback và lệnh trả exit code 1.
* Build ra: `common\*.FCStd`, 2 thư mục variant (thân 3D từng chi tiết, assembly native),
  và 3 file bản vẽ `common_2d_sketch`, `oilite_2d_sketch`, `bearing_2d_sketch`.
  Màu / kiểu nét chỉ lưu khi build trong GUI nên lệnh này luôn dùng GUI.
* Mặc định **không** build exploded 3D (`exploded_3d.FCStd`, `Toggle_Explode.FCMacro`) để tiết kiệm thời gian.
  Cần thì thêm cờ: `python build_enviroment\build_all.py --exploded-included` (build thêm hai file exploded) hoặc `--exploded-only` (chỉ build hai file exploded).

## 2. Bố cục file

| File | Vai trò |
|---|---|
| `common\common_calib.py` | Thông số chung + compensation + clearance |
| `plantary_oilite_reducer\oilite_calib.py`, `plantary_bearing_reducer\bearing_calib.py` | Thông số riêng từng variant |
| `common\gear_profile.py` | Sinh biên dạng răng (có bù backlash) |
| `common\parts_bodies.py` | Dựng thân 3D mọi chi tiết |
| `common\explode_body.py` | Exploded 3D (có màu) |
| `common\sketch_lib.py`, `*_2d_sketch.py` | Bản vẽ 2D |
| `build_enviroment\build_gui.py`, `build_all.py`, `requirements.txt`, setup_*.ps1 | Build 1 lệnh |

## 3. Bảng bù (compensation) và khe hở chủ ý (clearance)

**Quy tắc bù (compensation):**

1. Kích thước danh nghĩa là kích thước lắp thật của chi tiết đối tác (trục Ø5, vòng bi Ø60, ring Ø65…).
2. `HOLE_COMP` cộng vào đường kính lỗ, `CONTOUR_COMP` cộng vào đường kính biên ngoài, giống compensation trong slicer. Mặc định toàn cục `HOLE_COMP = 0.15`, `CONTOUR_COMP = 0`; từng chi tiết có thể ghi đè bằng `<PART>_HOLE_COMP` / `<PART>_CONTOUR_COMP`.
3. Mối ghép tĩnh (plate–ring, cap–ring, cap–đệm, đệm–vòng bi, ống nhựa–bạc đồng): khe chỉ 0.15 mm và nằm ở **mặt trong của chi tiết bên ngoài**; chi tiết bên trong giữ nguyên danh nghĩa. Khe thực = `HOLE_COMP` của chi tiết ngoài − `CONTOUR_COMP` của chi tiết trong.
4. Mối ghép chuyển động hoặc ép (planet, carrier, ống lót chốt) dùng giá trị override riêng.
5. Chi tiết không in (`printable = False` trong `PRINT_PARTS`, ví dụ planet kim loại) có mọi compensation = 0, đúng kích thước danh nghĩa.
Mô hình máy: lỗ in ra **nhỏ hơn 0.10–0.15 mm**, mặt ngoài **lớn hơn 0–0.10 mm**, chiều Z theo bội số 0.2.
Bù âm = chặt hơn danh nghĩa, dương = rộng hơn. Mỗi chi tiết dùng `HOLE_COMP` / `CONTOUR_COMP` mặc định, trừ khi có override riêng.

| Macro | Bộ phận | Giá trị | Ý nghĩa / lý do | Nếu lắp… |
|---|---|---|---|---|
| `CLEARANCE_TOOTH_WIDTH` | Sun, Planet, Ring (r?ng) | `HOLE_COMP`/4 = 0.0375 | Mỗi sườn răng mỏng đi 0.0375 mm (mọi bánh). Mỗi cặp ăn khớp có hở ≈ 4× = `HOLE_COMP` = 0.15 mm. Không thể tạo backlash bằng cách dời tâm vì làm kín một bên, hở bên kia | Kẹt/ồn: tăng 0.08–0.10. Rơ: giảm 0.04 |
| `CLEARANCE_TOOTH_HEIGHT` | Sun, Planet, Ring (r?ng) | `HOLE_COMP`/4 = 0.0375 | Mọi đỉnh răng ngắn đi 0.0375 mm theo bán kính (sun/planet: đường tròn đỉnh nhỏ đi; ring: răng nhô vào ít hơn), tăng khe đỉnh–chân răng | Kẹt: tăng. Yếu/trượt: giảm |
| `HOLE_COMP` | Mặc định cho mọi lỗ | +0.15 | Bù lỗ kiểu slicer (cộng vào đường kính lỗ). Mối ghép tĩnh: khe nằm ở mặt trong của chi tiết ngoài; kích thước danh nghĩa là kích thước lắp thật (Ø5, Ø44, Ø60, Ø65…) | Chặt: +0.2. Lỏng: +0.1 |
| `CONTOUR_COMP` | Mặc định cho mọi biên ngoài | 0 | Bù biên ngoài kiểu slicer (cộng vào đường kính ngoài) | – |
| `PLATE_HOLE_COMP` / `CAP_HOLE_COMP` | Tấm đế / Nắp (lỗ ring Ø65) | = `HOLE_COMP` | Lỗ Ø65.15 chứa vành ring và vòng đệm nắp Ø65 | – |
| `WASHER_HOLE_COMP` / `WASHER_CONTOUR_COMP` | Vòng đệm nắp (ổ 6908 / OD) | = `HOLE_COMP` / = `CONTOUR_COMP` | Ổ Ø60.15 cho vòng bi 6908; OD Ø65 danh nghĩa | – |
| `SUN_HOLE_COMP` | Sun (lỗ trục) | = `HOLE_COMP` | Lỗ sun Ø5.15 trên trục motor Ø5 | Chặt: +0.2 |
| `CARRIER_BORE_HOLE_COMP` | Carrier (lỗ giữa) | `HOLE_COMP` + 0.1 (override) | Lỗ giữa Ø5.25, bằng lỗ sun, cho trục bị dẫn Ø5 | Chặt: tăng |
| `PLANET_HOLE_COMP` | Planet (lỗ bạc/693) | +0.05 (override) | Lỗ planet Ø8 ép nhẹ bạc 8x6x10 / vòng bi 693 | Không vào: +0.1. Rơ: 0 |
| `CARRIER_CONTOUR_COMP` | Carrier (trục ra Ø40) | −0.15 (override) | Trục ra Ø40 lắp vào bạc / vòng bi Ø40 (biên ngoài in to ra) | Chặt: −0.2. Rơ: −0.1 |
| `CARRIER_HOLE_COMP` | Carrier (lỗ chốt) | +0.05 (override) | Lỗ carrier Ø6 ép chốt thép Ø6 (lỗ co lại → ép chặt) | Không vào: +0.1 |
| `SLEEVE_CONTOUR_COMP` / `SLEEVE_HOLE_COMP` | Ống nhựa ngoài (bản oilite) | = `CONTOUR_COMP` / = `HOLE_COMP` | OD Ø60 danh nghĩa; lỗ Ø44.15 so với bạc đồng Ø44 | – |
| `RING_CONTOUR_COMP` | Ring (OD Ø65) | = `CONTOUR_COMP` | OD ring Ø65 danh nghĩa, khe nằm ở lỗ plate/nắp | – |
| `RING_HOLE_COMP` / `PLATE_HOLE_COMP` (rãnh chốt ring) | Ring, Tấm đế | = `HOLE_COMP` | Rãnh Ø4.15 cho chốt rời Ø4 (`ring_key`), góc `RING_KEY_ANGLE` | Chặt: +0.2 |
| `BORE_KEY_W` / `BORE_KEY_D` / `BORE_KEY_ANGLE` | Lỗ sun, lỗ giữa và 4 lỗ Ø6 của carrier | 1 / 1 / 45° | Rãnh 1×1 (cộng bù lỗ của chi tiết). Chốt mặt vát `shaft_flat_key` (tùy chọn) cho trục Ø5 vát còn `SHAFT_FLAT_SIZE` = 4.5 | – |
| `SPACER_CONTOUR_COMP` / `SPACER_HOLE_COMP` | Ống cách 693 (bản bearing) | = `CONTOUR_COMP` / = `HOLE_COMP` | OD Ø5; lỗ Ø3.15 cho chốt Ø3 | – |
| `<PART>_CONTOUR_COMP` / `<PART>_HOLE_COMP` | Chi tiết mua sẵn: `BUSHING_40`, `PLANET_BUSHING`, `PIN_6`, `PIN_3`, `BEARING_693`, `BEARING_6908` | = mặc định nếu `printable = True`, ngược lại 0 | Chi tiết mua sẵn đúng kích thước danh nghĩa; nếu đánh dấu in được thì nhận bù như mọi chi tiết in | – |
| `BUSHING_40_HOLE_COMP` | Ống lót 40x44x12 (lỗ trong) | 3×`HOLE_COMP` + 0.1 (override) | Lỗ Ø40.55 quay trên trục ra Ø40 | Rơ: giảm |
| `PIN_SLEEVE_CONTOUR_COMP` | Ống lót chốt (bản bearing) | −0.1 (override) | OD ống lót vào lỗ carrier | Chặt: −0.15 |
| `PIN_SLEEVE_HOLE_COMP` | Ống lót chốt (bản bearing) | +0.2 (override) | Lỗ cho chốt thép Ø3 (lỗ nhỏ nên cần dư nhiều) | Rơ: +0.1 |
| *Khe chức năng* | | | Các `CLEARANCE_*` bên dưới là khe hở chủ ý (khe thiết kế), không phải bù máy in; lắp kẹt/lỏng do máy in do `*_COMP` đảm nhận | |
| `CLEARANCE_SUN_Z` | Sun (hub, chi?u Z) | +0.4 | Hub sun cách mặt gờ motor 0.4 mm để không cọ (hub tự thấp xuống 5.6) | – |
| `CLEARANCE_CAVITY_D` | N?p (h?c carrier) | +1.0 | Hốc carrier Ø57 cho đĩa Ø56 (hở 0.5 mỗi bên) | – |
| `CLEARANCE_CAVITY_TOP_Z` | N?p (tr?n h?c, Z) | +0.6 | Trần hốc cao hơn đĩa carrier (3 lớp) | – |
| `CLEARANCE_CARRIER_GAP_Z` | Carrier (cao ??, Z) | +0.6 | Carrier cao hơn mặt trên bánh răng (3 lớp) | – |
| `CLEARANCE_BOSS_BELOW_PLANET` | Boss plate (Z) | 0 | M?t boss th?p h?n ??y planet; 0 = boss cao 2 mm tr?n s?n, ch?m planet. T?ng ?? t?o khe | ? |

Danh sách `PRINT_PARTS` trong `common\common_calib.py` (`{"part_name": ..., "printable": True/False}`) chọn chi tiết nào được in. Chi tiết `printable = False` (mua sẵn / gia công, ví dụ planet kim loại) có mọi `*_COMP` = 0, tức đúng kích thước danh nghĩa. `CLEARANCE_TOOTH_WIDTH` / `CLEARANCE_TOOTH_HEIGHT` (backlash, độ cao răng) không đổi.

Quy tắc chỉnh: đổi **một** thông số, chạy `build_enviroment\build_all.py`, in thử một chi tiết nhỏ (vd. thử vòng 5 mm) trước khi in cả bộ.

## 4. Giả định cần kiểm tra

* Vật liệu **PLA** và chốt planet là **thép mua sẵn** (nếu in chốt, tăng `CARRIER_HOLE_COMP`).
* Độ co/giãn lỗ trên chỉ là kinh nghiệm chung, chưa hiệu chuẩn trên máy của bạn: in thử một tấm có các lỗ Ø5, 6, 8, 40, 60
  rồi đo để chỉnh các thông số tương ứng.
* Chiều dài chốt = `PIN_L` (15). Lỗ carrier sâu `PIN_HOLE_DEPTH` 4.4; chốt/ống lót vào `PIN_INSERT_DEPTH` = 4.4 − `PIN_END_BACKOFF` (0); ống lót 3/6x4.4.
* Nắp cao hơn mặt trên bearing `CAP_TOP_EXTRA` (1.7). Vành chắn bearing ở mặt trên nắp, rộng `CAP_LIP_W` (4), dày `CAP_LIP_T` (1.5), cách mặt trên bearing 0.2. Bearing nhét vào washer từ trên, cụm washer+bearing đẩy vào nắp từ dưới lên. Trục carrier cao hơn mặt nắp 2.5 (`CARRIER_SHAFT_EXTRA`).
* Khóa nắp–plate: 2 chốt chống xoay ở nắp, góc `LUG_KEY_ANGLES` (0°, 180°), cao `LUG_KEY_H` (0.65), cắm vào 2 khía tương ứng ở plate. Chốt là phần tai cắt bởi một dây cung ở phía +t (ngược chiều kim đồng hồ), dày `LUG_KEY_DEPTH` (2.75) tính từ mép tai vào; đầu phía trong chặn bởi vòng thân Ø75 (`lug_key_profile`). Mặt cong của chốt chính là mép tai (liền mạch, không dôi ra), mặt phẳng (dây cung) chặn xoay theo chiều kim đồng hồ khi nhìn từ trên xuống. Khía trên plate rộng hơn `PLATE_HOLE_COMP / 2` mỗi phía (mặt phẳng và phía thân), hở ra phía mép tai.
* Thành nắp tại vị trí vít M3 vẫn bằng 0 mm; counterbore lớn hơn (5.2) có thể hơi lẹm mép nắp.

* Vòng đệm tấm đế (`plate_washer`, **chỉ cho tầng xếp chồng**): thu lỗ plate từ Ø40.3 còn `PLATE_WASHER_BORE_D` (14 + bù lỗ) từ z = `PLATE_WASHER_Z0` (2.8) tới mặt gờ z8; trục carrier tầng dưới kết thúc ở z2.5. Đĩa Ø40 có 4 tai rộng 10, tới R21.2 (từ mặt ngoài đĩa tới đáy hốc 2 mm, đo ở cạnh bên tai), ngồi trên 4 gờ đỡ trong lỗ plate (0°, 90°, 180°, 270°, xa lỗ vít motor). Không lắp ở tầng gắn motor: đầu vít M3 bắt motor cấn vòng đệm và không siết được vít chặn sun. Khi xếp chồng, siết sun vào trục nối ở ngoài rồi luồn từ trên xuống.

## Tai bat vit nap / de (lugs)

4 vit M3 nam tren 4 tai tron ngoai vanh ring: `CAP_SCREW_PCD = 76` (vit o ban kinh 38 mm), `LUG_D = 10` mm (tai ra toi ban kinh 43 mm). Than tru van OD 75. Thanh quanh vit >= 5 mm. Sua 2 gia tri trong `common_calib.py` roi chay lai `build_all.py`.

## Assembly native / Exploded View
Xem [assembly_native.md](assembly_native.md). File: assembly_oilite.FCStd, assembly_bearing.FCStd (tự build bởi build_all.py).

## Tạo BOM.pdf
Mở FreeCAD (không bắt buộc), rồi chạy 1 lệnh:

    python build_enviroment\build_bom.py

- Kết quả: `BOM.pdf` (18 trang: BOM, hình tổng thể 2 biến thể đã ráp + bung lấy từ assembly, rồi mỗi chi tiết 1 trang). Mất khoảng 1 phút.
- Sau khi sửa kích thước/thông số: `python build_enviroment\build_bom.py --rebuild` (build lại model rồi tạo PDF).
- Trang 2 luôn có cả hình đã ráp và hình bung, cùng lấy từ assembly (Exploded View có sẵn, không cần `exploded_3d.FCStd`). `--exploded-included` / `--exploded-only` chỉ có ở `build_all.py`.
- Nếu FreeCAD chưa mở, script tự mở và tự đóng. Log: `build_enviroment\bom.log`.
- Sửa danh sách chi tiết, số lượng, loại (in/mua): bảng `PARTS` trong `build_bom.py`.
- Cần Python có `matplotlib`, `numpy`.

## Cài môi trường Python
Yêu cầu: FreeCAD 1.1 (cài riêng, bật FreeCADMCP RPC port 9875 nếu muốn build trong cửa sổ đang mở) và Python 3.9+. Các script chạy bằng `python` thường chỉ cần thư viện chuẩn; phần vẽ PDF dùng numpy, matplotlib (và pymupdf để xem trước PDF).

Chọn 1 trong 2 cách (chạy từ thư mục gốc dự án):

**venv**

    powershell -ExecutionPolicy Bypass -File build_enviroment\setup_venv.ps1
    .\.venv\Scripts\Activate.ps1

**conda**

    powershell -ExecutionPolicy Bypass -File build_enviroment\setup_conda.ps1
    conda activate planetary-reducer

Sau đó chạy `python build_enviroment\build_all.py` hoặc `python build_enviroment\build_bom.py` như trên. Danh sách gói nằm trong `build_enviroment\requirements.txt` (thêm gói mới vào đó); cả hai script đều đọc file này. Chạy lại script setup là an toàn. Lưu ý: script setup_conda.ps1 chưa được thử vì máy này chưa cài conda.
