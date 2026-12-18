"""Approximate render of greenroom.wps: theme bitmaps + Rockbox BDF fonts at the skin's viewport coordinates."""
import os, sys
from PIL import Image, ImageDraw, ImageFont, BdfFontFile

# usage: python3 tools/preview_wps.py <repo root> <out.png>
# ROCKBOX_FONTS must point at the fonts/ folder of a Rockbox source checkout (BDF files).
import tempfile
ROOT = sys.argv[1]
OUT = sys.argv[2]
IMG = os.path.join(ROOT, ".rockbox/wps/greenroom")
FONTS = os.environ.get("ROCKBOX_FONTS", os.path.join(ROOT, "../rockbox/fonts"))
CACHE = os.path.join(tempfile.gettempdir(), "greenroom-fontcache")
os.makedirs(CACHE, exist_ok=True)

BG = (0x12, 0x12, 0x12)
WHITE = (255, 255, 255)
MUTED = (0xB3, 0xB3, 0xB3)


def font(name):
    pil = os.path.join(CACHE, name + ".pil")
    if not os.path.exists(pil):
        with open(os.path.join(FONTS, name + ".bdf"), "rb") as fp:
            BdfFontFile.BdfFontFile(fp).save(os.path.join(CACHE, name))
    return ImageFont.load(pil)


F1 = font("15-Adobe-Helvetica")          # user font (theme cfg)
F2 = font("12-Adobe-Helvetica")
F3 = font("18-Adobe-Helvetica-Bold")
F4 = font("12-Adobe-Helvetica-Bold")


def bmp(name, sub=None, count=1):
    im = Image.open(os.path.join(IMG, name)).convert("RGB")
    if sub is None:
        return im
    h = im.height // count
    return im.crop((0, (sub - 1) * h, im.width, sub * h))


def cover():
    S = 8
    im = Image.new("RGB", (232 * S, 232 * S), (0x2B, 0x1D, 0x4A))
    d = ImageDraw.Draw(im)
    k = lambda v: v * S
    d.ellipse([k(104), k(24), k(216), k(136)], fill=(0xE8, 0x57, 0x6B))
    d.rectangle([0, k(140), k(232), k(232)], fill=(0x13, 0x28, 0x4A))
    d.polygon([(0, k(150)), (k(50), k(118)), (k(96), k(146)), (k(150), k(104)), (k(232), k(152)), (k(232), k(232)), (0, k(232))], fill=(0x0C, 0x1A, 0x33))
    d.rectangle([k(20), k(186), k(212), k(190)], fill=(0xF4, 0xC9, 0x5D))
    d.rectangle([k(20), k(198), k(140), k(202)], fill=(0xA9, 0x8E, 0x4C))
    return im.resize((116, 116), Image.LANCZOS)


class Screen:
    def __init__(self):
        self.im = Image.new("RGB", (320, 240), BG)

    def text(self, vp, f, color, left="", right=""):
        x, y, w, h = vp
        layer = Image.new("RGB", (w, h), BG)
        d = ImageDraw.Draw(layer)
        if left:
            d.text((0, 0), left, font=f, fill=color)
        if right:
            d.text((w - d.textlength(right, font=f), 0), right, font=f, fill=color)
        self.im.paste(layer, (x, y))   # viewport clips like Rockbox

    def image(self, vp, img, at):
        x, y = vp[0] + at[0], vp[1] + at[1]
        self.im.paste(img, (x, y))

    def bar(self, vp, rect, fill_name, frac, bg_name=None):
        bx, by, bw, bh = rect
        if bg_name:
            self.image(vp, bmp(bg_name).crop((0, 0, bw, bh)), (bx, by))
        n = round(bw * frac)
        if n:
            self.image(vp, bmp(fill_name).crop((0, 0, n, bh)), (bx, by))


def render(state):
    s = Screen()
    # status bar
    s.text((10, 3, 272, 14), F4, MUTED, "Now Playing", "21:47")
    batt = (286, 0, 34, 18)
    if state["charging"]:
        s.image(batt, bmp("bolt.bmp"), (2, 4))
    s.image(batt, bmp("batt_frame.bmp"), (10, 4))
    s.bar(batt, (12, 6, 12, 6), "batt_fill.bmp", state["battery"])
    # album art
    s.image((16, 28), cover() if state["art"] else bmp("noart.bmp"), (0, 0))
    # track info
    s.text((148, 32, 156, 14), F2, MUTED, "PLAYING FROM ALBUM")
    s.text((148, 46, 156, 14), F2, WHITE, state["album"])
    s.text((148, 68, 156, 24), F3, WHITE, state["title"])
    s.text((148, 94, 156, 18), F1, MUTED, state["artist"])
    s.text((148, 124, 156, 14), F2, MUTED, state["codec"] + "  ·  " + state["pos"])
    # progress
    s.bar((16, 152), (0, 2, 288, 4), "pb_fill.bmp", state["progress"], "pb_bg.bmp")
    s.text((16, 163, 288, 14), F2, MUTED, state["elapsed"], "-" + state["remaining"])
    # transport
    ctl = (0, 186)
    s.image(ctl, bmp("shuffle.bmp", 2 if state["shuffle"] else 1, 2), (23, 13))
    s.image(ctl, bmp("prev.bmp"), (81, 12))
    s.image(ctl, bmp("playpause.bmp", 2 if state["playing"] else 1, 2), (140, 2))
    s.image(ctl, bmp("next.bmp"), (219, 12))
    s.image(ctl, bmp("repeat.bmp", state["repeat"], 5), (279, 13))
    return s.im


playing = dict(charging=False, battery=0.7, art=True, album="Night Transit", title="Midnight Static",
               artist="Lowlight Hours", codec="FLAC", pos="3 / 11", progress=0.38, elapsed="1:24",
               remaining="2:17", shuffle=True, playing=True, repeat=1)
paused = dict(playing, charging=True, battery=0.4, art=False, album="Unknown album",
              title="A very long track title that will scroll", artist="Unknown artist", codec="MP3",
              pos="7 / 24", progress=0.81, elapsed="3:02", remaining="0:43", shuffle=False,
              playing=False, repeat=3)

SCALE = 2
shots = [render(playing), render(paused)]
for i, im in enumerate(shots):
    im.save(OUT.replace(".png", f"-{i + 1}x1.png"))
pad = 24
sheet = Image.new("RGB", (pad + len(shots) * (320 * SCALE + pad), 240 * SCALE + 2 * pad), (0x2A, 0x2A, 0x2A))
for i, im in enumerate(shots):
    sheet.paste(im.resize((320 * SCALE, 240 * SCALE), Image.NEAREST), (pad + i * (320 * SCALE + pad), pad))
sheet.save(OUT)
print("wrote", OUT)
