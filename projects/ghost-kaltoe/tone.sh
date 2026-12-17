#!/bin/bash
# 톤 비교: 변형별로 3장씩 렌더 후 한 시트로
cd "$(dirname "$0")"
PY="env -u PYTHONPATH $HOME/.hermes/profiles/kami/workspace/tools/blender3d/.venv/bin/python"
rm -rf qa/tone && mkdir -p qa/tone
run() { # name view exposure look
  $PY scene.py --out qa/tone/$1 --times 0.6,8.0,18.5 --scale 0.5 --samples 24 --view "$2" --exposure "$3" ${4:+--look "$4"} 2>&1 | grep -E "^done|Error|Traceback"
}
run a_agx_punchy AgX 0.0 "AgX - Punchy"
run b_agx_punchy_m05 AgX -0.4 "AgX - Punchy"
run c_std_m15 Standard -1.5 ""
run d_std_m10_mh Standard -1.0 "Medium High Contrast"
env -u PYTHONPATH uv run -q --with pillow python - <<'EOF'
import glob
from PIL import Image, ImageDraw
rows = sorted(glob.glob("qa/tone/*/"))
W, H = 270, 480
sh = Image.new("RGB", (W * 3 + 200, H * len(rows)), "black")
d = ImageDraw.Draw(sh)
for r, dpath in enumerate(rows):
    fs = sorted(glob.glob(dpath + "t_*.png"))
    d.text((6, r * H + 10), dpath.split("/")[-2], fill="yellow")
    for c, f in enumerate(fs):
        sh.paste(Image.open(f).convert("RGB").resize((W, H)), (200 + c * W, r * H))
sh.save("qa/tone/sheet.jpg", quality=88)
print("ok")
EOF
