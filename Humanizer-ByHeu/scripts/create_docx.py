"""Create clean academic .docx from JSON and run Format QA checks."""

import argparse
import json
import os
import re
import sys
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn


def normalize_quotes(text: str) -> str:
    return re.sub(r"'([^']*)'", r'"\1"', text)


def set_run_font(run, size_pt=13, bold=False, italic=False):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor(0, 0, 0)
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = parse_xml(
            f'<w:rFonts {nsdecls("w")} w:ascii="Times New Roman" '
            f'w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
        )
        rPr.append(rFonts)


def set_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:left w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:right w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)


def add_page_number(run):
    for tag in (
        f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>',
        f'<w:instrText {nsdecls("w")} xml:space="preserve"> PAGE </w:instrText>',
        f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>',
        f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>',
    ):
        run._r.append(parse_xml(tag))


def setup_document(line_spacing=1.5):
    doc = docx.Document()
    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(3.0)
        sec.right_margin = Cm(2.0)
        p_foot = sec.footer.paragraphs[0]
        p_foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_foot = p_foot.add_run()
        set_run_font(r_foot, size_pt=11)
        add_page_number(r_foot)

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(13)
    style.font.color.rgb = RGBColor(0, 0, 0)
    rPr = style._element.get_or_add_rPr()
    rPr.append(
        parse_xml(
            f'<w:rFonts {nsdecls("w")} w:ascii="Times New Roman" '
            f'w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
        )
    )
    style.paragraph_format.line_spacing = line_spacing
    style.paragraph_format.space_after = Pt(6)
    style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return doc


def render_block(doc, block, line_spacing=1.5):
    btype = block.get("type", "paragraph")
    if btype == "page_break":
        doc.add_page_break()
        return

    if btype == "title":
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(12)
        p.paragraph_format.keep_with_next = True
        set_run_font(p.add_run(normalize_quotes(block["text"])), size_pt=block.get("size", 15), bold=True)
        return

    if btype == "heading":
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        level = block.get("level", 2)
        size = 16 if level == 0 else (14 if level == 1 else 13)
        text = normalize_quotes(block["text"]).rstrip(".")
        set_run_font(p.add_run(text), size_pt=size, bold=True, italic=(level == 3))
        return

    if btype == "paragraph":
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if block.get("indent", True):
            p.paragraph_format.first_line_indent = Cm(1.27)
        p.paragraph_format.line_spacing = line_spacing
        p.paragraph_format.space_after = Pt(6)
        set_run_font(p.add_run(normalize_quotes(block["text"])), size_pt=13)
        return

    if btype == "bullet":
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0)
        p.paragraph_format.first_line_indent = Cm(1.27)
        p.paragraph_format.line_spacing = line_spacing
        p.paragraph_format.space_after = Pt(6)
        set_run_font(p.add_run("- "), size_pt=13)
        lead = block.get("lead", "")
        if lead:
            set_run_font(p.add_run(normalize_quotes(lead) + ": "), size_pt=13, bold=True)
        set_run_font(p.add_run(normalize_quotes(block["text"])), size_pt=13)
        return

    if btype == "table":
        headers = block["headers"]
        rows = block["rows"]
        table = doc.add_table(rows=1, cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(table)

        hdr_trPr = table.rows[0]._tr.get_or_add_trPr()
        hdr_trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        hdr_trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

        for i, h in enumerate(headers):
            p = table.rows[0].cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.2
            set_run_font(p.add_run(normalize_quotes(h)), size_pt=12, bold=True)

        for row_data in rows:
            new_row = table.add_row()
            new_row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
            cells = new_row.cells
            for i, val in enumerate(row_data):
                p = cells[i].paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.space_after = Pt(3)
                p.paragraph_format.line_spacing = 1.2
                set_run_font(p.add_run(normalize_quotes(val)), size_pt=12, bold=(i == 0))

        p_after = doc.add_paragraph()
        p_after.paragraph_format.space_after = Pt(4)


def run_qa(docx_path: str) -> list[str]:
    doc = docx.Document(docx_path)
    issues = []

    for idx, p in enumerate(doc.paragraphs):
        ind = p.paragraph_format.first_line_indent
        if ind is not None and ind < 0:
            issues.append(f"Paragraph {idx}: negative first_line_indent (hanging indent detected).")

    for t_idx, table in enumerate(doc.tables):
        for r_idx, row in enumerate(table.rows):
            if not row._tr.xpath("./w:trPr/w:cantSplit"):
                issues.append(f"Table {t_idx}, row {r_idx}: missing w:cantSplit (row may split across pages).")
            if r_idx == 0 and not row._tr.xpath("./w:trPr/w:tblHeader"):
                issues.append(f"Table {t_idx}, row 0: missing w:tblHeader (header will not repeat across pages).")
            row_text = "".join(c.text.strip() for c in row.cells)
            if not row_text:
                issues.append(f"Table {t_idx}, row {r_idx}: empty row detected.")
            for c_idx, cell in enumerate(row.cells):
                shd = cell._tc.xpath(".//w:shd")
                if shd:
                    issues.append(f"Table {t_idx}, cell ({r_idx},{c_idx}): background shading detected.")
    return issues


def main():
    parser = argparse.ArgumentParser(description="Create academic .docx from JSON and run Format QA.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_build = sub.add_parser("build")
    p_build.add_argument("input_json")
    p_build.add_argument("-o", "--output", required=True)
    p_build.add_argument("--line-spacing", type=float, default=1.5)

    p_qa = sub.add_parser("qa")
    p_qa.add_argument("docx_path")

    args = parser.parse_args()
    if args.cmd == "build":
        with open(args.input_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        doc = setup_document(line_spacing=args.line_spacing)
        for block in data.get("blocks", []):
            render_block(doc, block, line_spacing=args.line_spacing)
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        doc.save(args.output)
        issues = run_qa(args.output)
        if issues:
            print("QA_FAILED:\n" + "\n".join(issues))
            sys.exit(1)
        print(f"SUCCESS (QA PASSED): {args.output}")
    elif args.cmd == "qa":
        issues = run_qa(args.docx_path)
        if issues:
            print("QA_FAILED:\n" + "\n".join(issues))
            sys.exit(1)
        print(f"QA_PASSED: {args.docx_path}")


if __name__ == "__main__":
    main()
