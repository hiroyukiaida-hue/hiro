#!/usr/bin/env python3
"""OCR a PDF file and produce a searchable PDF + optional text output.

Supports presets optimized for different document types:
  - japanese:  Vertical Japanese text (PSM 5, OEM 1)
  - balanced:  Mixed horizontal Japanese/English (PSM 3, OEM 3)
  - english:   Standard English text (PSM 3, OEM 3)

Usage:
    python3 scripts/pdf_ocr.py book.pdf --preset japanese -l jpn --threads 4 --save-text
"""

import argparse
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import fitz  # PyMuPDF
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
from tqdm import tqdm

PRESETS = {
    "japanese": {"psm": 5, "oem": 1},
    "balanced": {"psm": 3, "oem": 3},
    "english":  {"psm": 3, "oem": 3},
}


def parse_args():
    parser = argparse.ArgumentParser(description="OCR a PDF file")
    parser.add_argument("input", help="Input PDF file")
    parser.add_argument("-o", "--output", default=None,
                        help="Output PDF filename (default: <input>_ocr.pdf)")
    parser.add_argument("-l", "--lang", default="jpn",
                        help="Tesseract language(s), e.g. jpn, eng, jpn+eng (default: jpn)")
    parser.add_argument("--preset", choices=PRESETS.keys(), default="japanese",
                        help="OCR preset (default: japanese)")
    parser.add_argument("--psm", type=int, default=None,
                        help="Override Tesseract PSM mode")
    parser.add_argument("--oem", type=int, default=None,
                        help="Override Tesseract OEM mode")
    parser.add_argument("--dpi", type=int, default=300,
                        help="DPI for rasterizing PDF pages (default: 300)")
    parser.add_argument("--threads", type=int, default=1,
                        help="Number of parallel OCR threads (default: 1)")
    parser.add_argument("--pages", type=str, default=None,
                        help="Page range, e.g. 1-50 or 10-20 (1-indexed)")
    parser.add_argument("--save-text", action="store_true",
                        help="Also save extracted text to a .txt file")
    return parser.parse_args()


def parse_page_range(pages_str, total):
    """Parse a page range string like '1-50' into (first, last) 0-indexed."""
    if pages_str is None:
        return 0, total - 1
    parts = pages_str.split("-")
    if len(parts) == 1:
        p = int(parts[0]) - 1
        return p, p
    first = int(parts[0]) - 1
    last = int(parts[1]) - 1
    return max(0, first), min(total - 1, last)


def ocr_page(img, lang, psm, oem):
    """Run Tesseract OCR on a single PIL image and return text."""
    config = f"--psm {psm} --oem {oem}"
    text = pytesseract.image_to_string(img, lang=lang, config=config)
    return text


def ocr_page_to_pdf(img, lang, psm, oem):
    """Run Tesseract OCR on a single PIL image and return PDF bytes."""
    config = f"--psm {psm} --oem {oem}"
    pdf_bytes = pytesseract.image_to_pdf_or_hocr(img, lang=lang,
                                                  config=config,
                                                  extension="pdf")
    return pdf_bytes


def main():
    args = parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: {input_path} not found")
        sys.exit(1)

    output_path = args.output or str(input_path.with_suffix("")) + "_ocr.pdf"
    text_path = str(input_path.with_suffix("")) + "_ocr.txt"

    preset = PRESETS[args.preset]
    psm = args.psm if args.psm is not None else preset["psm"]
    oem = args.oem if args.oem is not None else preset["oem"]

    print(f"Input:  {input_path}")
    print(f"Output: {output_path}")
    print(f"Preset: {args.preset} | PSM: {psm} | OEM: {oem} | Lang: {args.lang}")
    print(f"DPI: {args.dpi} | Threads: {args.threads}")

    # Count total pages
    doc = fitz.open(str(input_path))
    total_pages = len(doc)
    doc.close()

    first_page, last_page = parse_page_range(args.pages, total_pages)
    page_count = last_page - first_page + 1
    print(f"Pages: {first_page + 1}-{last_page + 1} of {total_pages} ({page_count} pages)")

    # Convert PDF pages to images
    print("Rasterizing PDF pages...")
    images = convert_from_path(
        str(input_path),
        dpi=args.dpi,
        first_page=first_page + 1,
        last_page=last_page + 1,
    )

    # OCR each page
    all_text = [""] * len(images)
    all_pdf_bytes = [None] * len(images)

    def process_page(idx):
        img = images[idx]
        text = ocr_page(img, args.lang, psm, oem)
        pdf_bytes = ocr_page_to_pdf(img, args.lang, psm, oem)
        return idx, text, pdf_bytes

    print("Running OCR...")
    with ThreadPoolExecutor(max_workers=args.threads) as executor:
        futures = {executor.submit(process_page, i): i for i in range(len(images))}
        for future in tqdm(as_completed(futures), total=len(images), desc="OCR"):
            idx, text, pdf_bytes = future.result()
            all_text[idx] = text
            all_pdf_bytes[idx] = pdf_bytes

    # Merge OCR PDF pages
    print("Merging pages...")
    output_doc = fitz.open()
    for pdf_bytes in all_pdf_bytes:
        page_doc = fitz.open("pdf", pdf_bytes)
        output_doc.insert_pdf(page_doc)
        page_doc.close()
    output_doc.save(output_path)
    output_doc.close()
    print(f"Saved searchable PDF: {output_path}")

    # Save text if requested
    if args.save_text:
        full_text = "\n\n".join(
            f"--- Page {first_page + i + 1} ---\n{t}"
            for i, t in enumerate(all_text)
        )
        with open(text_path, "w", encoding="utf-8") as f:
            f.write(full_text)
        print(f"Saved text: {text_path}")

    print("Done.")


if __name__ == "__main__":
    main()
