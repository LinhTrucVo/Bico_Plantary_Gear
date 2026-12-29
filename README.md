# Hộp số hành tinh cho motor NEMA17 (in 3D)

## 1. Sản phẩm là gì?

Một **hộp số giảm tốc hành tinh** gắn trực tiếp lên motor bước NEMA17 (42x40 mm), gần như toàn bộ chi tiết in 3D (FDM, PLA/PETG).

- Tỉ số truyền **4.5 : 1** (sun 16 răng, planet 20 răng, ring 56 răng, 3 planet; ring đứng yên, trục ra là carrier).
- Mô-đun bánh răng 1, vỏ ngoài Ø65, trục ra Ø40.
- Có **2 phiên bản** (chỉ khác ổ đỡ của trục ra và các planet):

| Phiên bản | Thư mục | Ổ đỡ |
|---|---|---|
| Oilite | `plantary_oilite_reducer` | ống lót đồng (bạc đồng) |
| Bearing | `plantary_bearing_reducer` | vòng bi 6908 và 693 |

- Chi tiết dùng chung nằm trong `common\` (tấm đế, ring, nắp, sun, planet, carrier...).
- Xếp chồng nhiều tầng: mỗi tầng phía trên lắp thêm 1 `plate_washer` (vòng đệm lỗ Ø14 trong tấm đế, đỡ planet). Tầng gắn motor không lắp.
- Chi tiết mua thêm: vòng bi / bạc đồng, chốt thép, 4 bulong M3x35 và 4 đai ốc M3, 4 vít M3x8 (tấm đế → motor), 2 vít chặn sun M3x10 (xem BOM.pdf).

## 2. Lấy sản phẩm ở đâu?

Đã build sẵn, mở bằng **FreeCAD 1.1**:

| Muốn gì | File |
|---|---|
| Xem cả bộ đã lắp | `plantary_oilite_reducer\assembly_oilite.FCStd`, `plantary_bearing_reducer\assembly_bearing.FCStd` |
| Danh sách chi tiết, số lượng, hình ráp / bung, bản vẽ 2D từng chi tiết | `BOM.pdf` |
| Từng chi tiết 3D để in | `common\*.FCStd` (chung) và các `.FCStd` trong thư mục từng phiên bản |
| Hình bung (exploded) có màu | `exploded_3d.FCStd` trong thư mục phiên bản (cần build với `--exploded-included`) |

Để in: mở file chi tiết trong FreeCAD, chọn thân (Body) rồi xuất STL bằng *File > Export*. Repo hiện chưa có script xuất STL tự động.

## 3. Có thể tùy chỉnh gì?

Mọi thông số nằm trong `common\common_calib.py` (riêng từng phiên bản: `oilite_calib.py` / `bearing_calib.py`). Đơn vị là mm.
Khuyến khích tùy chỉnh bằng AI để cho kết quả đầy đủ, chính xác và tối ưu hơn.

| Muốn chỉnh | Sửa ở đâu |
|---|---|
| **Chi tiết nào sẽ in, chi tiết nào mua sẵn** (chi tiết mua sẵn lấy đúng kích thước, không bù) | `PRINT_PARTS`: đặt `printable` True/False |
| **Độ chặt / lỏng của mối lắp** (theo máy in của bạn) | `HOLE_COMP` (bù lỗ, mặc định +0.15) và `CONTOUR_COMP` (bù biên ngoài, mặc định 0). Một số chi tiết có giá trị riêng, dạng `<TÊN>_HOLE_COMP` / `<TÊN>_CONTOUR_COMP` |
| **Khe hở chủ ý** (khe Z giữa các chi tiết quay, khoang carrier, backlash răng) | các biến `CLEARANCE_*` |
| **Số răng, mô-đun** | `SUN_GEAR_NUM`, `PLANET_GEAR_NUM`, `RING_GEAR_NUM`, `GEAR_MODULE` (đổi số răng thì phải kiểm tra lại kích thước ring, carrier) |
| **Chiều cao bánh răng, độ dày tấm đế / nắp** | `SUN_GEAR_HEIGHT_MM`, `PLANET_GEAR_HEIGHT_MM`, `RING_GEAR_HEIGHT_MM`, `PLATE_FLOOR_T`... |
| **Vị trí và loại vít giữ nắp** | `CAP_SCREW_PCD`, `LUG_D`, `CAP_SCREW_L` |
| **Lưới lỗ bắt mặt bích NEMA23 trên tấm đế** (4 lỗ M3, đầu vít chìm dưới đáy ổ ring) | `NEMA23_HOLE_PITCH` |
| **Chốt rời chống xoay ring** (rãnh ở tấm đế và ring) | `RING_KEY_W`, `RING_KEY_D`, `RING_KEY_ANGLE` |
| **Motor / trục ra có mặt vát**: in thêm `shaft_flat_key` (2 cái) lắp vào rãnh lỗ sun và carrier | `SHAFT_FLAT_SIZE`, `BORE_KEY_ANGLE` |

Bảng giải thích từng thông số bù: [docs/reference.md](docs/reference.md).

**Nên làm khi lần đầu in:** in thử một tấm có các lỗ Ø5, 6, 8, 40, 60 (hoặc một vòng ring), đo, rồi chỉnh `HOLE_COMP` cho khớp máy rồi mới in cả bộ.

## 4. Cập nhật sau khi sửa thông số (build)

Cần: FreeCAD 1.1 và Python 3.9+. Cài môi trường một lần:

    powershell -ExecutionPolicy Bypass -File build_enviroment\setup_venv.ps1
    .\.venv\Scripts\Activate.ps1

Sau mỗi lần sửa thông số, chạy từ thư mục gốc dự án:

    python build_enviroment\build_all.py

- Mất khoảng 40 giây đến vài phút. Dòng cuối `BUILD_RESULT OK` nghĩa là thành công; lỗi sẽ hiện traceback. Log ở `build_enviroment\build.log`.
- FreeCAD không ở đường dẫn mặc định: đặt `$env:FREECAD_EXE="D:\FreeCAD\bin\FreeCAD.exe"`.
- Muốn thêm hình bung: thêm cờ `--exploded-included`.
- Muốn cập nhật `BOM.pdf`: `python build_enviroment\build_bom.py --rebuild` (đóng BOM.pdf trước khi chạy).

Chi tiết (cờ build, bố cục file, môi trường conda): [docs/reference.md](docs/reference.md).

## 5. Cấu trúc thư mục

| Thư mục | Nội dung |
|---|---|
| `common\` | Thông số chung, code dựng 3D / 2D / assembly, các chi tiết dùng chung |
| `plantary_oilite_reducer\`, `plantary_bearing_reducer\` | Chi tiết riêng và assembly từng phiên bản |
| `build_enviroment\` | Script build, BOM, cài môi trường |
| `docs\` | Tài liệu tham khảo |

Dùng AI để sửa thiết kế: xem quy tắc tại [AGENTS.md](AGENTS.md).
