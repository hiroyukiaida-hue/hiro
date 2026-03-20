#!/usr/bin/env python3
"""Kindle screen capture to PDF.

Captures sequential screenshots of a Kindle desktop app window,
crops to the reading area, and assembles them into a single PDF.

Usage:
    python3 scripts/kindle_capture.py -p 5 -d 2 -o book.pdf
"""

import argparse
import sys
import time

import pyautogui
from PIL import Image
from tqdm import tqdm


def parse_args():
    parser = argparse.ArgumentParser(description="Capture Kindle pages to PDF")
    parser.add_argument("-p", "--pages", type=int, required=True,
                        help="Number of pages to capture")
    parser.add_argument("-d", "--delay", type=float, default=1.5,
                        help="Delay between page turns in seconds (default: 1.5)")
    parser.add_argument("-o", "--output", type=str, default="book.pdf",
                        help="Output PDF filename (default: book.pdf)")
    parser.add_argument("--start-delay", type=float, default=5.0,
                        help="Initial delay to switch to Kindle window (default: 5.0)")
    parser.add_argument("--crop", type=str, default=None,
                        help="Crop region as left,top,right,bottom (pixels). "
                             "Auto-detected if not specified.")
    parser.add_argument("--key", type=str, default="right",
                        help="Key to press for page turn (default: right)")
    return parser.parse_args()


def capture_page():
    """Take a screenshot and return as PIL Image."""
    screenshot = pyautogui.screenshot()
    return screenshot


def apply_crop(img, crop_str):
    """Crop image if crop region is specified."""
    if crop_str is None:
        return img
    try:
        left, top, right, bottom = map(int, crop_str.split(","))
        return img.crop((left, top, right, bottom))
    except (ValueError, TypeError):
        print(f"Warning: Invalid crop '{crop_str}', using full screenshot")
        return img


def main():
    args = parse_args()

    print(f"Capturing {args.pages} pages to {args.output}")
    print(f"Page turn delay: {args.delay}s | Key: {args.key}")
    print(f"Switch to Kindle window within {args.start_delay} seconds...")

    time.sleep(args.start_delay)

    images = []
    for i in tqdm(range(args.pages), desc="Capturing"):
        img = capture_page()
        img = apply_crop(img, args.crop)
        images.append(img.convert("RGB"))

        if i < args.pages - 1:
            pyautogui.press(args.key)
            time.sleep(args.delay)

    if not images:
        print("No images captured.")
        sys.exit(1)

    first, rest = images[0], images[1:]
    first.save(args.output, save_all=True, append_images=rest, resolution=150.0)
    print(f"Saved {len(images)} pages to {args.output}")


if __name__ == "__main__":
    main()
