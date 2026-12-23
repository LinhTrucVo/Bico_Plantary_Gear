# AGENTS.md - plantary_reducer

Hộp số hành tinh cho NEMA17, thiết kế bằng FreeCAD 1.1.1, in FDM. Hai phiên bản: `plantary_oilite_reducer` (ống lót đồng) và `plantary_bearing_reducer` (vòng bi). Chi tiết dùng chung nằm trong `common\`. Xem `README.md` để biết mô hình và bảng kích thước.

## Cách làm việc với người dùng
- Người dùng nói tiếng Việt. Trả lời ngắn gọn, bằng tiếng Việt.
- Không chắc thì hỏi, đừng đoán. Không tự thay đổi ngoài yêu cầu.
- Trước khi hỏi bằng form, viết rõ từng lựa chọn và đánh đổi của nó trong câu trả lời.
- Sau mỗi thay đổi: build lại, kiểm tra, rồi commit (kèm trailer `Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>`).
- Khi đổi kích thước hoặc quy tắc, cập nhật README liên quan.

## Build
- `python build_enviroment\build_all.py` build thường.
- `--exploded-included` build thêm exploded view. `--exploded-only` chỉ build exploded.
- Thành công khi in `BUILD_RESULT OK` (khoảng 35 s). Đọc output để tìm `Invalid`/`Error`.
- `build_enviroment\build_bom.py` (~70 s) lỗi PermissionError nếu `BOM.pdf` đang mở trong Foxit; nhờ người dùng đóng file.
- FreeCAD được script mở sẵn hoặc điều khiển qua FreeCADMCP (XML-RPC `localhost:9875`).
- Windows, PowerShell 5.1. Dùng đường dẫn tuyệt đối khi sửa file bằng .NET.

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
- Mối ghép tĩnh (plate-ring, cap-washer, washer-vòng bi...): gap chỉ 0.15 mm. Phần bù nằm ở **mặt trong của chi tiết bên ngoài**: gap = hole comp của chi tiết ngoài trừ contour comp của chi tiết trong.
- `PRINT_PARTS` là danh sách `{part_name, printable}`, xếp từ dưới lên (plate, ring, gear...), kèm chú thích tiếng Việt. Chi tiết `printable=False` thì mọi compensation bằng 0 (đúng kích thước mua sẵn).
- Chi tiết mới phải có mục trong `PRINT_PARTS` và dùng `_comp(part_name, giá_trị)`.
- Gap chức năng (`DELTA_*`: pilot, khe Z, M3...) không phải compensation máy in, giữ riêng. `DELTA_TOOTH` (backlash) không bị `PRINT_PARTS` ảnh hưởng.

## Quy ước thiết kế
- Chiều cao ống lót carrier, nắp và vòng đệm nhựa: 12 mm, bằng vòng bi 6908.
- Mặt trong của nắp là mặt trơn Ø65 + compensation (dễ in). Phần chặn ring, vòng bi nằm ở vòng đệm nắp (`cap_washer`).
- Bulong nắp M3x35 (M3x32 không chạm tới đai ốc). Hốc lục giác đai ốc M3 nằm dưới 4 tai plate: 5.5 + `PLATE_HOLE_COMP` hai cạnh, sâu 2.4 + 0.2.
- Exploded view: vòng bi, vòng đệm, ống lót lắp từ trên xuống nên nằm phía trên nắp. Đai ốc M3 chỉ tụt 5 mm khỏi mặt dưới plate.
- Bản vẽ 2D: đánh số ghi chú theo `<trang>.<số>` (ví dụ 1.31, 13.01), không được trùng số.

## Chưa giải quyết
- Chưa tái hiện được lỗi Access violation trong exploded view.
- `setup_conda.ps1` chưa test.
- Vòng đệm nắp chỉ ép chặt, chưa khóa cơ khí.
- Chưa có mô phỏng quay/va chạm bánh răng (FreeCAD Assembly không có kiểm tra va chạm động).
- `plate_front` chưa có nét đứt hốc đai ốc.
