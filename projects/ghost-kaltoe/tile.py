import sys, glob
from PIL import Image, ImageDraw
fs = sorted(glob.glob(sys.argv[1] + "/t_*.png"))
ims = [Image.open(f).convert("RGB").resize((270, 480)) for f in fs]
sh = Image.new("RGB", (270 * len(ims), 500), "black")
d = ImageDraw.Draw(sh)
for i, (f, im) in enumerate(zip(fs, ims)):
    sh.paste(im, (i * 270, 20)); d.text((i * 270 + 4, 3), f.split("/")[-1], fill="yellow")
sh.save(sys.argv[1] + "/sheet.jpg", quality=88)
