import os
import sys
import re
import html
import zipfile
import argparse
from PIL import Image, ImageDraw, ImageFont

def render_cover_with_tag(input_img_path, output_img_path, status_tag="HOÀN THÀNH", target_w=768):
    base_img = Image.open(input_img_path).convert("RGBA")
    target_h = int(target_w * base_img.height / base_img.width)
    cover_img = base_img.resize((target_w, target_h), Image.Resampling.LANCZOS)

    # Ribbon configuration
    ribbon_w = int(target_w * 0.52)
    ribbon_h = int(target_w * 0.073)
    
    # Red for HOÀN THÀNH, Blue/Teal for ĐANG RA
    if "ĐANG RA" in status_tag.upper() or "TIẾN HÀNH" in status_tag.upper():
        ribbon_color = (20, 110, 190, 240)
    else:
        ribbon_color = (218, 37, 28, 240)
        
    ribbon = Image.new("RGBA", (ribbon_w, ribbon_h), ribbon_color)
    rdraw = ImageDraw.Draw(ribbon)
    border_w = max(2, int(ribbon_h * 0.05))
    rdraw.line([(0, border_w), (ribbon_w, border_w)], fill=(255, 215, 0, 250), width=border_w)
    rdraw.line([(0, ribbon_h - border_w - 1), (ribbon_w, ribbon_h - border_w - 1)], fill=(255, 215, 0, 250), width=border_w)

    font_size = int(ribbon_h * 0.46)
    font_path = r"C:\Windows\Fonts\arialbd.ttf"
    if not os.path.exists(font_path):
        font_path = r"C:\Windows\Fonts\arial.ttf"
    font = ImageFont.truetype(font_path, font_size)

    bbox = rdraw.textbbox((0, 0), status_tag, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (ribbon_w - tw) // 2
    ty = (ribbon_h - th) // 2 - 2
    rdraw.text((tx, ty), status_tag, fill=(255, 255, 255, 255), font=font)

    rotated = ribbon.rotate(-45, expand=True, resample=Image.Resampling.BICUBIC)
    rw, rh = rotated.size
    overlay = Image.new("RGBA", cover_img.size, (0, 0, 0, 0))
    offset = int(target_w * 0.06)
    overlay.paste(rotated, (target_w - rw + offset, -offset), rotated)

    final_cover = Image.alpha_composite(cover_img, overlay).convert("RGB")
    final_cover.save(output_img_path, format="JPEG", quality=95)
    return output_img_path

def clean_paragraph_text(text):
    """
    Chuẩn hóa viết hoa đầu câu/đoạn, loại bỏ lặp tiêu đề và rác quảng cáo
    """
    # Xóa rác cuối chương kiểu (本章完), quảng cáo
    text = re.sub(r'\(本章完\)', '', text)
    text = re.sub(r'\(Cầu hoa tươi.*?\)', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\(Cầu nguyệt phiếu.*?\)', '', text, flags=re.IGNORECASE)
    return text.strip()

def capitalize_paragraph(p_html):
    """
    Viết hoa chữ cái đầu tiên trong thẻ <p>
    """
    pattern = r'^((?:<[^>]+>|&[a-zA-Z0-9#]+;|\s|[^\w\s])*)(\w)(.*)$'
    m = re.match(pattern, p_html, re.DOTALL)
    if m:
        prefix = m.group(1)
        char = m.group(2)
        rest = m.group(3)
        if char.islower():
            return f"{prefix}{char.upper()}{rest}"
    return p_html

def parse_txt_to_chapters(txt_path):
    with open(txt_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    # Pattern to match Chapter headings
    pattern = re.compile(r'^\s*(?:Quyển\s+[^:\n]+[-—:]\s*)?(?:Chương|Hồi|Chapter|第)\s*([0-9ivxlcdm一二三四五六七八九十百千万]+)\s*(?:[章:—\-\.]\s*(.*?))?$', re.IGNORECASE | re.MULTILINE)
    
    matches = list(pattern.finditer(content))
    chapters = []
    
    if not matches:
        title = os.path.splitext(os.path.basename(txt_path))[0]
        paras = [clean_paragraph_text(p) for p in content.split("\n") if clean_paragraph_text(p)]
        html_paras = "".join(f"<p>{capitalize_paragraph(html.escape(p))}</p>\n" for p in paras)
        chapters.append((1, title, f"<h2>{html.escape(title)}</h2>\n{html_paras}"))
        return chapters

    for i in range(len(matches)):
        m = matches[i]
        start_idx = m.start()
        end_idx = matches[i+1].start() if i + 1 < len(matches) else len(content)
        
        raw_header = m.group(0).strip()
        body_text = content[m.end():end_idx].strip()
        
        # Tiêu đề chương chuẩn
        ch_title = raw_header
        # Nếu chương không có tên (chỉ có số), bổ sung tên trong ngoặc kép
        m_bare = re.match(r'^(?:Chương|Hồi|Chapter)\s*[\d\w\.\-]+$', ch_title, re.IGNORECASE)
        if m_bare:
            # Tạo tên tóm tắt nhanh từ dòng đầu
            first_line = body_text.split("\n")[0].strip() if body_text else ""
            summary = re.sub(r'[^\w\s]', '', first_line)[:20].strip()
            if summary:
                ch_title = f'{ch_title}: "{summary}"'
                raw_header = ch_title
        
        paras = []
        for line in body_text.split("\n"):
            cleaned = clean_paragraph_text(line)
            # Loại bỏ lỗi lặp tiêu đề ở dòng đầu
            if cleaned and cleaned.lower() != raw_header.lower():
                paras.append(cleaned)
                
        html_paras = "".join(f"<p>{capitalize_paragraph(html.escape(p))}</p>\n" for p in paras)
        ch_html = f"<h2>{html.escape(raw_header)}</h2>\n{html_paras}"
        chapters.append((i + 1, ch_title, ch_html))

    return chapters

def process_and_pack_epub(input_path, output_epub_path, cover_img_path=None, title=None, author="Vô Danh", status="Hoàn thành"):
    is_txt = input_path.lower().endswith(".txt")
    is_epub = input_path.lower().endswith(".epub")

    if not title:
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        clean_title = re.sub(r'\[.*?\]', '', base_name).strip()
        clean_title = re.sub(r'[_—\-]+', ' ', clean_title).strip()
        title = clean_title if clean_title else "Tiểu Thuyết"

    full_title = f"{title} [{status}]" if f"[{status}]" not in title else title

    # Setup cover
    cover_bytes = None
    if cover_img_path and os.path.exists(cover_img_path):
        temp_cover_out = os.path.join(os.path.dirname(output_epub_path), "_temp_tagged_cover.jpg")
        render_cover_with_tag(cover_img_path, temp_cover_out, status_tag=status.upper())
        with open(temp_cover_out, "rb") as f:
            cover_bytes = f.read()
        try:
            os.remove(temp_cover_out)
        except:
            pass

    chapters_data = [] # (id, href, title, html_bytes)

    if is_txt:
        parsed_chs = parse_txt_to_chapters(input_path)
        for idx, ch_title, ch_body in parsed_chs:
            ch_doc = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.1//EN" "http://www.w3.org/TR/xhtml11/DTD/xhtml11.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
  <meta http-equiv="Content-Type" content="text/html;charset=utf-8"/>
  <link rel="stylesheet" type="text/css" href="../style.css"/>
  <title>{html.escape(ch_title)}</title>
</head>
<body>
{ch_body}
</body>
</html>"""
            chapters_data.append((f"ch_{idx}", f"Text/ch_{idx}.html", ch_title, ch_doc.encode("utf-8")))

    elif is_epub:
        with zipfile.ZipFile(input_path, "r") as z_in:
            if not cover_bytes:
                for n in z_in.namelist():
                    if any(n.lower().endswith(ext) for ext in [".jpg", ".jpeg", ".png", ".webp"]):
                        if "cover" in n.lower() or "image" in n.lower():
                            img_data = z_in.read(n)
                            temp_in = os.path.join(os.path.dirname(output_epub_path), "_temp_raw_cover.png")
                            with open(temp_in, "wb") as f:
                                f.write(img_data)
                            temp_out = os.path.join(os.path.dirname(output_epub_path), "_temp_tagged_cover.jpg")
                            render_cover_with_tag(temp_in, temp_out, status_tag=status.upper())
                            with open(temp_out, "rb") as f:
                                cover_bytes = f.read()
                            os.remove(temp_in)
                            os.remove(temp_out)
                            break

            # Lọc bỏ các file rác mở đầu, bìa phụ, giới thiệu, quảng cáo, mục lục inline
            def is_content_chapter(fn):
                lower = fn.lower()
                base = os.path.basename(lower)
                if not lower.endswith((".html", ".xhtml", ".htm")):
                    return False
                if any(k in base for k in ["cover", "titlepage", "nav", "toc", "introduction", "gioithieu", "dtv-ebook"]):
                    return False
                # Bỏ các chương quảng cáo truyện mới của tác giả
                try:
                    head_data = z_in.read(fn)[:500].decode("utf-8", errors="ignore")
                    if any(ad in head_data for ad in ["新书", "求支持", "重磅消息", "漫画上线"]):
                        return False
                except:
                    pass
                return True

            ch_files = [n for n in z_in.namelist() if is_content_chapter(n)]
            
            def natural_sort_key(s):
                return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]
            ch_files.sort(key=natural_sort_key)

            for idx, fn in enumerate(ch_files, start=1):
                raw_html = z_in.read(fn).decode("utf-8", errors="ignore")
                
                # Loại bỏ lỗi lặp tiêu đề h2 ngay dưới dạng p
                raw_html = re.sub(r'(<h[1-3][^>]*>(.*?)</h[1-3]>\s*)<p>\2</p>\s*', r'\1', raw_html)
                # Loại bỏ rác (本章完)
                raw_html = re.sub(r'<p>\s*\(本章完\)\s*</p>\s*', '', raw_html)
                
                # Chuẩn hóa viết hoa đầu dòng <p>
                def cap_p(m):
                    op = m.group(1)
                    body = m.group(2)
                    cl = m.group(3)
                    return f"{op}{capitalize_paragraph(body)}{cl}"
                raw_html = re.sub(r'(<p\b[^>]*>)(.*?)(</p>)', cap_p, raw_html, flags=re.DOTALL)

                # Thu thập tiêu đề chương
                m_title = re.search(r"<title>(.*?)</title>", raw_html, re.IGNORECASE)
                m_h = re.search(r"<h[1-3][^>]*>(.*?)</h[1-3]>", raw_html, re.IGNORECASE)
                
                ch_title = None
                if m_title and m_title.group(1).strip() and not re.search(r'[\u4e00-\u9fff]{4,}', m_title.group(1)):
                    ch_title = m_title.group(1).strip()
                elif m_h and m_h.group(1).strip() and not re.search(r'[\u4e00-\u9fff]{4,}', m_h.group(1)):
                    ch_title = re.sub(r'<[^>]+>', '', m_h.group(1)).strip()
                elif m_h and m_h.group(1).strip():
                    ch_title = re.sub(r'<[^>]+>', '', m_h.group(1)).strip()
                else:
                    ch_title = f"Chương {idx}"

                # Bổ sung tên nếu chỉ có số chương
                if re.match(r'^(?:Chương|Hồi|Chapter)\s*[\d\w\.\-]+$', ch_title, re.IGNORECASE):
                    # Trích xuất 1 vài từ đầu tiên làm tên
                    txt_clean = re.sub(r'<[^>]+>', ' ', raw_html)
                    first_words = ' '.join(txt_clean.split()[:5])
                    short_name = re.sub(r'[^\w\s]', '', first_words)[:25].strip()
                    if short_name:
                        ch_title = f'{ch_title}: "{short_name}"'

                # Link style
                if "../style.css" not in raw_html and "style.css" not in raw_html:
                    raw_html = raw_html.replace("</head>", '<link rel="stylesheet" type="text/css" href="../style.css"/></head>')
                
                chapters_data.append((f"ch_{idx}", f"Text/ch_{idx}.html", ch_title, raw_html.encode("utf-8")))

    # Standard Style CSS
    style_css = """body { font-family: serif; line-height: 1.85; padding: 1.2em 1.5em; max-width: 680px; margin: 0 auto; text-align: justify; }
h1, h2, h3 { text-align: center; border-bottom: 1px solid #ccc; padding-bottom: .4em; margin-bottom: 1em; font-weight: bold; }
p { text-indent: 2em; margin: .35em 0; }
img { max-width: 100%; height: auto; display: block; margin: 0 auto; }
""".encode("utf-8")

    # Build manifest & spine
    manifest_items = [
        '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>',
        '<item id="css" href="style.css" media-type="text/css"/>'
    ]
    # SPINE TUYỆT ĐỐI BẮT ĐẦU TỪ CHƯƠNG 1 (KHÔNG CHỨA COVER-PAGE VÀO SPINE)
    spine_itemrefs = []

    if cover_bytes:
        manifest_items.append('<item id="cover-image" href="Images/cover.jpg" media-type="image/jpeg"/>')

    for ch_id, ch_href, _, _ in chapters_data:
        manifest_items.append(f'<item id="{ch_id}" href="{ch_href}" media-type="application/xhtml+xml"/>')
        spine_itemrefs.append(f'<itemref idref="{ch_id}"/>')

    cover_meta = '<meta name="cover" content="cover-image"/>' if cover_bytes else ''

    opf_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="bookid" version="2.0">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:opf="http://www.idpf.org/2007/opf">
    <dc:title>{html.escape(full_title)}</dc:title>
    <dc:creator opf:role="aut">{html.escape(author)}</dc:creator>
    <dc:subject>{html.escape(status)}</dc:subject>
    <dc:subject>full</dc:subject>
    <dc:language>vi</dc:language>
    <dc:identifier id="bookid">uid-{re.sub(r'[^a-zA-Z0-9]', '', title).lower()}-final</dc:identifier>
    {cover_meta}
  </metadata>
  <manifest>
    {''.join(manifest_items)}
  </manifest>
  <spine toc="ncx">
    {''.join(spine_itemrefs)}
  </spine>
</package>""".encode("utf-8")

    # TOC
    navpoints = []
    for idx, (ch_id, ch_href, ch_title, _) in enumerate(chapters_data, start=1):
        escaped_title = html.escape(ch_title)
        navpoints.append(f'<navPoint id="np{idx}" playOrder="{idx}"><navLabel><text>{escaped_title}</text></navLabel><content src="{ch_href}"/></navPoint>')

    ncx_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE ncx PUBLIC "-//NISO//DTD ncx 2005-1//EN" "http://www.daisy.org/z3986/2005/ncx-2005-1.dtd">
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
  <head>
    <meta name="dtb:uid" content="uid-{re.sub(r'[^a-zA-Z0-9]', '', title).lower()}-final"/>
  </head>
  <docTitle>
    <text>{html.escape(full_title)}</text>
  </docTitle>
  <navMap>
    {''.join(navpoints)}
  </navMap>
</ncx>""".encode("utf-8")

    container_xml = b"""<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:schemas:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>"""

    # Write final EPUB
    if os.path.exists(output_epub_path):
        os.remove(output_epub_path)

    with zipfile.ZipFile(output_epub_path, "w") as z_out:
        # 1. mimetype uncompressed at first byte
        z_out.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        # 2. META-INF
        z_out.writestr("META-INF/container.xml", container_xml, compress_type=zipfile.ZIP_DEFLATED)
        # 3. OEBPS structures
        z_out.writestr("OEBPS/content.opf", opf_xml, compress_type=zipfile.ZIP_DEFLATED)
        z_out.writestr("OEBPS/toc.ncx", ncx_xml, compress_type=zipfile.ZIP_DEFLATED)
        z_out.writestr("OEBPS/style.css", style_css, compress_type=zipfile.ZIP_DEFLATED)
        if cover_bytes:
            z_out.writestr("OEBPS/Images/cover.jpg", cover_bytes, compress_type=zipfile.ZIP_DEFLATED)
        # 4. Chapters (Trang 1 luôn là Chương 1)
        for _, ch_href, _, ch_content in chapters_data:
            z_out.writestr(f"OEBPS/{ch_href}", ch_content, compress_type=zipfile.ZIP_DEFLATED)

    return {
        "success": True,
        "output_path": output_epub_path,
        "total_chapters": len(chapters_data),
        "has_cover": bool(cover_bytes),
        "size_mb": os.path.getsize(output_epub_path) / (1024 * 1024)
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Finalize and pack EPUB to 9.5+ standard")
    parser.add_argument("input_file", help="Path to input .txt or .epub file")
    parser.add_argument("--output", "-o", help="Path to output .epub file")
    parser.add_argument("--cover", "-c", help="Path to cover image")
    parser.add_argument("--title", "-t", help="Book title")
    parser.add_argument("--author", "-a", default="Vô Danh", help="Author name")
    parser.add_argument("--status", "-s", default="Hoàn thành", help="Status tag: Hoàn thành / Đang ra")

    args = parser.parse_args()
    out_target = args.output
    if not out_target:
        out_target = os.path.splitext(args.input_file)[0] + " [Hoàn thành].epub"

    res = process_and_pack_epub(args.input_file, out_target, args.cover, args.title, args.author, args.status)
    print(res)
