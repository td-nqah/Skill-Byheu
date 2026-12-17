#!/usr/bin/env python3
"""
Word (.docx) Paraphrase & Anti-Plagiarism Helper for the Humanizer Skill.

Subcommands:
  extract  Extract paragraphs and table cells with structure classification & protected tokens.
  apply    Apply paraphrased text back into a .docx while preserving XML/styles/formatting.
  verify   Audit n-gram overlap, consecutive word matches, numbers/citations, and AI clichés.
"""

from __future__ import annotations

import argparse
import copy
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.text.paragraph import Paragraph

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# XML tags inside a paragraph that require caution or prevent naive run replacement
SPECIAL_UNSAFE_TAGS = {
    "drawing",
    "pict",
    "oMath",
    "oMathPara",
    "fldChar",
    "fldSimple",
    "hyperlink",
}
NOTE_REF_TAGS = {"footnoteReference", "endnoteReference"}

# Patterns for paragraph classification
HEADING_NUMBERED_RE = re.compile(
    r"^(?:(?:chương|phần|mục)\s+[ivxlcdm\d]+|\d+(?:\.\d+)*\.?\s+\S+)",
    flags=re.IGNORECASE | re.UNICODE,
)
CAPTION_RE = re.compile(
    r"^(?:bảng|hình|sơ đồ|biểu đồ|table|figure|fig\.)\s*\d+",
    flags=re.IGNORECASE | re.UNICODE,
)
REF_START_RE = re.compile(
    r"^(?:danh\s+mục\s+)?(?:tài\s+liệu\s+tham\s+khảo|references|bibliography|works\s+cited)\b",
    flags=re.IGNORECASE | re.UNICODE,
)
REF_END_RE = re.compile(
    r"^(?:phụ\s+lục|appendix|chương\s+[ivxlcdm\d]+|phần\s+[ivxlcdm\d]+)\b",
    flags=re.IGNORECASE | re.UNICODE,
)

# Patterns for protected tokens
NUMBER_RE = re.compile(r"\b\d+(?:[.,]\d+)*(?:%(?!\w)|\b)", flags=re.UNICODE)
APA_CITATION_RE = re.compile(
    r"\([^()]*[A-ZÀ-Ỹa-zà-ỹ]\s*,\s*(?:19|20)\d{2}[a-z]?[^()]*\)",
    flags=re.UNICODE,
)
IEEE_CITATION_RE = re.compile(r"\[\d+(?:\s*[-–,]\s*\d+)*\]", flags=re.UNICODE)
CROSS_REF_RE = re.compile(
    r"\b(?:Bảng|Hình|Biểu đồ|Sơ đồ|Table|Figure|Fig\.)\s*\d+(?:\.\d+)*\b",
    flags=re.IGNORECASE | re.UNICODE,
)
DIRECT_QUOTE_RE = re.compile(r'(?:["“]([^"”]{10,})["”]|[\'‘]([^\'’]{10,})[\'’])', flags=re.UNICODE)

# Purged AI clichés & forbidden punctuation
AI_CLICHES = [
    "không thể phủ nhận",
    "bức tranh toàn cảnh",
    "đóng vai trò quan trọng",
    "đóng vai trò then chốt",
    "khai phá tiềm năng",
    "mở ra cánh cửa",
    "không chỉ",
    "trong thời đại số",
    "như chúng ta đã biết",
    "thổi hồn",
    "kiến tạo",
    "nâng tầm",
    "bứt phá",
]


def _local_name(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def _dedupe_preserve_order(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def _word_tokens(text: str) -> list[str]:
    normalized = unicodedata.normalize("NFC", text).lower()
    return re.findall(r"[^\W_]+", normalized, flags=re.UNICODE)


def _strip_direct_quotes(text: str) -> str:
    return DIRECT_QUOTE_RE.sub(" ", text)


def _extract_protected_tokens(text: str) -> dict[str, list[str]]:
    numbers = _dedupe_preserve_order(NUMBER_RE.findall(text))
    apa = APA_CITATION_RE.findall(text)
    ieee = IEEE_CITATION_RE.findall(text)
    citations = _dedupe_preserve_order(apa + ieee)
    cross_refs = _dedupe_preserve_order(
        [re.sub(r"\s+", " ", m.strip()) for m in CROSS_REF_RE.findall(text)]
    )
    direct_quotes = _dedupe_preserve_order(
        [m.group(0) for m in DIRECT_QUOTE_RE.finditer(text)]
    )
    return {
        "numbers": numbers,
        "citations": citations,
        "cross_refs": cross_refs,
        "direct_quotes": direct_quotes,
    }


def _inspect_paragraph_xml(paragraph: Paragraph) -> tuple[list[str], bool]:
    """Return (xml_warnings, safe_inplace) for a paragraph."""
    p_el = paragraph._p
    found_tags: set[str] = set()
    for desc in p_el.iter():
        lname = _local_name(desc.tag)
        if lname in SPECIAL_UNSAFE_TAGS or lname in NOTE_REF_TAGS:
            found_tags.add(lname)

    warnings = sorted(found_tags)
    if found_tags & SPECIAL_UNSAFE_TAGS:
        return warnings, False

    if found_tags & NOTE_REF_TAGS:
        # Safe only when note-ref runs have no text and appear strictly at the end
        seen_note_ref = False
        for child in p_el:
            if _local_name(child.tag) != "r":
                continue
            has_note = any(
                _local_name(sub.tag) in NOTE_REF_TAGS for sub in child.iter()
            )
            run_text = "".join(
                sub.text or ""
                for sub in child.iter()
                if _local_name(sub.tag) == "t"
            ).strip()
            if has_note:
                if run_text:
                    return warnings, False
                seen_note_ref = True
            elif seen_note_ref and run_text:
                return warnings, False

    return warnings, True


def _has_num_pr(paragraph: Paragraph) -> bool:
    p_pr = paragraph._p.find(qn("w:pPr"))
    if p_pr is None:
        return False
    return p_pr.find(qn("w:numPr")) is not None


def _looks_like_heading(text: str, style_name: str) -> bool:
    style_lower = style_name.lower()
    if style_lower.startswith(("heading", "title", "subtitle")):
        return True
    stripped = text.strip()
    if not stripped:
        return False
    words = _word_tokens(stripped)
    if len(words) < 20 and not stripped.endswith((".", "!", "?", "…")):
        if HEADING_NUMBERED_RE.match(stripped):
            return True
    return False


def _iter_document_paragraphs(
    doc: Document, include_tables: bool = True
) -> list[dict[str, Any]]:
    """Collect all body and (optionally) table paragraphs with metadata."""
    entries: list[dict[str, Any]] = []
    for idx, p in enumerate(doc.paragraphs):
        entries.append(
            {
                "id": f"p_{idx}",
                "location": "body",
                "paragraph": p,
                "table_index": None,
                "row_index": None,
                "col_index": None,
            }
        )

    if include_tables:
        for ti, table in enumerate(doc.tables):
            seen_tcs: set[int] = set()
            for ri, row in enumerate(table.rows):
                for ci, cell in enumerate(row.cells):
                    tc_id = id(cell._tc)
                    if tc_id in seen_tcs:
                        continue
                    seen_tcs.add(tc_id)
                    for pi, p in enumerate(cell.paragraphs):
                        entries.append(
                            {
                                "id": f"t{ti}_r{ri}_c{ci}_p{pi}",
                                "location": "table",
                                "paragraph": p,
                                "table_index": ti,
                                "row_index": ri,
                                "col_index": ci,
                            }
                        )
    return entries


def classify_document(
    doc: Document, include_tables: bool = True, min_words: int = 8
) -> list[dict[str, Any]]:
    """Extract and classify all paragraphs in a Word document."""
    raw_entries = _iter_document_paragraphs(doc, include_tables=include_tables)
    blocks: list[dict[str, Any]] = []
    in_references = False

    for entry in raw_entries:
        p: Paragraph = entry["paragraph"]
        text = p.text
        stripped = text.strip()
        style_name = p.style.name if p.style is not None else ""
        style_lower = style_name.lower()
        tokens = _word_tokens(stripped)
        word_count = len(tokens)
        xml_warnings, safe_inplace = _inspect_paragraph_xml(p)
        location = entry["location"]
        ri = entry["row_index"]

        if not stripped:
            kind = "empty"
            recommended = False
        elif style_lower.startswith("toc"):
            kind = "toc"
            recommended = False
        elif location == "body" and _looks_like_heading(stripped, style_name):
            if REF_START_RE.match(stripped):
                in_references = True
            elif in_references and (
                REF_END_RE.match(stripped)
                or style_lower.startswith(("heading 1", "title"))
            ):
                in_references = False
            kind = "heading"
            recommended = False
        elif location == "body" and in_references:
            kind = "citation_or_ref"
            recommended = False
        elif style_lower.startswith("caption") or CAPTION_RE.match(stripped):
            kind = "caption"
            recommended = False
        elif location == "table":
            kind = "table_cell"
            recommended = bool(ri is not None and ri > 0 and word_count >= 10)
        elif "list" in style_lower or _has_num_pr(p):
            kind = "list_item"
            recommended = word_count >= min_words
        elif word_count < min_words:
            kind = "short_or_meta"
            recommended = False
        else:
            kind = "body"
            recommended = True

        blocks.append(
            {
                "id": entry["id"],
                "location": location,
                "kind": kind,
                "style": style_name,
                "word_count": word_count,
                "paraphrase_recommended": recommended,
                "safe_inplace": safe_inplace,
                "xml_warnings": xml_warnings,
                "protected_tokens": _extract_protected_tokens(stripped),
                "text": text,
                "_paragraph": p,
            }
        )
    return blocks


def cmd_extract(args: argparse.Namespace) -> int:
    input_path = Path(args.input).resolve()
    if not input_path.is_file():
        print(f"Error: Input file not found: {input_path}", file=sys.stderr)
        return 1

    doc = Document(str(input_path))
    blocks = classify_document(
        doc, include_tables=not args.no_tables, min_words=args.min_words
    )

    counts_by_kind: dict[str, int] = {}
    recommended_count = 0
    unsafe_recommended_count = 0
    total_words = 0

    serializable_blocks: list[dict[str, Any]] = []
    for b in blocks:
        kind = b["kind"]
        counts_by_kind[kind] = counts_by_kind.get(kind, 0) + 1
        total_words += b["word_count"]
        if b["paraphrase_recommended"]:
            recommended_count += 1
            if not b["safe_inplace"]:
                unsafe_recommended_count += 1
        serializable_blocks.append(
            {k: v for k, v in b.items() if k != "_paragraph"}
        )

    payload = {
        "source_file": str(input_path),
        "summary": {
            "total_blocks": len(serializable_blocks),
            "total_words": total_words,
            "recommended_count": recommended_count,
            "unsafe_recommended_count": unsafe_recommended_count,
            "counts_by_kind": counts_by_kind,
        },
        "blocks": serializable_blocks,
    }

    if args.output:
        out_path = Path(args.output).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(
            json.dumps(
                {
                    "output_file": str(out_path),
                    **payload["summary"],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def _load_rewrites(path: Path) -> dict[str, str]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        if "rewrites" in raw and isinstance(raw["rewrites"], (dict, list)):
            raw = raw["rewrites"]
        else:
            return {str(k): str(v) for k, v in raw.items()}

    if isinstance(raw, list):
        mapping: dict[str, str] = {}
        for item in raw:
            if not isinstance(item, dict) or "id" not in item:
                continue
            text_val = None
            for key in ("rewritten", "new_text", "text"):
                if key in item and item[key] is not None:
                    text_val = str(item[key])
                    break
            if text_val is not None:
                mapping[str(item["id"])] = text_val
        return mapping

    raise ValueError("Unsupported rewrites.json structure; expected dict or list.")


def _find_dominant_rpr(p_el: Any) -> Any | None:
    """Return a deep copy of <w:rPr> from the run with the most text."""
    best_len = -1
    best_rpr = None
    for child in p_el:
        if _local_name(child.tag) != "r":
            continue
        if any(_local_name(sub.tag) in NOTE_REF_TAGS for sub in child.iter()):
            continue
        run_text = "".join(
            sub.text or ""
            for sub in child.iter()
            if _local_name(sub.tag) == "t"
        )
        text_len = len(run_text.strip())
        rpr = child.find(qn("w:rPr"))
        if text_len > best_len or (text_len == best_len and best_rpr is None and rpr is not None):
            best_len = text_len
            best_rpr = rpr
    return copy.deepcopy(best_rpr) if best_rpr is not None else None


def _replace_paragraph_text(
    paragraph: Paragraph,
    new_text: str,
    normalize_format: bool,
    kind: str,
    force_special: bool,
) -> None:
    p_el = paragraph._p
    dominant_rpr = _find_dominant_rpr(p_el)

    trailing_note_runs: list[Any] = []
    to_remove: list[Any] = []
    for child in list(p_el):
        lname = _local_name(child.tag)
        if lname == "r":
            has_note = any(
                _local_name(sub.tag) in NOTE_REF_TAGS for sub in child.iter()
            )
            if has_note:
                trailing_note_runs.append(child)
            else:
                to_remove.append(child)
        elif force_special and lname in ("hyperlink", "fldSimple"):
            to_remove.append(child)

    for el in to_remove:
        p_el.remove(el)

    new_run = OxmlElement("w:r")
    if dominant_rpr is not None:
        new_run.append(dominant_rpr)

    t_el = OxmlElement("w:t")
    t_el.set(qn("xml:space"), "preserve")
    t_el.text = new_text
    new_run.append(t_el)

    if trailing_note_runs:
        first_note = trailing_note_runs[0]
        insert_idx = list(p_el).index(first_note)
        p_el.insert(insert_idx, new_run)
    else:
        p_el.append(new_run)

    if normalize_format:
        run_obj = paragraph.runs[0] if paragraph.runs else None
        if run_obj is not None:
            run_obj.font.name = "Times New Roman"
            run_obj.font.size = Pt(13)
            run_obj.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
            rpr = new_run.find(qn("w:rPr"))
            if rpr is None:
                rpr = OxmlElement("w:rPr")
                new_run.insert(0, rpr)
            r_fonts = rpr.find(qn("w:rFonts"))
            if r_fonts is None:
                r_fonts = OxmlElement("w:rFonts")
                rpr.insert(0, r_fonts)
            for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                r_fonts.set(qn(attr), "Times New Roman")

        paragraph.paragraph_format.line_spacing = 1.5
        if kind == "body":
            paragraph.paragraph_format.first_line_indent = Cm(1.27)
            paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def cmd_apply(args: argparse.Namespace) -> int:
    input_path = Path(args.input).resolve()
    rewrites_path = Path(args.rewrites).resolve()

    if not input_path.is_file():
        print(f"Error: Input file not found: {input_path}", file=sys.stderr)
        return 1
    if not rewrites_path.is_file():
        print(f"Error: Rewrites file not found: {rewrites_path}", file=sys.stderr)
        return 1

    if args.output:
        output_path = Path(args.output).resolve()
    elif args.in_place:
        output_path = input_path
    else:
        output_path = input_path.with_name(
            f"{input_path.stem}_paraphrased{input_path.suffix}"
        )

    if output_path == input_path and not args.in_place:
        print(
            "Error: Refusing to overwrite input file without --in-place.",
            file=sys.stderr,
        )
        return 1

    rewrites = _load_rewrites(rewrites_path)
    doc = Document(str(input_path))
    blocks = classify_document(doc, include_tables=True)
    block_map = {b["id"]: b for b in blocks}

    updated_count = 0
    skipped_special: list[str] = []
    missing_ids: list[str] = []

    for block_id, new_text in rewrites.items():
        if block_id not in block_map:
            missing_ids.append(block_id)
            continue

        block = block_map[block_id]
        if not block["safe_inplace"] and not args.force_special:
            skipped_special.append(block_id)
            continue

        clean_text = new_text
        if args.normalize_format:
            clean_text = clean_text.replace("—", "-").replace("–", "-")
            clean_text = clean_text.replace("\u00a0", " ")
            clean_text = re.sub(r"[ \t]{2,}", " ", clean_text).strip()

        _replace_paragraph_text(
            paragraph=block["_paragraph"],
            new_text=clean_text,
            normalize_format=args.normalize_format,
            kind=block["kind"],
            force_special=args.force_special,
        )
        updated_count += 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))

    result = {
        "output_file": str(output_path),
        "updated_count": updated_count,
        "skipped_special": skipped_special,
        "missing_ids": missing_ids,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def _ngrams(tokens: list[str], n: int) -> set[tuple[str, ...]]:
    if len(tokens) < n or n <= 0:
        return set()
    return {tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def _max_consecutive_match(a: list[str], b: list[str]) -> int:
    if not a or not b:
        return 0
    matcher = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return matcher.find_longest_match(0, len(a), 0, len(b)).size


def _find_ai_issues(text: str) -> list[str]:
    issues: list[str] = []
    if "—" in text:
        issues.append("em-dash (—)")
    if "–" in text:
        issues.append("en-dash (–)")
    norm = unicodedata.normalize("NFC", text).lower()
    for phrase in AI_CLICHES:
        if re.search(rf"(?<!\w){re.escape(phrase)}(?!\w)", norm, flags=re.UNICODE):
            issues.append(f"AI cliché: '{phrase}'")
    return issues


def cmd_verify(args: argparse.Namespace) -> int:
    orig_path = Path(args.original).resolve()
    para_path = Path(args.paraphrased).resolve()

    if not orig_path.is_file():
        print(f"Error: Original file not found: {orig_path}", file=sys.stderr)
        return 1
    if not para_path.is_file():
        print(f"Error: Paraphrased file not found: {para_path}", file=sys.stderr)
        return 1

    orig_doc = Document(str(orig_path))
    para_doc = Document(str(para_path))
    orig_blocks = {b["id"]: b for b in classify_document(orig_doc, include_tables=True)}
    para_blocks = {b["id"]: b for b in classify_document(para_doc, include_tables=True)}

    target_ids: list[str] = []
    if args.rewrites:
        rewrites = _load_rewrites(Path(args.rewrites).resolve())
        for bid in rewrites:
            if bid in orig_blocks and bid in para_blocks:
                ob = orig_blocks[bid]
                pb = para_blocks[bid]
                if ob["text"] != pb["text"] or ob["safe_inplace"]:
                    target_ids.append(bid)
    else:
        for bid, ob in orig_blocks.items():
            pb = para_blocks.get(bid)
            if pb is None:
                continue
            if ob["text"] != pb["text"] or (
                ob["paraphrase_recommended"] and ob["safe_inplace"]
            ):
                target_ids.append(bid)

    n = args.ngram
    max_overlap = args.max_overlap
    results: list[dict[str, Any]] = []
    flagged: list[dict[str, Any]] = []

    for bid in target_ids:
        orig_text = orig_blocks[bid]["text"]
        new_text = para_blocks[bid]["text"]

        orig_tokens = _word_tokens(orig_text)
        new_tokens = _word_tokens(new_text)
        orig_unquoted = _word_tokens(_strip_direct_quotes(orig_text))
        new_unquoted = _word_tokens(_strip_direct_quotes(new_text))

        orig_ng = _ngrams(orig_unquoted, n)
        new_ng = _ngrams(new_unquoted, n)
        if orig_ng:
            ngram_overlap_pct = round(len(orig_ng & new_ng) / len(orig_ng) * 100.0, 2)
        else:
            ngram_overlap_pct = 0.0

        max_consec = _max_consecutive_match(orig_unquoted, new_unquoted)
        token_sim_pct = round(
            difflib.SequenceMatcher(None, orig_tokens, new_tokens, autojunk=False).ratio()
            * 100.0,
            2,
        )
        length_ratio = round(len(new_tokens) / max(1, len(orig_tokens)), 2)

        orig_prot = _extract_protected_tokens(orig_text)
        new_prot = _extract_protected_tokens(new_text)

        missing_numbers = [x for x in orig_prot["numbers"] if x not in new_prot["numbers"]]
        added_numbers = [x for x in new_prot["numbers"] if x not in orig_prot["numbers"]]
        missing_citations = [
            x for x in orig_prot["citations"] if x not in new_prot["citations"]
        ]
        new_refs_lower = {r.lower() for r in new_prot["cross_refs"]}
        missing_cross_refs = [
            x for x in orig_prot["cross_refs"] if x.lower() not in new_refs_lower
        ]
        ai_issues = _find_ai_issues(new_text)

        reasons: list[str] = []
        if ngram_overlap_pct > max_overlap:
            reasons.append(f"{n}-gram overlap {ngram_overlap_pct}% > {max_overlap}%")
        if max_consec >= 6:
            reasons.append(f"consecutive match {max_consec} words (>= 6)")
        if missing_numbers:
            reasons.append(f"missing numbers: {missing_numbers}")
        if added_numbers:
            reasons.append(f"added numbers: {added_numbers}")
        if missing_citations:
            reasons.append(f"missing citations: {missing_citations}")
        if missing_cross_refs:
            reasons.append(f"missing cross-refs: {missing_cross_refs}")
        if length_ratio < 0.65 or length_ratio > 1.50:
            reasons.append(f"length ratio {length_ratio} out of [0.65, 1.50]")
        if ai_issues:
            reasons.append(f"style/AI issues: {ai_issues}")

        row = {
            "id": bid,
            "ngram_overlap_pct": ngram_overlap_pct,
            "max_consecutive_match": max_consec,
            "token_similarity_pct": token_sim_pct,
            "length_ratio": length_ratio,
            "missing_numbers": missing_numbers,
            "added_numbers": added_numbers,
            "missing_citations": missing_citations,
            "missing_cross_refs": missing_cross_refs,
            "ai_issues": ai_issues,
            "status": "FLAG" if reasons else "PASS",
            "reasons": reasons,
        }
        results.append(row)
        if reasons:
            flagged.append(row)

    evaluated_count = len(results)
    avg_ngram = (
        round(sum(r["ngram_overlap_pct"] for r in results) / evaluated_count, 2)
        if evaluated_count
        else 0.0
    )
    avg_sim = (
        round(sum(r["token_similarity_pct"] for r in results) / evaluated_count, 2)
        if evaluated_count
        else 0.0
    )

    summary = {
        "evaluated_count": evaluated_count,
        "pass_count": evaluated_count - len(flagged),
        "flag_count": len(flagged),
        "avg_ngram_overlap_pct": avg_ngram,
        "avg_token_similarity_pct": avg_sim,
        "flagged": [
            {
                "id": f["id"],
                "ngram_overlap_pct": f["ngram_overlap_pct"],
                "max_consecutive_match": f["max_consecutive_match"],
                "reasons": f["reasons"],
            }
            for f in flagged
        ],
    }

    if args.report:
        report_path = Path(args.report).resolve()
        report_path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "# Paraphrase Verification Report",
            "",
            f"- **Original:** `{orig_path}`",
            f"- **Paraphrased:** `{para_path}`",
            f"- **Evaluated blocks:** {evaluated_count}",
            f"- **Passed:** {evaluated_count - len(flagged)} | **Flagged:** {len(flagged)}",
            f"- **Avg {n}-gram overlap:** {avg_ngram}%",
            f"- **Avg token similarity:** {avg_sim}%",
            "",
            "| ID | Status | N-gram % | Max Consec | Sim % | Len Ratio | Reasons |",
            "|---|---|---:|---:|---:|---:|---|",
        ]
        for r in results:
            reasons_str = "; ".join(r["reasons"]) if r["reasons"] else "-"
            lines.append(
                f"| {r['id']} | {r['status']} | {r['ngram_overlap_pct']} | "
                f"{r['max_consecutive_match']} | {r['token_similarity_pct']} | "
                f"{r['length_ratio']} | {reasons_str} |"
            )
        report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Word (.docx) paraphrase extraction, application, and verification tool."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_ext = sub.add_parser("extract", help="Extract structured paragraphs from .docx")
    p_ext.add_argument("input", help="Path to input .docx")
    p_ext.add_argument("-o", "--output", help="Output JSON path (default: stdout)")
    p_ext.add_argument(
        "--no-tables", action="store_true", help="Skip table cell paragraphs"
    )
    p_ext.add_argument(
        "--min-words",
        type=int,
        default=8,
        help="Minimum word count for paraphrase recommendation (default: 8)",
    )
    p_ext.set_defaults(func=cmd_extract)

    p_app = sub.add_parser("apply", help="Apply paraphrased text back to .docx")
    p_app.add_argument("input", help="Path to original .docx")
    p_app.add_argument("rewrites", help="Path to rewrites JSON mapping")
    p_app.add_argument("-o", "--output", help="Output .docx path")
    p_app.add_argument(
        "--normalize-format",
        action="store_true",
        help="Apply Times New Roman 13pt, 1.5 line spacing, and 1.27cm body indent",
    )
    p_app.add_argument(
        "--force-special",
        action="store_true",
        help="Allow modifying paragraphs flagged with special XML elements",
    )
    p_app.add_argument(
        "--in-place",
        action="store_true",
        help="Allow overwriting the input .docx file",
    )
    p_app.set_defaults(func=cmd_apply)

    p_ver = sub.add_parser(
        "verify", help="Verify n-gram overlap, integrity, and AI clichés"
    )
    p_ver.add_argument("original", help="Path to original .docx")
    p_ver.add_argument("paraphrased", help="Path to paraphrased .docx")
    p_ver.add_argument("--rewrites", help="Optional rewrites.json to scope verification")
    p_ver.add_argument("--report", help="Optional output Markdown report path")
    p_ver.add_argument(
        "--ngram", type=int, default=5, help="N-gram size (default: 5)"
    )
    p_ver.add_argument(
        "--max-overlap",
        type=float,
        default=15.0,
        help="Maximum allowed n-gram overlap percentage (default: 15.0)",
    )
    p_ver.set_defaults(func=cmd_verify)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
