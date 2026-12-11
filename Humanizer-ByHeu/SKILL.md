---
Name: humanizer-bh
Description: "Use when the user asks to humanize AI text, academically paraphrase Vietnamese text/Word (.docx) files to reduce Turnitin/DoIT plagiarism, or format academic Word documents (BCTT, Tiểu luận, Khóa luận). ALWAYS automatically activate Mode 3 (Academic Format) whenever the requested output is a Word, .docx, or .txt document."
---

# Humanizer: Anti-AI Writing, Academic Paraphrasing & Word (.docx) Engine

## 0. SMART GATE — ASK ONLY WHEN AMBIGUOUS

- **When to use:** Activate when the user requests humanizing, paraphrasing, reducing plagiarism (`giảm đạo văn`, `giảm trùng lặp Turnitin`), or creating/formatting/processing a Word (`.docx`) / `.txt` document.
- **Direct Execution (Skip Gate):** If the user explicitly specifies a mode OR their intent is unambiguous from clear keywords (e.g., *"đỡ giống AI"* → Mode 1; *"giảm đạo văn/Turnitin"* → Mode 2; *"căn lề/thể thức/định dạng"* → Mode 3; *"paraphrase + thể thức + humanizer"* → Mode 4), proceed directly with that mode.
- **Ambiguous Request (Ask First):** If the request is vague (e.g., only sending text/file with *"sửa giúp tôi"*), **DO NOT run any tool, DO NOT write any script, and DO NOT create/edit any file yet**. Immediately reply and ask:
  > *"Bạn muốn đầu ra như thế nào?*
  > *1. **Human** (viết lại tự nhiên, tránh AI detection)*
  > *2. **Paraphrase** (giảm đạo văn / trùng lặp học thuật)*
  > *3. **Format** (định dạng chuẩn học thuật BCTT, Tiểu luận, Khóa luận)*
  > *4. **Toàn bộ** (kết hợp Human + Paraphrase + Format)"*

## 1. CORE LAWS (ALWAYS APPLY)

- **Output Language:** Natural, idiomatic Vietnamese (unless instructed otherwise).
- **Factual Integrity:** Never invent numbers, dates, citations, or personal claims. Preserve 100% of existing numbers, dates, proper nouns, and citations verbatim during paraphrasing.
- **Existing `.docx` Preservation:** When paraphrasing/editing an existing `.docx`, preserve original layout, styles, headings, tables, figures, equations, and footnotes by default (unless Mode 3/4 or `--normalize-format` is requested).
- **Missing Citations:** If the source text includes statistics, claims, or referenced ideas **without a citation**, proactively remind the user to add the source — never fabricate citations.

## 2. EXECUTION MODES & REFERENCES

Read ONLY the reference file(s) needed for the selected mode:

1. **Mode 1 — Human (Anti-AI Writing):**
   - Apply the 8 Turnitin pattern-breaking methods + Macro/Micro Style Purge + Anti-AI Audit Pass.
   - Read `references/Anti-AI.md` for register profiles, patterns, banned AI buzzwords, and examples.

2. **Mode 2 — Academic Paraphrase (Plagiarism Reduction):**
   - **5 Core Techniques (combine simultaneously):**
     1. *Axis Shifting:* Active ↔ passive voice; fronting objects or adverbials.
     2. *Part-of-Speech Conversion:* Nominalization ↔ verbs/adjectives.
     3. *Sentence Type Variation:* Affirmative ↔ rhetorical/negative where academically appropriate (do not overuse).
     4. *Academic Synonym Substitution:* Context-accurate synonyms while keeping technical terms and numbers intact.
     5. *Sentence Splitting / Merging:* Break any consecutive overlap of `>= 6` words (exempt fixed document titles, legal/historical slogans, and direct quotes wrapped in `"..."` or `'...'`).
   - **Strict Invariants:** Preserve 100% of original meaning, match verbs to evidence (no overclaiming), and apply the AI filter (`references/Anti-AI.md`).
   - **Chat Response Format:** For each paragraph sent in chat, return:
     - **(a) Bản viết lại:** Paraphrased paragraph.
     - **(b) Ghi chú ngắn:** Techniques applied and where.
     - **(c) Những chỗ cần bổ sung nguồn & Xác nhận ý nghĩa:** Note missing citations (if any) and confirm 100% preservation of meaning/data/terms.
   - **For `.docx` files:** Read `references/Paraphrase.md` and run `docx_paraphrase.py` (`extract` → batch paraphrase → `apply` → `verify`).

3. **Mode 3 — Academic Format (`.docx` Standardization):**
   - Read `references/Formatting.md` for A4/margins, Times New Roman 13pt, Heading Styles, Table/Figure captions, pagination, APA/IEEE references, `create_docx.py` (`build` / `qa`), and the **error list + checklist** workflow.

4. **Mode 4 — Full Pipeline (`Toàn bộ`):**
   - Combine Modes 1 + 2 + 3: read `references/Anti-AI.md`, `references/Paraphrase.md`, and `references/Formatting.md`.
