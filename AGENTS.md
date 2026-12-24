# AGENTS.md - plantary_reducer

Hộp số hành tinh cho NEMA17, thiết kế bằng FreeCAD 1.1.1, in FDM. Hai phiên bản: `plantary_oilite_reducer` (ống lót đồng) và `plantary_bearing_reducer` (vòng bi). Chi tiết dùng chung nằm trong `common\`. Xem `README.md` (giới thiệu) và `docs\reference.md` (bảng chi tiết).

## Tiếp nhận và xử lý yêu cầu customize
README.md là tài liệu cho người mới (sản phẩm, thông số chỉnh được, cách build, lấy sản phẩm). File này chỉ chứa luật và phong cách làm việc. Bảng chi tiết compensation ở `docs\reference.md`.

Khi nhận một yêu cầu thay đổi:
1. Xác định đây là đổi **thông số** (sửa `*_calib.py`) hay đổi **hình dạng** (sửa `parts_bodies.py` và bản vẽ 2D). Không hard-code số ở nơi khác.
2. Nếu thiếu số liệu (kích thước, vị trí, loại chi tiết) thì hỏi. Số ước lượng từ ảnh phải nói rõ là ước lượng.
3. Chỉ làm đúng yêu cầu, không tự sửa thêm. Thấy vấn đề khác thì báo, không tự sửa.
4. Sau khi sửa: build lại, kiểm tra `BUILD_RESULT OK` và chi tiết bị ảnh hưởng có `valid`, không `Invalid`/`Error`.
5. Cập nhật tài liệu liên quan: README nếu đổi thông số người dùng chỉnh được, `docs\reference.md` nếu đổi quy tắc bù, file này nếu đổi quy ước.

Phong cách giao tiếp:
- Người dùng nói tiếng Việt. Trả lời ngắn gọn, bằng tiếng Việt.
- Không chắc thì hỏi, đừng đoán.
- Trước khi hỏi bằng form, viết rõ từng lựa chọn và đánh đổi của nó trong câu trả lời.
- Nói rõ điều gì chưa kiểm tra.

## Build
- `python build_enviroment\build_all.py` build thường.
- `--exploded-included` build thêm exploded view. `--exploded-only` chỉ build exploded.
- Thành công khi in `BUILD_RESULT OK` (khoảng 35 s). Đọc output để tìm `Invalid`/`Error`.
- `build_enviroment\build_bom.py` (~70 s) lỗi PermissionError nếu `BOM.pdf` đang mở trong Foxit; nhờ người dùng đóng file.
- Điều khiển FreeCAD qua neka-nat/freecad-mcp (XML-RPC `localhost:9875`).

## Cấu trúc code
- `common\common_calib.py`: mọi tham số dùng chung, quy tắc bù, `PRINT_PARTS`. Không hard-code kích thước ở nơi khác.
- `plantary_*\*_calib.py`: kích thước riêng từng variant.
- `common\parts_bodies.py`: dựng thân 3D. `common\common_2d_sketch.py`, `*_2d_sketch.py`: bản vẽ 2D.
- `common\assembly_lib.py`: assembly. `common\explode_body.py`: exploded view. `build_enviroment\build_bom.py`: BOM.
- Thêm chi tiết mới thì phải đủ: 3D, 2D (trang đánh số mới), assembly, exploded, BOM.

## Quy tắc bù kích thước (compensation, như slicer)
- Kích thước danh nghĩa là kích thước lắp ghép thật (trục 5, vòng bi 60, ring 65...).
- `HOLE_COMP` cộng vào đường kính lỗ, `CONTOUR_COMP` cộng vào đường kính ngoài (contour). Chi tiết không có lỗ (ví dụ chốt) chỉ có contour compensation.
- Mỗi chi tiết dùng mặc định toàn cục (`HOLE_COMP` = 0.15) trừ khi có giá trị riêng (override).
- Phần bù nằm ở **mặt trong của chi tiết bên ngoài**: gap = hole comp của chi tiết ngoài trừ contour comp của chi tiết trong.
- `PRINT_PARTS` là danh sách `{part_name, printable}`, xếp từ dưới lên (plate, ring, gear...), kèm chú thích tiếng Việt. Chi tiết `printable=False` thì mọi compensation bằng 0 (đúng kích thước mua sẵn).
- Chi tiết mới phải có mục trong `PRINT_PARTS` và dùng `_comp(part_name, giá_trị)`.
- `CLEARANCE_*` (khe Z, khoang carrier, backlash răng) chỉ dành cho khe hở chủ ý, không bị `PRINT_PARTS` ảnh hưởng. Mọi lo lắng lắp kẹt do máy in phải dùng `*_COMP`, không thêm DELTA/CLEARANCE mới. Lỗ ren (`SELF_TAP_D`, `SUN_TAP_D`) là size mũi khoan danh nghĩa.

## Quy ước thiết kế
- Mặt trong của nắp là mặt trơn Ø65 + compensation (dễ in). Phần chặn ring, vòng bi nằm ở vòng đệm nắp (`cap_washer`).
- Bulong nắp M3x35 (M3x32 không chạm tới đai ốc). Hốc lục giác đai ốc M3 nằm dưới 4 tai plate: 5.5 + `PLATE_HOLE_COMP` hai cạnh, sâu 2.4 + 0.2.
- Chống xoay ring: ring có rãnh trụ tròn (`RING_KEY_*`), chốt trụ tương ứng nằm ở **plate** (không phải cap), cao bằng phần ring nằm trong plate (6 mm).
- Exploded view: vòng bi, vòng đệm, ống lót lắp từ trên xuống nên nằm phía trên nắp.
- Bản vẽ 2D: đánh số ghi chú theo `<trang>.<số>` (ví dụ 1.31, 13.01), không được trùng số.

## Chưa giải quyết
- mặt tiếp xúc của plate với planet gear, nâng độ cao từ 1.4mm lên 2mm, với tham số del ta để có thể tự điều chỉnh thêm
- điều chỉnh độ sâu lỗ của carrier để lắp pin từ 4.5mm thành 4.4mm, các thành phần lắp vào lỗ này tương ứng giảm độ cao đi 1mm từ đáy lỗ mắt dưới của carrier
- tăng độ dày từ mặt trên của nắp thêm 1mm, sau đó tạo 1 vành rộng 2mm dày 0.8mm để chặn vòng bi, 
- tăng độ dày của carrier từ mặt trên thêm 2mm
- hiện tại, khi đặt nắp lên plate khá trơn, chọn 2 tai của nắp và plate để tạo gap nhỏ ở vành tai của plate, và ở nắp nhô ra 1 thanh tương ứng để gá lại ko bị trượt
- Vòng đệm nắp chỉ ép chặt, chưa khóa cơ khí giống ring với plate, chọn 2 tai đổi xứng, tạo rãnh ở plate và khấc ở nắp để có thể chặn chống trượt
- `plate_front` chưa có nét đứt hốc đai ốc.
- Chưa có mô phỏng quay/va chạm bánh răng (FreeCAD Assembly không có kiểm tra va chạm động).
