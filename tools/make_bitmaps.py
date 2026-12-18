"""Render Greenroom theme bitmaps as 24-bit BMPs (supersampled, flattened on the theme background)."""
import sys, os
from PIL import Image, ImageDraw

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
S = 8  # supersample factor

BASE = (0x12, 0x12, 0x12)
SURF = (0x28, 0x28, 0x28)
TRACK = (0x4D, 0x4D, 0x4D)
GREEN = (0x1E, 0xD7, 0x60)
WHITE = (0xFF, 0xFF, 0xFF)
MUTED = (0xB3, 0xB3, 0xB3)


def canvas(w, h, bg):
    im = Image.new("RGB", (w * S, h * S), bg)
    return im, ImageDraw.Draw(im)


def save(im, w, h, name):
    im.resize((w, h), Image.LANCZOS).save(os.path.join(OUT, name), "BMP")


def stack(frames, name):
    w, h = frames[0].size
    out = Image.new("RGB", (w, h * len(frames)))
    for i, f in enumerate(frames):
        out.paste(f, (0, i * h))
    out.save(os.path.join(OUT, name), "BMP")


def frame(w, h, bg, painter):
    im, d = canvas(w, h, bg)
    painter(d, lambda v: v * S)
    return im.resize((w, h), Image.LANCZOS)


def line(d, k, pts, color, width):
    d.line([(k(x), k(y)) for x, y in pts], fill=color, width=int(k(width)), joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = k(width) / 2
        d.ellipse([k(x) - r, k(y) - r, k(x) + r, k(y) + r], fill=color)


# --- play / pause button: strip of 2 (1 = play, 2 = pause), 40x40 --------------
def play(d, k):
    d.ellipse([0, 0, k(40) - 1, k(40) - 1], fill=WHITE)
    d.polygon([(k(16), k(12)), (k(16), k(28)), (k(29), k(20))], fill=BASE)

def pause(d, k):
    d.ellipse([0, 0, k(40) - 1, k(40) - 1], fill=WHITE)
    d.rounded_rectangle([k(14), k(12), k(18.5), k(28)], radius=k(1), fill=BASE)
    d.rounded_rectangle([k(21.5), k(12), k(26), k(28)], radius=k(1), fill=BASE)

stack([frame(40, 40, BASE, play), frame(40, 40, BASE, pause)], "playpause.bmp")


# --- previous / next, 20x20 -----------------------------------------------------
def prev(d, k):
    d.rectangle([k(3), k(3), k(5.5), k(17)], fill=WHITE)
    d.polygon([(k(17), k(3)), (k(17), k(17)), (k(6.5), k(10))], fill=WHITE)

def nxt(d, k):
    d.rectangle([k(14.5), k(3), k(17), k(17)], fill=WHITE)
    d.polygon([(k(3), k(3)), (k(3), k(17)), (k(13.5), k(10))], fill=WHITE)

frame(20, 20, BASE, prev).save(os.path.join(OUT, "prev.bmp"), "BMP")
frame(20, 20, BASE, nxt).save(os.path.join(OUT, "next.bmp"), "BMP")


# --- shuffle: strip of 2 (1 = off, 2 = on), 18x18 ------------------------------
def shuffle(color, dot):
    def p(d, k):
        line(d, k, [(3, 13), (13.5, 3.5)], color, 1.6)
        line(d, k, [(10, 3.5), (14, 3.5), (14, 7.5)], color, 1.6)
        line(d, k, [(3, 4), (7, 8)], color, 1.6)
        line(d, k, [(10, 10), (14, 14)], color, 1.6)
        line(d, k, [(14, 10.5), (14, 14), (10.5, 14)], color, 1.6)
        if dot:
            d.ellipse([k(8), k(16), k(10), k(18)], fill=color)
    return p

stack([frame(18, 18, BASE, shuffle(MUTED, False)), frame(18, 18, BASE, shuffle(GREEN, True))], "shuffle.bmp")


# --- repeat: strip of 5 (off, all, one, shuffle, A-B), 18x18 -------------------
def repeat(color, mark, dot):
    def p(d, k):
        d.rounded_rectangle([k(2.5), k(4.5), k(15.5), k(12.5)], radius=k(3), outline=color, width=int(k(1.6)))
        d.polygon([(k(11), k(2)), (k(14), k(4.5)), (k(11), k(7))], fill=color)
        if mark == "1":
            d.ellipse([k(6), k(5.5), k(12), k(11.5)], fill=BASE)
            d.rectangle([k(8.4), k(6.5), k(9.8), k(10.5)], fill=color)
        if mark == "ab":
            d.ellipse([k(5), k(6.5), k(8), k(9.5)], fill=color)
            d.ellipse([k(10), k(6.5), k(13), k(9.5)], fill=color)
        if dot:
            d.ellipse([k(8), k(15.5), k(10), k(17.5)], fill=color)
    return p

stack([
    frame(18, 18, BASE, repeat(MUTED, None, False)),
    frame(18, 18, BASE, repeat(GREEN, None, True)),
    frame(18, 18, BASE, repeat(GREEN, "1", True)),
    frame(18, 18, BASE, shuffle(GREEN, True)),
    frame(18, 18, BASE, repeat(GREEN, "ab", True)),
], "repeat.bmp")


# --- progress bars ---------------------------------------------------------------
def bar(w, h, color, bg):
    def p(d, k):
        d.rounded_rectangle([0, 0, k(w) - 1, k(h) - 1], radius=k(h / 2), fill=color)
    return frame(w, h, bg, p)

bar(288, 4, GREEN, BASE).save(os.path.join(OUT, "pb_fill.bmp"), "BMP")
bar(288, 4, TRACK, BASE).save(os.path.join(OUT, "pb_bg.bmp"), "BMP")


# --- no-album-art placeholder, 116x116 --------------------------------------------
def noart(d, k):
    d.rounded_rectangle([0, 0, k(116) - 1, k(116) - 1], radius=k(4), fill=SURF)
    d.ellipse([k(40), k(64), k(56), k(78)], fill=MUTED)
    d.rectangle([k(53), k(36), k(56.5), k(71)], fill=MUTED)
    d.polygon([(k(56.5), k(36)), (k(74), k(42)), (k(74), k(48)), (k(56.5), k(43))], fill=MUTED)

frame(116, 116, BASE, noart).save(os.path.join(OUT, "noart.bmp"), "BMP")


# --- battery ---------------------------------------------------------------------
def batt_frame(d, k):
    d.rounded_rectangle([k(0.5), k(0.5), k(15.5), k(9.5)], radius=k(2), outline=MUTED, width=int(k(1)))
    d.rectangle([k(16.5), k(3), k(18), k(7)], fill=MUTED)

frame(18, 10, BASE, batt_frame).save(os.path.join(OUT, "batt_frame.bmp"), "BMP")
Image.new("RGB", (12, 6), GREEN).save(os.path.join(OUT, "batt_fill.bmp"), "BMP")

def bolt(d, k):
    d.polygon([(k(4), k(0)), (k(0), k(5.5)), (k(2.8), k(5.5)), (k(1.8), k(10)), (k(6), k(4)), (k(3.2), k(4))], fill=GREEN)

frame(6, 10, BASE, bolt).save(os.path.join(OUT, "bolt.bmp"), "BMP")


# --- mini player (SBS) -----------------------------------------------------------------
Image.new("RGB", (320, 40), SURF).save(os.path.join(OUT, "mini_bg.bmp"), "BMP")

def note(d, k):
    d.rounded_rectangle([0, 0, k(26) - 1, k(26) - 1], radius=k(3), fill=(0x3E, 0x3E, 0x3E))
    d.ellipse([k(7), k(15), k(12.5), k(20)], fill=MUTED)
    d.rectangle([k(11), k(6), k(12.5), k(17.5)], fill=MUTED)
    d.polygon([(k(12.5), k(6)), (k(19), k(8)), (k(19), k(10.5)), (k(12.5), k(8.5))], fill=MUTED)

frame(26, 26, SURF, note).save(os.path.join(OUT, "note.bmp"), "BMP")

def mini_play(d, k):
    d.polygon([(k(6), k(4)), (k(6), k(18)), (k(18), k(11))], fill=WHITE)

def mini_pause(d, k):
    d.rounded_rectangle([k(5), k(4), k(9), k(18)], radius=k(1), fill=WHITE)
    d.rounded_rectangle([k(13), k(4), k(17), k(18)], radius=k(1), fill=WHITE)

stack([frame(22, 22, SURF, mini_play), frame(22, 22, SURF, mini_pause)], "mini_pp.bmp")
bar(308, 2, GREEN, SURF).save(os.path.join(OUT, "mini_pb.bmp"), "BMP")
bar(308, 2, TRACK, SURF).save(os.path.join(OUT, "mini_pb_bg.bmp"), "BMP")

print("bitmaps:", sorted(os.listdir(OUT)))
