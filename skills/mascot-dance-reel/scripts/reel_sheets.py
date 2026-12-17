#!/usr/bin/env python3
"""0.5 s contact sheets with time labels for every mp4 in <dir>/vids.

This Mac's ffmpeg has no drawtext, so labels are drawn in PIL.
Usage: env -u PYTHONPATH uv run -q --with pillow python reel_sheets.py <dir>
Writes <dir>/ana/<id>/sheetA.jpg (and sheetB.jpg when longer than 24 s).
"""
import glob, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

B = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
FF = "/opt/homebrew/bin/ffmpeg"
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 22)
for f in sorted(glob.glob(B + "/vids/*.mp4")):
    id = os.path.basename(f)[:-4]
    fd = f"{B}/ana/{id}/f"
    os.makedirs(fd, exist_ok=True)
    for x in glob.glob(fd + "/*.jpg"):
        os.remove(x)
    subprocess.run([FF, "-v", "error", "-i", f, "-vf", "fps=2,scale=216:384", fd + "/%04d.jpg"], check=True)
    fr = sorted(glob.glob(fd + "/*.jpg"))
    cols = 8
    rows = (len(fr) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 216, rows * 384), "black")
    d = ImageDraw.Draw(sheet)
    for i, p in enumerate(fr):
        x, y = (i % cols) * 216, (i // cols) * 384
        sheet.paste(Image.open(p), (x, y))
        d.rectangle([x, y, x + 62, y + 26], fill="black")
        d.text((x + 4, y + 2), f"{i * 0.5:.1f}s", fill="yellow", font=font)
    if rows > 6:
        h = (rows + 1) // 2
        sheet.crop((0, 0, cols * 216, h * 384)).save(f"{B}/ana/{id}/sheetA.jpg", quality=82)
        sheet.crop((0, h * 384, cols * 216, rows * 384)).save(f"{B}/ana/{id}/sheetB.jpg", quality=82)
    else:
        sheet.save(f"{B}/ana/{id}/sheetA.jpg", quality=82)
    print(id, len(fr), rows)
