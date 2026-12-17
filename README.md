# Skill-Byheu

Kho lưu trữ các **Agent Skills** cá nhân hóa, tối ưu hóa cho **tiếng Việt**, tiết kiệm token đầu vào và chuẩn hóa đầu ra cho Antigravity / AI Coding Agents.

---

## Tổng quan nhanh

<div align="center">

| Tên Skill | Chức năng chính |
| :--- | :--- |
| [`diagram-bh`](./Diagram-Bh/SKILL.md) | Vẽ sơ đồ UML 2.5, ERD 3NF, kiến trúc hệ thống, `.drawio`, HTML+SVG |
| [`epub-bh`](./Epub-Bh/SKILL.md) | Dịch truyện EPUB (Trung/Anh → Việt), thẩm định 10/10, đóng gói xuất bản |
| [`humanizer-bh`](./Humanizer-Bh/SKILL.md) | Khử văn phong AI, paraphrase giảm đạo văn, định dạng `.docx` học thuật |
| [`package-bh`](./Package-Bh/SKILL.md) | Đóng gói phiên chat (`Package.md`), quét file nặng, bảo vệ quota token |
| [`web-design-bh`](./WebDesign-Bh/SKILL.md) | Thiết kế giao diện web, `shadcn/ui` + Tailwind CSS, audit UI/UX |

</div>

---

## Chi tiết từng Skill

### 1. `Diagram-Bh` (`diagram-bh`)
&emsp;&emsp;\- **Mục đích:** Hợp nhất quy trình vẽ sơ đồ kỹ thuật chuẩn **UML 2.5**, **ERD 3NF**, **C4**, **BPMN**, **Robustness (BCE)**, **Swimlanes** và hơn 50 loại biểu đồ dữ liệu/kiến trúc.  
&emsp;&emsp;\- **Định tuyến định dạng thông minh:**  
&emsp;&emsp;&emsp;&emsp;a. **HTML + Inline SVG (editorial):** Mặc định cho Class Diagram, ERD, Sequence, State Machine, Architecture — kiểm soát tọa độ tuyệt đối, không lỗi dấu tiếng Việt khi xuất PDF/Word.  
&emsp;&emsp;&emsp;&emsp;b. **draw.io XML (`.drawio`):** Cho Use Case (Actor người que), Robustness BCE, Activity Swimlanes — mở chỉnh tay trực tiếp trên VS Code (`hediet.vscode-drawio`) hoặc draw.io.  
&emsp;&emsp;&emsp;&emsp;c. **Mermaid:** Cho sơ đồ cần quản lý dạng text/Git.  
&emsp;&emsp;\- **Điểm nổi bật:** Bắt buộc đầu ra tiếng Việt, lưới 4px/10px, 6 quy tắc đường nối trực giao (chống *Mermaid Slop*), tích hợp nguồn tham khảo (`cathrynlavery/diagram-design`, `Agents365-ai/drawio-skill`, `imxv/pretty-mermaid-skills`) để tự kiểm tra cập nhật.

### 2. `Epub-Bh` (`epub-bh`)
&emsp;&emsp;\- **Mục đích:** Hệ thống xử lý sách/truyện EPUB toàn diện gồm 3 chế độ:  
&emsp;&emsp;&emsp;&emsp;a. **Dịch EPUB (`translator`):** Tách HTML trước khi dịch (`xml.etree.ElementTree`), chạy Dynamic Sliding Pool (3–5 worker), kiểm duyệt Hán tự (`<= 50` ký tự), giữ nhất quán *xưng hô*, *cảnh giới*, *tông môn*.  
&emsp;&emsp;&emsp;&emsp;b. **Kiểm tra (`check-epub`):** Chạy `scripts/epub_audit.py`, đối soát số chương & trạng thái qua web, đánh giá văn phong và chấm điểm `/10`.  
&emsp;&emsp;&emsp;&emsp;c. **Đóng gói (`final-epub`):** Chuẩn hóa "Trang 1 luôn là Chương 1", viết hoa đầu dòng 100%, lọc rác quảng cáo, gắn tag `[Hoàn thành]` / `[Đang ra]` lên metadata và ruy-băng góc bìa qua `scripts/pack_final_epub.py`.  
&emsp;&emsp;\- **Script đi kèm:** `Epub-Bh/scripts/epub_audit.py`, `Epub-Bh/scripts/pack_final_epub.py`.

### 3. `Humanizer-Bh` (`humanizer-bh`)
&emsp;&emsp;\- **Mục đích:** Chuyển hóa văn bản AI thành văn phong tiếng Việt tự nhiên, giảm trùng lặp học thuật (Turnitin/DoIT) và xuất file Word (`.docx`) chuẩn thể thức báo cáo/tiểu luận/khóa luận.  
&emsp;&emsp;\- **4 chế độ:** `Human` (Anti-AI) | `Paraphrase` (giảm đạo văn) | `Format` (căn lề, font Times New Roman, thể thức học thuật) | `Toàn bộ`.  
&emsp;&emsp;\- **Tài liệu & Script đi kèm:** `references/` (`Anti-AI.md`, `Paraphrase.md`, `Formatting.md`) và `scripts/` (`create_docx.py`, `docx_paraphrase.py`).

### 4. `Package-Bh` (`package-bh`)
&emsp;&emsp;\- **Mục đích:** Đóng gói ngữ cảnh phiên chat thành file bàn giao `Package.md` để mở phiên mới mà không tốn lại token lịch sử, đồng thời bảo vệ quota 5h/tuần.  
&emsp;&emsp;\- **Tính năng chính:**  
&emsp;&emsp;&emsp;&emsp;a. `/package` (`đóng gói chat`, `nén ngữ cảnh`, `lưu phiên`): Tổng hợp mục tiêu, file đã sửa, quyết định kỹ thuật, bước tiếp theo và prompt khởi động phiên mới bằng tiếng Việt.  
&emsp;&emsp;&emsp;&emsp;b. `/package scan`: Chạy `scripts/scan_bloat.ps1` phát hiện thư mục nặng (`node_modules`, `dist`, `.venv`...) và file >500KB.  
&emsp;&emsp;&emsp;&emsp;c. 5 nguyên tắc tiết kiệm token (đọc file theo dải dòng, cắt gọn log terminal, ưu tiên `edit_file`, chọn model subagent nhẹ).

### 5. `WebDesign-Bh` (`web-design-bh`)
&emsp;&emsp;\- **Mục đích:** Hợp nhất kỹ thuật xây dựng giao diện web production-ready, định hướng thẩm mỹ, `shadcn/ui` + Tailwind CSS và bộ checklist audit UI/UX.  
&emsp;&emsp;\- **Nội dung chính:**  
&emsp;&emsp;&emsp;&emsp;a. Tránh "AI slop" (lạm dụng gradient tím/be, `rounded-2xl`, card lồng card, eyebrow thừa).  
&emsp;&emsp;&emsp;&emsp;b. Kỷ luật typography (tối đa 2 font, 3 bậc cỡ chữ thân bài, `tabular-nums`), bố cục mở đầu theo loại trang.  
&emsp;&emsp;&emsp;&emsp;c. Bộ **Web Interface Guidelines Audit** kiểm tra Accessibility, Focus, Forms, Hydration, Performance và Anti-patterns theo định dạng `file:line`.

---

## Cài đặt nhanh

Sao chép thư mục skill bạn muốn dùng vào thư mục global skills của Antigravity:

```powershell
# Ví dụ trên Windows
Copy-Item -Recurse ".\Diagram-Bh" "$env:USERPROFILE\.gemini\config\skills\diagram-bh"
```
