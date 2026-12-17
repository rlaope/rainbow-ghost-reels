import os, json, itertools
import numpy as np, librosa
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__))
meta = sorted(json.load(open(B + "/meta.json")), key=lambda r: -r["likes"])
ids = [r["id"] for r in meta]
# 1) 곡 재사용: onset envelope 교차상관 최대값 (0~1)
env = {}
for i in ids:
    y, sr = librosa.load(f"{B}/ana/{i}/audio.wav", sr=11025)
    o = librosa.onset.onset_strength(y=y, sr=sr, hop_length=256)
    env[i] = (o - o.mean()) / (o.std() + 1e-9)
def xc(a, b):
    n = min(len(a), len(b), 400)
    a2 = a[:n]
    best = 0
    for lag in range(0, max(1, len(b) - n), 4):
        seg = b[lag:lag + n]
        if len(seg) < n: break
        best = max(best, float(np.dot(a2, seg) / n))
    return best
groups = {}
for a, b in itertools.combinations(ids, 2):
    s = max(xc(env[a], env[b]), xc(env[b], env[a]))
    if s > 0.55:
        groups.setdefault(a, []).append((b, round(s, 2)))
print("SAME-SONG candidates (corr>0.55):")
for k, v in groups.items(): print(" ", k, v)
# 2) 자막 위치: 상단 30% 영역의 흰 글자+검은 외곽 픽셀 bbox (첫 프레임/마지막 프레임 원본 해상도)
import subprocess
for i in ids[:8]:
    for tag, args in [("first", ["-ss", "0.5"]), ("last", ["-sseof", "-0.5"])]:
        p = f"{B}/ana/{i}/{tag}_full.png"
        subprocess.run(["/opt/homebrew/bin/ffmpeg", "-v", "error", "-y", *args, "-i", f"{B}/vids/{i}.mp4", "-frames:v", "1", p])
        im = np.asarray(Image.open(p).convert("RGB")).astype(int)
        top = im[: int(im.shape[0] * 0.3)]
        white = (top.min(axis=2) > 235)
        dark = (top.max(axis=2) < 50)
        # 흰 픽셀 중 근처에 검은 외곽이 있는 행
        rows = np.where((white.sum(1) > 15) & (dark.sum(1) > 15))[0]
        if len(rows):
            cols = np.where(white[rows].sum(0) > 0)[0]
            print(f"{i} {tag}: text rows y={rows.min()}-{rows.max()} ({rows.min()/im.shape[0]*100:.1f}%-{rows.max()/im.shape[0]*100:.1f}%), x={cols.min()}-{cols.max()}")
        else:
            print(f"{i} {tag}: no top text")
