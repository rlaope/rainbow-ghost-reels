"""Burn the two captions (mulgaebal style) over the frames and mux the score.

Start caption 0.15-3.2 s, end caption 16.0 s to the end. White heavy gothic, navy outline,
centered at the top band (cap top ~ y 230 on 1080x1920), pop-in with a small overshoot.
"""
import glob
import math
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FPS = 60
W, H = 1080, 1920
FONT = "/System/Library/Fonts/AppleSDGothicNeo.ttc"
NAVY = (27, 31, 77)
CAPS = [  # (t0, t1, text)
    (0.15, 3.2, "오늘은 진짜 칼퇴한다…"),
    (16.0, 99.0, "칼퇴한 사람 0명"),
]


def load_font(size):
    # AppleSDGothicNeo.ttc: try faces until we find Heavy
    for idx in range(0, 20):
        try:
            f = ImageFont.truetype(FONT, size, index=idx)
        except OSError:
            break
        if "Heavy" in " ".join(f.getname()):
            return f
    return ImageFont.truetype(FONT, size, index=0)


def caption_layer(text, size=74, stroke=9):
    f = load_font(size)
    im = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bb = d.textbbox((0, 0), text, font=f, stroke_width=stroke)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (W - tw) // 2 - bb[0]
    y = (260 - th) // 2 - bb[1]
    # soft drop shadow
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x, y + 6), text, font=f, fill=(20, 20, 60, 90), stroke_width=stroke,
                            stroke_fill=(20, 20, 60, 90))
    im = Image.alpha_composite(sh, im)
    d = ImageDraw.Draw(im)
    d.text((x, y), text, font=f, fill=(255, 255, 255, 255), stroke_width=stroke, stroke_fill=NAVY + (255,))
    return im, tw


def ease_out_back(x):
    x = max(0.0, min(1.0, x))
    c1 = 1.7
    return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


def main(frames_dir, score, out):
    files = sorted(glob.glob(frames_dir + "/f_*.png"))
    layers = []
    for t0, t1, txt in CAPS:
        im, tw = caption_layer(txt)
        assert tw <= W * 0.84, (txt, tw)
        layers.append((t0, t1, im))
    cmd = ["/opt/homebrew/bin/ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", score,
           "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    CY = 300  # caption band centre y (band 11-17% of 1920 = 211-326)
    for i, f in enumerate(files):
        t = i / FPS
        fr = Image.open(f).convert("RGBA")
        for t0, t1, im in layers:
            if not (t0 <= t < t1):
                continue
            u = (t - t0) / 0.22
            s = 0.6 + 0.4 * ease_out_back(u)
            a = min(1.0, u * 2.5)
            if t1 < 90 and t > t1 - 0.12:
                a *= max(0.0, (t1 - t) / 0.12)
            lw, lh = int(im.width * s), int(im.height * s)
            L = im.resize((lw, lh), Image.LANCZOS)
            if a < 1:
                arr = np.asarray(L).copy()
                arr[..., 3] = (arr[..., 3] * a).astype(np.uint8)
                L = Image.fromarray(arr)
            fr.alpha_composite(L, ((W - lw) // 2, CY - lh // 2))
        p.stdin.write(fr.convert("RGB").tobytes())
    p.stdin.close()
    sys.exit(p.wait())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
