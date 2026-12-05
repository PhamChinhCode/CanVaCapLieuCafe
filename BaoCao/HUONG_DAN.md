# Báo cáo đồ án (LaTeX)

**Biên dịch:** dùng **XeLaTeX**, chạy 2–3 lần để có mục lục và số hình.

- Overleaf: tải cả thư mục `BaoCao` lên dạng `.zip` → Menu → Compiler → **XeLaTeX** → Main document `main.tex`. Overleaf không có Times New Roman nên tự thay bằng TeX Gyre Termes (gần giống). Muốn đúng Times New Roman thì biên dịch trên Windows.
- Tectonic (đã có trên máy này, đã biên dịch thành công): mở PowerShell trong thư mục này, chạy `D:\ProgramData	ectonic	ectonic.exe main.tex`. Chỉ cần chạy một lần; lần đầu cần mạng để tải gói.
- Windows có MiKTeX hoặc TeX Live: chạy `xelatex main.tex` ba lần trong thư mục này.

| Tệp | Nội dung |
|---|---|
| `main.tex` | Tệp chính |
| `dinh_dang.tex` | Lề, phông, tiêu đề; **tên, mã SV, lớp, giảng viên, tháng ở cuối tệp** |
| `chuong/` | Bìa, phần đầu, 4 chương, kết luận, tài liệu, phụ lục |
| `hinh/` | Hình. Lưu đồ, sơ đồ khối, bố cục WinCC vẽ bằng `ve_hinh.py` |
| `ma_nguon/` | Chương trình SCL in ở Phụ lục A, và `kiem_tra_logic.py` để chạy thử logic trên máy tính |

**Chỗ phải bổ sung** hiện màu đỏ trong PDF. Tìm `\canbosung`, `\hinhcho`, `\trong` trong `chuong/`. Chèn ảnh thật: thay `\hinhcho{...}` bằng `\includegraphics[width=.8\textwidth]{ten_anh.jpg}`.
