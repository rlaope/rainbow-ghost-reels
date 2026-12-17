"""자막 미리보기: 렌더된 프레임 한 장에 시작/끝 자막을 얹어 저장."""
import sys
from PIL import Image
sys.path.insert(0, ".")
import compose as C

for path, txt, out in [
    ("frames/f_00036.png", C.CAPS[0][2], "qa/cap_start.png"),
    ("qa/s3/t_18.50.png", C.CAPS[1][2], "qa/cap_end.png"),
]:
    fr = Image.open(path).convert("RGBA").resize((C.W, C.H))
    im, tw = C.caption_layer(txt)
    print(txt, "width", tw, "font", " ".join(C.load_font(74).getname()))
    fr.alpha_composite(im, ((C.W - im.width) // 2, 300 - im.height // 2))
    fr.convert("RGB").save(out)
