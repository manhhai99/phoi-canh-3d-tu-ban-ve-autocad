# Watermark "Mạnh Hải & AI" góc dưới phải, chữ nghiêng
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
TEXT = "Mạnh Hải & AI"
FONT = "/usr/share/fonts/opentype/inter/Inter-MediumItalic.otf"

def make(W, H):
    fs = round(H * 0.030)               # 1080p -> ~32 px
    f = ImageFont.truetype(FONT, fs)
    pad = round(H * 0.028)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    l, t, r, b = f.getbbox(TEXT)
    x = W - pad - r; y = H - pad - b
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x + 1, y + 2), TEXT, font=f, fill=(0, 0, 0, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(max(1.5, fs / 12)))
    im.alpha_composite(sh)
    ImageDraw.Draw(im).text((x, y), TEXT, font=f, fill=(255, 255, 255, 235))
    return im

def stamp(src, dst):
    a = Image.open(src).convert("RGBA")
    a.alpha_composite(make(*a.size))
    a.convert("RGB").save(dst, quality=92)

if __name__ == "__main__":
    if sys.argv[1] == "png":            # wm.py png W H out.png
        make(int(sys.argv[2]), int(sys.argv[3])).save(sys.argv[4])
    else:                               # wm.py dir SRC_DIR DST_DIR
        s, d = sys.argv[2], sys.argv[3]; os.makedirs(d, exist_ok=True)
        for n in sorted(os.listdir(s)):
            if n.lower().endswith(".jpg"): stamp(os.path.join(s, n), os.path.join(d, n))
