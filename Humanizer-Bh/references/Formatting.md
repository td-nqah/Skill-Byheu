# Academic Formatting Standards (Internship Reports, Essays, Theses)

## 1. Page Setup & Body Text
- **Paper Size:** A4.
- **Margins:** Top 2 cm, Bottom 2 cm, Left 3 cm, Right 2 cm.
- **Font:** Times New Roman, 13 pt, black text throughout.
- **Alignment:** Justify for normal body paragraphs. Use 1 standard space between words; if long words/URLs cause "rivers of white", apply Condensed `0.3–0.5 pt` (`<w:spacing w:val="-6"/>` to `-10`).
- **Spacing:** Line spacing 1.3 (or 1.5 if not otherwise specified), Spacing Before 6 pt, After 6 pt.
- **Indentation:** First-line indent 1.27 cm (0.5 in) ONLY for normal body paragraphs; DO NOT indent headings, tables, captions, or notes.
- **Punctuation & Bullets:** Use hyphen (`-`), not `•`, `–`, or `—`. Bullet lines must use first-line indent (`first_line_indent = 1.27 cm`) with subsequent lines aligned to the left margin (`left_indent = 0 cm`); **NEVER use hanging indent**. Do not bold/italicize arbitrarily mid-paragraph.

## 2. Headings
- **Chapter Title:** 16 pt, ALL CAPS, bold.
- **Heading 1:** 14 pt, bold.
- **Heading 2:** 13 pt, bold.
- **Heading 3:** 13 pt, italic or bold.
- **Rules:** No trailing period at the end of headings; enable **Keep with next**; keep formatting consistent within the same level; use Word **Heading Styles** for automatic Table of Contents generation.

## 3. Tables & Figures
- **Tables:** White background (`#FFFFFF`), black borders (`#000000`) for all rows including the header; **NEVER apply background shading/fill to the header row or any table cells**, and do not use alternating row colors. When creating tables with `python-docx`, initialize `rows=1` for the header and use `add_row()` for each data row to avoid blank rows.
- **Table Captions:** Place **above** the table (e.g., `Bảng 1.1. Thống kê mẫu`).
- **Figure Captions:** Place **below** the figure (e.g., **Hình 1.1.** *Sơ đồ quy trình* — bold label, italic title).
- **Numbering:** Sequential by chapter, continuous, no duplicates.

## 4. Other Requirements & Workflow
- **Page Numbers:** Continuous, formatted according to each section's rules.
- **References:** Complete citations, consistently following either **APA** or **IEEE**.
- **Proofreading:** Check spelling, formatting, and layout before exporting the `.docx` file.
- **When creating a new `.docx` from pasted text:** Use `scripts/create_docx.py build <input.json> -o <output.docx>` (automatically applies A4, margins, Times New Roman 13pt, hyphen bullets without hanging indent, white tables, and runs Format QA).
- **Format QA:** Run `py "C:\Users\ADMIN\.gemini\config\skills\Humanizer-bh\scripts\create_docx.py" qa "<file.docx>"` on any generated/edited `.docx` to verify zero hanging indents, zero empty table rows, and zero table shading.
- **When given an existing `.docx` file:**
  1. List all detected issues (**location, issue, fix**) before editing.
  2. Export the result as a `.docx` file.
  3. Include a **verification checklist** confirming each item above is satisfied.
