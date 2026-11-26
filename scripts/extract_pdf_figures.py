#!/usr/bin/env python3
"""
Helper script for ob-med-slides-builder skill:
Inspect, preview, and 300-DPI crop real peer-reviewed figures from local PDFs.

Usage:
  uv run --with pymupdf python3 extract_pdf_figures.py inspect <pdf_path>
  uv run --with pymupdf python3 extract_pdf_figures.py page <pdf_path> <page_num> <out_png> [dpi]
  uv run --with pymupdf python3 extract_pdf_figures.py crop <pdf_path> <page_num> <x0,y0,x1,y1> <out_png> [dpi]
"""

import os
import re
import sys
import pymupdf


def cmd_inspect(pdf_path):
    doc = pymupdf.open(pdf_path)
    print(f"PDF: {os.path.basename(pdf_path)} ({len(doc)} pages)")
    for i, page in enumerate(doc):
        txt = page.get_text()
        imgs = page.get_image_info(xrefs=True)
        figs = re.findall(r"(?:Fig\.|Figure)\s*\d+[^\n]{0,110}", txt)
        if figs or imgs:
            cap = figs[0].strip() if figs else "(embedded image without caption match)"
            print(f"  p.{i+1:2d} | rect=({page.rect.width:.0f}x{page.rect.height:.0f}) | imgs={len(imgs)} | {cap}")
            for im in imgs:
                b = im["bbox"]
                print(f"        bbox={b[0]:.1f},{b[1]:.1f},{b[2]:.1f},{b[3]:.1f} ({im['width']}x{im['height']})")


def cmd_page(pdf_path, page_num, out_png, dpi=160):
    doc = pymupdf.open(pdf_path)
    page = doc[int(page_num) - 1]
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    pix = page.get_pixmap(dpi=int(dpi))
    pix.save(out_png)
    print(f"Saved page preview: {out_png} ({pix.width}x{pix.height}, rect={page.rect})")


def cmd_crop(pdf_path, page_num, bbox_str, out_png, dpi=300):
    doc = pymupdf.open(pdf_path)
    page = doc[int(page_num) - 1]
    x0, y0, x1, y1 = [float(v.strip()) for v in bbox_str.split(",")]
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    pix = page.get_pixmap(clip=pymupdf.Rect(x0, y0, x1, y1), dpi=int(dpi))
    pix.save(out_png)
    print(f"Saved 300-DPI cropped figure: {out_png} ({pix.width}x{pix.height})")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    action = sys.argv[1]
    if action == "inspect":
        cmd_inspect(sys.argv[2])
    elif action == "page":
        cmd_page(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else 160)
    elif action == "crop":
        cmd_crop(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6] if len(sys.argv) > 6 else 300)
    else:
        print(f"Unknown action: {action}")
        sys.exit(1)
