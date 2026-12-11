# Word (.docx) Paraphrase & Anti-Plagiarism Workflow

Script: `C:\Users\ADMIN\.gemini\config\skills\Humanizer-bh\scripts\docx_paraphrase.py` (run via `py`).

## Standard 4-Step Pipeline

1. **Step 1 — Extract Structure (`extract`):**
   ```powershell
   py "C:\Users\ADMIN\.gemini\config\skills\Humanizer-bh\scripts\docx_paraphrase.py" extract "<input.docx>" -o "<blocks.json>"
   ```
   - Read `<blocks.json>` for each block's `kind`, `paraphrase_recommended`, `safe_inplace`, `xml_warnings`, and `protected_tokens`.
   - By default, **DO NOT** edit: `heading`, `toc`, `caption`, `citation_or_ref`, table header rows/short cells (`ri == 0` or `< 10` words), `short_or_meta`, or verbatim quotes in quotation marks.
   - Skip `safe_inplace: false` blocks (containing `oMath`, `drawing`/`pict`, `fldChar`/`fldSimple`, or complex hyperlinks) to avoid breaking XML.

2. **Step 2 — Batch Paraphrasing:**
   - Process `paraphrase_recommended: true` and `safe_inplace: true` blocks in batches of 10–20 paragraphs.
   - Apply the 5 paraphrase techniques + Anti-AI filter; verify `protected_tokens` (`numbers`, `citations`, `cross_refs`, `direct_quotes`) so no data or citations are lost.
   - Save JSON (`{"p_3": "...", ...}`) to `<rewrites.json>`.

3. **Step 3 — Apply to Word Document (`apply`):**
   ```powershell
   py "C:\Users\ADMIN\.gemini\config\skills\Humanizer-bh\scripts\docx_paraphrase.py" apply "<input.docx>" "<rewrites.json>" -o "<output_paraphrased.docx>"
   ```
   - Outputs `<filename>_paraphrased.docx` by default, preserving original layout, styles, tables, and footnotes.
   - Add `--normalize-format` only when the user requests format normalization.

4. **Step 4 — Verify Overlap & Integrity (`verify`):**
   ```powershell
   py "C:\Users\ADMIN\.gemini\config\skills\Humanizer-bh\scripts\docx_paraphrase.py" verify "<input.docx>" "<output_paraphrased.docx>" --rewrites "<rewrites.json>" --report "<verify_report.md>"
   ```
   - Checks 5-gram overlap (`<= 15%`), consecutive matching runs (`< 6` words, excluding quoted document titles, slogans, and verbatim quotes in `"..."` or `'...'`), preservation of numbers/citations, length ratio `[0.65, 1.50]`, and banned AI phrases.
   - If any `FLAG` appears, re-paraphrase only the flagged block(s) and re-run `apply` + `verify` until clean.
