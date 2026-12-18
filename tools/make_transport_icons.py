"""Redraw Greenroom's shuffle (2 states) and repeat (5 states) strips, 18x18 each.
Icon body sits in y 1..13; an 'on' state adds a green dot underneath, as Spotify does."""
import sys, os
from PIL import Image, ImageDraw

OUT = sys.argv[1]
S = 16
W = 18
BG = (0x12, 0x12, 0x12)
MUTED = (0xB3, 0xB3, 0xB3)
GREEN = (0x1E, 0xD7, 0x60)
STROKE = 1.6


def k(v):
    return v * S


def bezier(p0, p1, p2, p3, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        pts.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return pts


def stroke(d, pts, c, w=STROKE):
    p = [(k(x), k(y)) for x, y in pts]
    d.line(p, fill=c, width=int(k(w)), joint="curve")
    r = k(w) / 2
    for x, y in p:
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)


def head_right(d, x, y, c):
    d.polygon([(k(x - 2.9), k(y - 2.3)), (k(x + 0.5), k(y)), (k(x - 2.9), k(y + 2.3))], fill=c)


def head_left(d, x, y, c):
    d.polygon([(k(x + 2.9), k(y - 2.3)), (k(x - 0.5), k(y)), (k(x + 2.9), k(y + 2.3))], fill=c)


def dot(d, c):
    d.ellipse([k(8), k(15.4), k(10), k(17.4)], fill=c)


def shuffle(d, c, bg):
    # rising path drawn first, then the falling path over it with a gap at the crossing
    up = [(1.8, 11)] + bezier((4, 11), (7.5, 11), (9.5, 4), (13, 4)) + [(13.6, 4)]
    down = [(1.8, 4)] + bezier((4, 4), (7.5, 4), (9.5, 11), (13, 11)) + [(13.6, 11)]
    stroke(d, up, c)
    stroke(d, down, bg, STROKE + 2.2)      # cut a gap through the first path
    stroke(d, down, c)
    head_right(d, 15.8, 4, c)
    head_right(d, 15.8, 11, c)


def loop(d, c, bg):
    # rounded loop y 3..12, a short gap + arrowhead on the top (running right) and bottom (running left)
    h = STROKE / 2
    d.rounded_rectangle([k(2.4 - h), k(3 - h), k(15.6 + h), k(12 + h)], radius=k(3.4), outline=c, width=int(k(STROKE)))
    d.rectangle([k(10.2), k(3 - h - 0.6), k(12.6), k(3 + h + 0.6)], fill=bg)
    d.rectangle([k(5.4), k(12 - h - 0.6), k(7.8), k(12 + h + 0.6)], fill=bg)
    head_right(d, 12.6, 3, c)
    head_left(d, 5.4, 12, c)


def repeat_icon(mark):
    def draw(d, c, bg):
        loop(d, c, bg)
        if mark == "one":
            d.rectangle([k(8.5), k(5.2), k(10.5), k(10)], fill=c)      # pixel-aligned stem
            d.polygon([(k(8.5), k(5.2)), (k(10.5), k(5.2)), (k(7), k(7.2)), (k(7), k(6.4))], fill=c)
        elif mark == "ab":
            d.ellipse([k(5.6), k(6.3), k(8.2), k(8.9)], fill=c)
            d.ellipse([k(9.8), k(6.3), k(12.4), k(8.9)], fill=c)
    return draw


def render(fn, color, with_dot):
    im = Image.new("RGB", (k(W), k(W)), BG)
    d = ImageDraw.Draw(im)
    fn(d, color, BG)
    if with_dot:
        dot(d, color)
    return im.resize((W, W), Image.LANCZOS)


def strip(frames, name):
    out = Image.new("RGB", (W, W * len(frames)), BG)
    for i, f in enumerate(frames):
        out.paste(f, (0, i * W))
    out.save(os.path.join(OUT, name), "BMP")
    return out


sh = strip([render(shuffle, MUTED, False), render(shuffle, GREEN, True)], "shuffle.bmp")
rp = strip([render(repeat_icon(None), MUTED, False),       # off
            render(repeat_icon(None), GREEN, True),        # all
            render(repeat_icon("one"), GREEN, True),       # one
            render(shuffle, GREEN, True),                  # shuffle
            render(repeat_icon("ab"), GREEN, True)],       # A-B
           "repeat.bmp")

# zoomed contact sheet for checking
sheet = Image.new("RGB", (7 * (W + 4) + 4, W + 8), (0x2A, 0x2A, 0x2A))
frames = [sh.crop((0, i * W, W, (i + 1) * W)) for i in range(2)] + [rp.crop((0, i * W, W, (i + 1) * W)) for i in range(5)]
for i, f in enumerate(frames):
    sheet.paste(f, (4 + i * (W + 4), 4))
sheet.resize((sheet.width * 8, sheet.height * 8), Image.NEAREST).save(sys.argv[2])
print("ok")
