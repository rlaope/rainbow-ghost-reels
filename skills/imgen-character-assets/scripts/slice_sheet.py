#!/usr/bin/python3
"""Slice a generated sticker sheet (grid on near-white background) into square tiles.

Usage:
  /usr/bin/python3 slice_sheet.py SHEET.png --cols 5 --rows 2 --out DIR [--names a,b,c,...] [--tile 512]

Row and column cuts snap to the lowest-ink line within +-60px of the even split
(generated grids are not evenly spaced). Writes DIR/_check.png with red gaps for a vision clipping check.
"""
import argparse, os
import numpy as np
from PIL import Image

p = argparse.ArgumentParser()
p.add_argument('sheet'); p.add_argument('--cols', type=int, required=True)
p.add_argument('--rows', type=int, required=True); p.add_argument('--out', required=True)
p.add_argument('--names', default=''); p.add_argument('--tile', type=int, default=512)
p.add_argument('--thresh', type=int, default=40); p.add_argument('--window', type=int, default=60)
a = p.parse_args()

im = Image.open(a.sheet).convert('RGB'); W, H = im.size
arr = np.asarray(im).astype(int)
bg = arr[3, 3]
ink = np.abs(arr - bg).sum(2) > a.thresh

def snap(profile, target, window):
    lo, hi = max(1, target - window), min(len(profile) - 1, target + window)
    return min(range(lo, hi), key=lambda i: (profile[i], abs(i - target)))

ys = [0] + [snap(ink.sum(1), H * r // a.rows, a.window) for r in range(1, a.rows)] + [H]
names = [n for n in a.names.split(',') if n]
os.makedirs(a.out, exist_ok=True)
T = a.tile; gap = 16
chk = Image.new('RGB', (a.cols * (T + gap), a.rows * (T + gap)), 'red')
k = 0
for r in range(a.rows):
    col_prof = ink[ys[r]:ys[r + 1]].sum(0)
    xs = [0] + [snap(col_prof, W * c // a.cols, a.window) for c in range(1, a.cols)] + [W]
    print(f'row {r}: y={ys[r]}-{ys[r+1]} cuts={xs} ink_at_cuts={[int(col_prof[x]) for x in xs[1:-1]]}')
    for c in range(a.cols):
        t = im.crop((xs[c], ys[r], xs[c + 1], ys[r + 1]))
        s = max(t.size) + 20
        sq = Image.new('RGB', (s, s), tuple(int(v) for v in bg))
        sq.paste(t, ((s - t.width) // 2, (s - t.height) // 2))
        sq = sq.resize((T, T), Image.LANCZOS)
        name = names[k] if k < len(names) else f'{k+1:02d}'
        sq.save(os.path.join(a.out, f'{name}.png'))
        chk.paste(sq, (c * (T + gap), r * (T + gap))); k += 1
chk.save(os.path.join(a.out, '_check.png'))
print('wrote', k, 'tiles +', os.path.join(a.out, '_check.png'))
