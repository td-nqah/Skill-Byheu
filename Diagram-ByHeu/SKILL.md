---
name: diagram-bh
description: Tổng hợp phương pháp thiết kế và xuất sơ đồ kỹ thuật chuẩn UML 2.5, ERD, kiến trúc hệ thống và wireframe cho báo cáo/tài liệu tiếng Việt. Tự động chọn định dạng tối ưu (HTML + inline SVG, draw.io XML, hoặc Mermaid) tùy theo loại sơ đồ để đảm bảo sắc nét, không lỗi font/chồng chữ và dễ chỉnh sửa. Kích hoạt khi người dùng yêu cầu vẽ sơ đồ UML, ERD, kiến trúc hệ thống, luồng nghiệp vụ hoặc wireframe.
---

# Diagram Design by Heu (`diagram-design-byheu`)

Skill tổng hợp quy trình chọn công cụ, định dạng và tiêu chuẩn trình bày cho mọi loại sơ đồ kỹ thuật (đặc biệt tối ưu cho báo cáo phân tích thiết kế hệ thống OOAD / UML 2.5 bằng tiếng Việt).

## 1. Bảng định tuyến định dạng theo loại sơ đồ

Trước khi vẽ, luôn chọn đúng định dạng đầu ra phù hợp với bản chất sơ đồ:

| Loại sơ đồ | Định dạng khuyên dùng | Lý do & Tiêu chuẩn |
| :--- | :--- | :--- |
| **Class Diagram** (Miền & Chi tiết), **ERD** (CSDL 3NF), **Sequence Diagram**, **State Machine**, **Screen Flow**, **Kiến trúc 3 tầng / Deployment** | **HTML + Inline SVG** *(phong cách editorial)* | Kiểm soát tọa độ tuyệt đối, không bị vỡ khung hoặc chồng chữ tiếng Việt khi xuất PDF/Word, dễ nhúng bảng màu & typography đồng bộ. |
| **Use Case Diagram**, **Actor Generalization**, **Robustness (BCE)**, **Activity Diagram (Swimlanes)** | **draw.io XML (`.drawio`)** *(hoặc SVG chuẩn UML)* | Có sẵn ký hiệu chuẩn UML 2.5 (Actor người que, `<<boundary>>`, `<<control>>`, `<<entity>>`, làn Swimlane) và cho phép người dùng mở bằng draw.io để kéo thả chỉnh tay. |
| **Sơ đồ cần quản lý bằng text/Git** (Sequence, Class, State, ERD viết nhanh) | **Mermaid** *(kèm theme tùy chỉnh)* | Gọn nhẹ, dễ diff trên Git, phù hợp khi cần sinh nhanh nhiều biến thể từ văn bản đặc tả. |

## 2. Nguyên tắc thiết kế bắt buộc (Chống "Mermaid Slop")

1. **Tiếng Việt & Typography:**
   - Luôn khai báo font hỗ trợ tiếng Việt đầy đủ (ví dụ: `Inter`, `Segoe UI`, `Roboto`, hoặc `Times New Roman` cho tài liệu học thuật).
   - Đặt `padding` và `viewBox` dư tối thiểu 16-24px quanh nhãn để không bao giờ bị cắt chữ hoặc đè đường nối.
2. **Bố cục & Đường nối:**
   - Ưu tiên đường nối trực giao (orthogonal) hoặc đường cong mượt có điểm neo rõ ràng; tránh cắt chéo qua hộp nội dung.
   - Giữ độ tương phản cao (chữ đen/xám đậm trên nền trắng hoặc nền nhạt trung tính), hạn chế bóng đổ nặng (drop shadow) gây rối mắt khi in ấn.
3. **Chuẩn UML 2.5 & CSDL:**
   - **Class / ERD:** Ghi rõ phạm vi truy cập (`-`, `+`, `#`), kiểu dữ liệu, khóa (`PK`, `FK`, `unique`) và bản số (`1`, `0..*`, `1..*`).
   - **Sequence:** Phân biệt rõ nét liền (gọi đồng bộ) và nét đứt (phản hồi), dùng đúng khung kết hợp (`alt`, `opt`, `loop`).
   - **Robustness BCE:** Tuân thủ nghiêm ngặt quy tắc kết nối: Actor chỉ nối Boundary; Boundary chỉ nối Actor và Control; Entity chỉ nối Control.

## 3. Quy trình thực hiện

1. **Xác định loại sơ đồ & mục đích** (in báo cáo Word/PDF hay chỉnh sửa tiếp trên draw.io/Git).
2. **Chọn định dạng** theo Bảng 1 (mặc định ưu tiên **HTML + Inline SVG** nếu không có yêu cầu khác).
3. **Sinh mã sơ đồ hoàn chỉnh** (self-contained, mở được trực tiếp trên trình duyệt hoặc import vào draw.io).
4. **Kiểm tra chéo:** Đảm bảo đủ tác nhân, lớp, thông điệp, khóa ngoại và không có lỗi chính tả tiếng Việt trước khi bàn giao.

## 4. Nguồn tham chiếu & Quy trình kiểm tra cập nhật

Skill này tổng hợp tinh hoa từ 3 kho mã nguồn mở sau:
1. `https://github.com/cathrynlavery/diagram-design` (HTML + Inline SVG, thiết kế editorial, bảng màu & typography)
2. `https://github.com/Agents365-ai/drawio-skill` (`.drawio` XML, ký hiệu UML 2.5 đặc thù, Swimlanes)
3. `https://github.com/imxv/pretty-mermaid-skills` (Mermaid themes & render SVG/PNG cục bộ)

**Khi người dùng hỏi *"có bản cập nhật chưa"* hoặc *"update skill diagram-bh"*:**
1. Dùng `search_web` kiểm tra các commit/release mới nhất của cả 3 repository trên.
2. Đối chiếu các tính năng, quy tắc layout, loại sơ đồ hoặc theme mới với nội dung hiện tại trong `SKILL.md`.
3. Tóm tắt các điểm mới cho người dùng và cập nhật trực tiếp vào `diagram-bh/SKILL.md` (cũng như đồng bộ lên repo `Skill-Byheu` nếu được yêu cầu).
