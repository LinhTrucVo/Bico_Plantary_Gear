# Assembly native của FreeCAD + Exploded View

Đơn vị: mm, độ (hệ SI), giống README chính.

## 1. Có gì

| File | Nội dung |
|---|---|
| `plantary_oilite_reducer\assembly_oilite.FCStd` | 21 chi tiết, 20 Fixed joint, 9 bước explode |
| `plantary_bearing_reducer\assembly_bearing.FCStd` | 29 chi tiết, 28 Fixed joint, 11 bước explode |

Mỗi chi tiết là một `App::Link` tới Body trong file part gốc. Sửa part rồi build lại thì assembly tự cập nhật. Motor được ground (cố định), các chi tiết khác gắn bằng Fixed joint với offset = vị trí lắp.

## 2. Build lại

Không cần làm tay. Chạy 1 lệnh như thường lệ (FreeCAD đang mở, MCP bật):

```
python D:\learn\freeCAD\plantary_reducer\build_enviroment\build_all.py
```

Hai bước `assembly oilite` / `assembly bearing` gọi `common\assembly_lib.py` (`build(variant)`).

## 3. Cách dùng Exploded View (native)

FreeCAD 1.1 **không có nút bật/tắt** như macro `Toggle_Explode`. Cách hoạt động:

1. Mở file `assembly_*.FCStd`, chuyển sang workbench **Assembly**.
2. Trong tree: `Assembly > Exploded_Views > Exploded_View`.
3. **Double-click** `Exploded_View` → mở task panel, các chi tiết bung ra.
4. Bấm **OK / Close** → các chi tiết về vị trí lắp.

Exploded View cũng được dùng trong TechDraw: tạo view từ assembly, chọn Exploded View, bản vẽ sẽ hiển thị trạng thái bung.

### Chỉnh các bước bung
- Mỗi `Move_layer_NN` là 1 bước: `References` = các chi tiết trong lớp, `MovementTransform` = dịch chuyển (z = lớp × 30 mm).
- Trong task panel: chọn chi tiết, kéo gizmo, hoặc dùng "Explode radially"; hoặc sửa số `MovementTransform` trong Property.
- Muốn đổi khoảng cách chung: sửa `GAP` (mm) trong `common\assembly_lib.py`, rồi build lại.
- Muốn đổi chi tiết thuộc lớp nào: sửa `part_table()` trong cùng file.

## 4. Tự tạo tay trong GUI
1. Tạo file Assembly mới, **Save** trước (bắt buộc trước khi link file ngoài).
2. `Insert Link` từng Body từ file part (Assembly > Insert Component).
3. Ground motor (Toggle Grounded), các chi tiết còn lại: Fixed joint hoặc đặt vị trí trực tiếp.
4. `Create Exploded View`, thêm từng bước Move.

## 5. Lưu ý
- Màu sắc lấy từ Body gốc (do script set `ShapeColor`), nên giữ đúng sau khi mở lại file.
- Gizmo của joint đã được ẩn; muốn xem, bật Visibility của joint trong tree.
- Pha ăn khớp bánh răng (gear mesh phase) chưa áp dụng trong 3D.
- Macro cũ dùng chung cho cả 2 variant: `common\Toggle_Explode.FCMacro` (mở `exploded_3d.FCStd` của variant cần xem rồi chạy macro để bung/thu gọn).
