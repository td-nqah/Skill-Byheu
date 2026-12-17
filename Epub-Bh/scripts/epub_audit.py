# -*- coding: utf-8 -*-
"""
EPUB Quality Audit Helper Script
Hỗ trợ kiểm tra cấu trúc kỹ thuật, ảnh bìa, mục lục, metadata, viết hoa đầu dòng,
và kiểm tra quy tắc trang 1 bắt đầu trực tiếp từ chương 1.
"""

import sys
import os
import zipfile
import xml.etree.ElementTree as ET
import re

def analyze_epub(epub_path):
    if not os.path.exists(epub_path):
        return {"error": f"File không tồn tại: {epub_path}"}
    
    report = {
        "file_name": os.path.basename(epub_path),
        "file_size_mb": round(os.path.getsize(epub_path) / (1024 * 1024), 2),
        "has_mimetype": False,
        "mimetype_first": False,
        "first_page_is_ch1": False,
        "first_spine_item": None,
        "metadata": {},
        "cover_image": None,
        "cover_status": "MISSING",
        "total_files": 0,
        "total_chapters": 0,
        "bare_toc_chapters": [],
        "lowercase_paragraph_count": 0,
        "chapter_samples": [],
        "toc_entries": [],
        "toc_broken_links": [],
        "css_present": False,
        "validation_warnings": []
    }
    
    try:
        with zipfile.ZipFile(epub_path, 'r') as z:
            namelist = z.namelist()
            report["total_files"] = len(namelist)
            
            # 1. Kiểm tra mimetype
            if "mimetype" in namelist:
                report["has_mimetype"] = True
                if namelist[0] == "mimetype":
                    report["mimetype_first"] = True
                else:
                    report["validation_warnings"].append("mimetype không phải file đầu tiên trong archive.")
            else:
                report["validation_warnings"].append("Thiếu file mimetype bắt buộc.")
                
            # 2. Tìm container.xml và rootfile (OPF)
            opf_path = None
            if "META-INF/container.xml" in namelist:
                container_data = z.read("META-INF/container.xml")
                c_root = ET.fromstring(container_data)
                for rootfile in c_root.iter('{urn:oasis:names:tc:opendocument:xmlns:container}rootfile'):
                    opf_path = rootfile.attrib.get('full-path')
                    break
            
            if not opf_path:
                opfs = [f for f in namelist if f.endswith('.opf')]
                if opfs:
                    opf_path = opfs[0]
            
            if not opf_path or opf_path not in namelist:
                report["validation_warnings"].append("Không tìm thấy file OPF hợp lệ.")
                return report
                
            # 3. Phân tích OPF
            opf_dir = os.path.dirname(opf_path)
            opf_data = z.read(opf_path)
            opf_root = ET.fromstring(opf_data)
            
            # Metadata
            title_node = opf_root.find('.//{http://purl.org/dc/elements/1.1/}title')
            creator_node = opf_root.find('.//{http://purl.org/dc/elements/1.1/}creator')
            lang_node = opf_root.find('.//{http://purl.org/dc/elements/1.1/}language')
            id_node = opf_root.find('.//{http://purl.org/dc/elements/1.1/}identifier')
            
            report["metadata"]["title"] = title_node.text if title_node is not None else "CHƯA CÓ"
            report["metadata"]["author"] = creator_node.text if creator_node is not None else "CHƯA CÓ"
            report["metadata"]["language"] = lang_node.text if lang_node is not None else "CHƯA RÕ"
            report["metadata"]["identifier"] = id_node.text if id_node is not None else "CHƯA CÓ"
            
            # Manifest & Cover
            cover_item_id = None
            for meta in opf_root.findall('.//{http://www.idpf.org/2007/opf}meta'):
                if meta.attrib.get('name') == 'cover':
                    cover_item_id = meta.attrib.get('content')
                    break
            
            manifest = {}
            for item in opf_root.findall('.//{http://www.idpf.org/2007/opf}item'):
                i_id = item.attrib.get('id')
                i_href = item.attrib.get('href')
                i_media = item.attrib.get('media-type', '')
                full_href = os.path.normpath(os.path.join(opf_dir, i_href)).replace('\\', '/')
                manifest[i_id] = {'href': full_href, 'media': i_media}
                if 'css' in i_media or full_href.endswith('.css'):
                    report["css_present"] = True
                    
            if cover_item_id and cover_item_id in manifest:
                cover_path = manifest[cover_item_id]['href']
                if cover_path in namelist:
                    report["cover_image"] = cover_path
                    report["cover_status"] = "OK"
                else:
                    report["cover_status"] = f"BROKEN (Khai báo {cover_path} nhưng không tìm thấy file)"
            else:
                img_covers = [f for f in namelist if 'cover' in f.lower() and f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))]
                if img_covers:
                    report["cover_image"] = img_covers[0]
                    report["cover_status"] = "UNLINKED (Có ảnh cover trong tệp nhưng chưa liên kết meta cover trong OPF)"
                else:
                    images = [f for f in namelist if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))]
                    if images:
                        report["cover_image"] = images[0]
                        report["cover_status"] = "CANDIDATE (Có ảnh trong tệp nhưng không mang tên cover)"
                    else:
                        report["cover_status"] = "MISSING (Hoàn toàn không có ảnh bìa)"

            # 4. Kiểm tra Spine: Trang 1 có phải là Chương 1 không?
            spine_nodes = opf_root.findall('.//{http://www.idpf.org/2007/opf}itemref')
            if spine_nodes:
                first_ref = spine_nodes[0].attrib.get('idref')
                first_href = manifest.get(first_ref, {}).get('href', first_ref)
                report["first_spine_item"] = first_href
                # Kiểm tra nội dung của file đầu tiên
                if first_href in namelist:
                    raw_first = z.read(first_href).decode('utf-8', errors='ignore')
                    txt_first = re.sub(r'<[^>]+>', ' ', raw_first)
                    if any(k in txt_first.lower() for k in ["chương 1", "chap 1", "hồi 1", "tiết 1", "第1章", "chương một"]):
                        report["first_page_is_ch1"] = True
                    elif any(b in first_href.lower() for b in ["cover", "titlepage", "intro", "nav", "toc"]):
                        report["validation_warnings"].append(f"Trang 1 chưa vào Chương 1 (Đang mở: {first_href})")

            # 5. Phân tích TOC (NCX hoặc NAV)
            toc_ncx_path = None
            for i_id, i_val in manifest.items():
                if 'ncx' in i_val['media'] or i_val['href'].endswith('.ncx'):
                    toc_ncx_path = i_val['href']
                    break
            
            if toc_ncx_path and toc_ncx_path in namelist:
                ncx_data = z.read(toc_ncx_path)
                ncx_root = ET.fromstring(ncx_data)
                for nav_pt in ncx_root.findall('.//{http://www.daisy.org/z3986/2005/ncx/}navPoint'):
                    lbl_node = nav_pt.find('.//{http://www.daisy.org/z3986/2005/ncx/}text')
                    cnt_node = nav_pt.find('.//{http://www.daisy.org/z3986/2005/ncx/}content')
                    lbl = lbl_node.text if lbl_node is not None else ""
                    src = cnt_node.attrib.get('src', '') if cnt_node is not None else ""
                    clean_src = src.split('#')[0]
                    full_src = os.path.normpath(os.path.join(os.path.dirname(toc_ncx_path), clean_src)).replace('\\', '/')
                    report["toc_entries"].append({"title": lbl, "src": full_src})
                    if full_src not in namelist:
                        report["toc_broken_links"].append(f"{lbl} -> {src}")
                    
                    # Kiểm tra xem có chương trơ trọi số chương không
                    if re.match(r'^(?:Chương|Chap|Hồi)\s*[\d\w\.\-]+$', lbl.strip(), re.IGNORECASE):
                        report["bare_toc_chapters"].append(lbl.strip())

            # 6. Đếm số chương nội dung và quét lỗi viết hoa đầu dòng
            xhtml_files = [f for f in namelist if f.endswith(('.xhtml', '.html', '.htm')) and 'nav' not in os.path.basename(f).lower()]
            report["total_chapters"] = len(xhtml_files)
            
            # Quét mẫu 10 chương kiểm tra viết hoa
            lower_count = 0
            cap_pattern = r'^((?:<[^>]+>|&[a-zA-Z0-9#]+;|\s|[^\w\s])*)(\w)'
            for xf in xhtml_files[:10]:
                try:
                    txt = z.read(xf).decode('utf-8', errors='ignore')
                    paras = re.findall(r'<p\b[^>]*>(.*?)</p>', txt, re.DOTALL)
                    for p in paras:
                        m = re.match(cap_pattern, p, re.DOTALL)
                        if m and m.group(2).islower():
                            lower_count += 1
                except:
                    pass
            report["lowercase_paragraph_count"] = lower_count
            if lower_count > 5:
                report["validation_warnings"].append(f"Phát hiện nhiều đoạn văn không viết hoa đầu dòng ({lower_count}+ đoạn trong mẫu)")

            # Lấy mẫu
            sample_candidates = []
            if xhtml_files:
                sample_candidates = [xhtml_files[0]]
                if len(xhtml_files) > 2:
                    sample_candidates.append(xhtml_files[len(xhtml_files) // 2])
                if len(xhtml_files) > 1:
                    sample_candidates.append(xhtml_files[-1])
                    
            for sf in sample_candidates:
                try:
                    txt = z.read(sf).decode('utf-8', errors='ignore')
                    clean_txt = re.sub(r'<[^>]+>', ' ', txt)
                    clean_txt = re.sub(r'\s+', ' ', clean_txt).strip()
                    report["chapter_samples"].append({
                        "file": sf,
                        "length_chars": len(clean_txt),
                        "snippet": clean_txt[:300]
                    })
                except:
                    pass

    except Exception as e:
        report["validation_warnings"].append(f"Lỗi khi đọc file EPUB: {str(e)}")
        
    return report

if __name__ == "__main__":
    if len(sys.argv) > 1:
        path = sys.argv[1]
        import json
        res = analyze_epub(path)
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print("Sử dụng: py epub_audit.py <duong_dan_epub>")
