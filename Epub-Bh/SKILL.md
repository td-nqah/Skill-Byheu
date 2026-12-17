---
name: epub-bh
description: "All-in-one EPUB processing engine with 3 modes: (1) Translate CN/EN EPUB novels to natural Vietnamese using Dynamic Sliding Pool & HTML stripping; (2) Audit EPUB quality to 10/10 publishing standards; (3) Pack/finalize EPUB or TXT with cover ribbon tagging ([Hoàn thành]/[Đang ra]). Triggers on EPUB/TXT files or requests: dịch epub, kiểm tra epub, check epub, đóng gói epub, txt sang epub."
---

# EPUB-BH (`epub-bh`)

> **MANDATORY OUTPUT LANGUAGE RULE:**
> Instructions are in English to minimize input tokens, but **ALL outputs** (translated chapters, chapter titles, QA audit reports, metadata, cover status tags, and user-facing prompts) **MUST be in natural Vietnamese** (tiếng Việt chuẩn, mượt mà, không văn phong convert máy móc).

---

## 0. Smart Gate — Mode Routing

- **Auto-execute:** Route immediately on clear user intent:
  - *"dịch epub"* -> **Mode 1**
  - *"kiểm tra / check epub"* -> **Mode 2**
  - *"đóng gói / làm hoàn chỉnh / txt sang epub"* -> **Mode 3**
  - *"dịch rồi đóng gói"* -> **Mode 1 -> Mode 3 -> Mode 2**
- **Clarify when ambiguous:** If the user only drops a file without instructions, ask concisely in Vietnamese:
  > *"Bạn muốn xử lý file EPUB này theo chế độ nào?*
  > *1. **Dịch** (dịch truyện tiếng Trung/Anh sang tiếng Việt)*
  > *2. **Kiểm tra** (thẩm định lỗi kỹ thuật, mục lục, văn phong chuẩn 10/10)*
  > *3. **Đóng gói** (chuẩn hóa, làm sạch rác, ghép bìa & xuất bản 10/10)*
  > *4. **Toàn bộ** (Dịch -> Đóng gói -> Kiểm tra)"*

---

## 1. 10/10 EPUB Publishing Standards

1. **Trang 1 luôn là Chương 1:** `spine` in `content.opf` starts directly at Chapter 1; strip `cover.xhtml`, `titlepage.xhtml`, and scraper intro pages.
2. **Mục lục TOC 100% có tên chương:** Complete `toc.ncx` (EPUB 2) and `nav.xhtml` (EPUB 3). For untitled chapters, summarize the chapter content in Vietnamese inside quotes (e.g., `Chương 660: "Cực Dương Bùng Phát"`).
3. **Viết hoa đầu dòng 100%:** Every `<p>` (including after `-`, `—`, `"`, `“`, `<i>`) must start with an uppercase letter.
4. **Lọc sạch rác & lặp tiêu đề:** Strip end-of-chapter ads (`新书...求支持`, `(本章完)`, `(Cầu hoa tươi...)`, `(Cầu nguyệt phiếu...)`), pirate watermarks, and `<p>` duplicating `<h2>`.
5. **Metadata & Cover Sync:** Apply `[Hoàn thành]` (red ribbon) or `[Đang ra]` (blue ribbon) consistently to `<dc:title>`, `<dc:subject>`, filename, and cover corner ribbon. Default output path: `C:\Users\ADMIN\Documents\E_Book\[Tên Truyện] [Hoàn thành].epub`.

---

## 2. Mode 1: Translate EPUB (`translator`)

- **Strip HTML before translating:** Use Python to extract plain text (`plain_text/ch_{i}.txt`). Never send raw HTML/XML to the model; re-inject translated text into the original XHTML skeleton.
- **Safe XML parsing:** Use `xml.etree.ElementTree` (never regex on large XML/NCX) to prevent Catastrophic Backtracking.
- **Dynamic Sliding Pool (`CONCURRENCY_LIMIT = 3–5`):** An idle worker immediately pulls the next item from `todo_queue`; 90–120s per-chapter timeout (re-queue on failure); verify progress directly on disk (`translated_text/ch_*.txt`).
- **Quota-saving model cascade:** Prefer `flash_lite` -> fallback `flash` -> final fallback `4 hydrogen low`.
- **Hanzi Audit:** `len(re.findall(r'[\u4e00-\u9fff]', text)) <= 50`. If exceeded, re-queue for re-translation.
- **Vietnamese Prose & Consistency:** Maintain a shared glossary for character names, realms/levels (*cảnh giới*), sects (*tông môn*), and skills (*công pháp*); keep *xưng hô* (pronouns: *hắn/ta/ngươi/huynh/đệ/tiền bối*) consistent with genre (*tiên hiệp*, *đô thị*, *kiếm hiệp*); avoid stiff raw *convert* phrasing.

---

## 3. Mode 2: Audit EPUB (`check-epub`)

1. Run technical audit script:
   ```powershell
   py C:\Users\ADMIN\.gemini\config\skills\epub-bh\scripts\epub_audit.py "<duong_dan_file_epub>"
   ```
2. Use `search_web` to verify actual total chapter count and completion status (`Hoàn thành` / `Đang ra`).
3. Sample 2–3 dialogue/action passages to evaluate Vietnamese prose, *xưng hô*, terminology, and font/spelling errors.
4. Output a 4-part Vietnamese QA report: **Tổng quan kỹ thuật** -> **Đối soát độ đầy đủ** -> **Đánh giá văn phong** -> **Điểm đánh giá (`/10`) & khuyến nghị**.

---

## 4. Mode 3: Pack Final EPUB (`final-epub`)

1. Check cover image (use user-supplied image or prompt user if missing).
2. Verify book title, author, and status (`Hoàn thành` / `Đang ra`).
3. Run packing script:
   ```powershell
   py C:\Users\ADMIN\.gemini\config\skills\epub-bh\scripts\pack_final_epub.py "<duong_dan_file_vao>" --output "C:\Users\ADMIN\Documents\E_Book\<Ten_Truyen> [Hoàn thành].epub" --cover "<duong_dan_anh_bia>" --title "<Ten_Truyen>" --author "<Tac_Gia>" --status "Hoàn thành"
   ```
4. Re-run `epub_audit.py` to confirm `validation_warnings: []`, `cover_status: OK`, `first_page_is_ch1: True`, then deliver the final file path.

---

## 5. Reference Sources & Auto-Update

- **Canonical Repo:** `https://github.com/td-nqah/Skill-Byheu/tree/main/Epub-Bh`
- **Local Scripts:** `scripts/epub_audit.py`, `scripts/pack_final_epub.py`
