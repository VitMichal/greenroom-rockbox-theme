"""Greenroom list icons: one 18x18 strip per state, indexed by Rockbox's enum themable_icons (Icon_Audio = 0 ... Icon_Rockbox = 31)."""
import sys, os
from PIL import Image, ImageDraw

OUT = sys.argv[1]
S = 8
N = 32
W = 18


def L(d, pts, c, w=1.7):
    p = [(x * S, y * S) for x, y in pts]
    d.line(p, fill=c, width=int(w * S), joint="curve")
    for x, y in (p[0], p[-1]):
        r = w * S / 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)

def R(d, x0, y0, x1, y1, c, w=1.7, r=2, fill=False):
    box = [x0 * S, y0 * S, x1 * S, y1 * S]
    if fill:
        d.rounded_rectangle(box, radius=r * S, fill=c)
    else:
        d.rounded_rectangle(box, radius=r * S, outline=c, width=int(w * S))

def E(d, x0, y0, x1, y1, c, w=1.7, fill=False):
    box = [x0 * S, y0 * S, x1 * S, y1 * S]
    if fill:
        d.ellipse(box, fill=c)
    else:
        d.ellipse(box, outline=c, width=int(w * S))

def P(d, pts, c):
    d.polygon([(x * S, y * S) for x, y in pts], fill=c)


def note(d, c):
    E(d, 3, 11.5, 8.5, 16, c, fill=True); L(d, [(7.6, 13.5), (7.6, 3), (14.5, 2), (14.5, 11.5)], c)
    E(d, 10, 10, 15.5, 14.5, c, fill=True)

def folder(d, c):
    L(d, [(2, 4), (7, 4), (9, 6), (16, 6), (16, 15), (2, 15), (2, 4)], c)

def playlist(d, c):
    L(d, [(2, 4), (11, 4)], c); L(d, [(2, 9), (11, 9)], c); L(d, [(2, 14), (7, 14)], c)
    E(d, 9.5, 11.5, 13.5, 15.5, c, fill=True); L(d, [(13.2, 13.5), (13.2, 6.5), (16, 7.5)], c)

def tri_right(d, c):
    P(d, [(5, 3), (5, 15), (15, 9)], c)

def tri_left(d, c):
    P(d, [(13, 3), (13, 15), (3, 9)], c)

def chip(d, c):
    R(d, 4, 4, 14, 14, c)
    for v in (7, 11):
        L(d, [(v, 1.5), (v, 3)], c); L(d, [(v, 15), (v, 16.5)], c); L(d, [(1.5, v), (3, v)], c); L(d, [(15, v), (16.5, v)], c)

def font(d, c):
    L(d, [(3, 15), (9, 2.5), (15, 15)], c); L(d, [(5.5, 10.5), (12.5, 10.5)], c)

def globe(d, c):
    E(d, 2, 2, 16, 16, c); E(d, 6, 2, 12, 16, c, w=1.4); L(d, [(2.5, 9), (15.5, 9)], c, 1.4)

def sliders(d, c):
    for y, k in ((4, 11), (9, 5), (14, 9)):
        L(d, [(2, y), (16, y)], c, 1.5); E(d, k - 2, y - 2, k + 2, y + 2, c, fill=True)

def grid(d, c):
    for x in (2.5, 10):
        for y in (2.5, 10):
            R(d, x, y, x + 5.5, y + 5.5, c, r=1.5)

def bookmark(d, c):
    L(d, [(4.5, 2), (13.5, 2), (13.5, 16), (9, 12), (4.5, 16), (4.5, 2)], c)

def star(d, c):
    import math
    pts = []
    for i in range(10):
        r = 7.5 if i % 2 == 0 else 3.2
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((9 + r * math.cos(a), 9.5 + r * math.sin(a)))
    P(d, pts, c)

def queued(d, c):
    L(d, [(2, 4), (11, 4)], c); L(d, [(2, 9), (11, 9)], c); L(d, [(2, 14), (8, 14)], c)
    L(d, [(13.5, 10), (13.5, 16)], c); L(d, [(10.5, 13), (16.5, 13)], c)

def moving(d, c):
    L(d, [(9, 2), (9, 16)], c); L(d, [(6, 5), (9, 2), (12, 5)], c); L(d, [(6, 13), (9, 16), (12, 13)], c)

def keyboard(d, c):
    R(d, 1.5, 4, 16.5, 14, c)
    for x in (5, 9, 13):
        E(d, x - 0.9, 6.6, x + 0.9, 8.4, c, fill=True)
    L(d, [(5.5, 11), (12.5, 11)], c, 1.5)

def question(d, c):
    E(d, 2, 2, 16, 16, c); L(d, [(6.8, 7), (7.5, 5.3), (9, 4.8), (10.8, 5.6), (11.2, 7.2), (9, 9), (9, 10.5)], c, 1.5)
    E(d, 8.1, 12.2, 9.9, 14, c, fill=True)

def bolt(d, c):
    P(d, [(10.5, 1.5), (3.5, 10), (8.5, 10), (7, 16.5), (14.5, 7.5), (9.5, 7.5)], c)

def chev_right(d, c):
    L(d, [(7, 3.5), (12.5, 9), (7, 14.5)], c, 2)

def chev_down(d, c):
    L(d, [(3.5, 7), (9, 12.5), (14.5, 7)], c, 2)

def rec(d, c):
    E(d, 2, 2, 16, 16, c); E(d, 5.5, 5.5, 12.5, 12.5, c, fill=True)

def mic(d, c):
    R(d, 6, 1.5, 12, 11, c, r=3); L(d, [(3.5, 8.5), (3.5, 9.5), (6, 12.8), (9, 13.5), (12, 12.8), (14.5, 9.5), (14.5, 8.5)], c, 1.5)
    L(d, [(9, 13.5), (9, 16.5)], c, 1.5)

def gear(d, c):
    import math
    for i in range(8):
        a = i * math.pi / 4
        L(d, [(9 + 5.5 * math.cos(a), 9 + 5.5 * math.sin(a)), (9 + 7.3 * math.cos(a), 9 + 7.3 * math.sin(a))], c, 2.4)
    E(d, 3.8, 3.8, 14.2, 14.2, c, w=2); E(d, 7, 7, 11, 11, c, w=1.6)

def info(d, c):
    E(d, 2, 2, 16, 16, c); L(d, [(9, 8.5), (9, 12.5)], c); E(d, 8.1, 4.6, 9.9, 6.4, c, fill=True)

def playback(d, c):
    E(d, 1.5, 1.5, 16.5, 16.5, c); P(d, [(7, 5.5), (7, 12.5), (13, 9)], c)

def display(d, c):
    R(d, 1.5, 2.5, 16.5, 12.5, c); L(d, [(6, 16), (12, 16)], c); L(d, [(9, 12.5), (9, 16)], c)

def remote(d, c):
    R(d, 5.5, 1.5, 12.5, 16.5, c); E(d, 7.6, 4, 10.4, 6.8, c, fill=True); L(d, [(7.5, 10.5), (10.5, 10.5)], c, 1.4); L(d, [(7.5, 13.5), (10.5, 13.5)], c, 1.4)

def radio(d, c):
    R(d, 1.5, 6, 16.5, 16, c); L(d, [(4, 6), (13, 2)], c, 1.4); E(d, 9.5, 8.5, 14.5, 13.5, c, w=1.5); L(d, [(4, 9.5), (7, 9.5)], c, 1.4); L(d, [(4, 12.5), (7, 12.5)], c, 1.4)

def eq(d, c):
    for x, h in ((3, 8), (7, 3), (11, 10), (15, 5)):
        L(d, [(x, 16), (x, h)], c, 2.2)

def home(d, c):
    L(d, [(2, 8.5), (9, 2.5), (16, 8.5)], c); L(d, [(4, 7.5), (4, 16), (14, 16), (14, 7.5)], c); R(d, 7.5, 11, 10.5, 16, c, fill=True, r=0.5)


ICONS = [note, folder, playlist, tri_right, playback, chip, font, globe, sliders, grid,
         bookmark, star, queued, moving, keyboard, tri_left, question, sliders, bolt, chev_right,
         gear, rec, mic, gear, info, playback, display, remote, radio, folder, eq, home]
assert len(ICONS) == N


def strip(bg, fg, name):
    out = Image.new("RGB", (W, W * N), bg)
    for i, fn in enumerate(ICONS):
        im = Image.new("RGB", (W * S, W * S), bg)
        fn(ImageDraw.Draw(im), fg)
        out.paste(im.resize((W, W), Image.LANCZOS), (0, i * W))
    out.save(os.path.join(OUT, name), "BMP")


strip((0x12, 0x12, 0x12), (0xB3, 0xB3, 0xB3), "list_icons.bmp")
strip((0x2A, 0x2A, 0x2A), (0x1E, 0xD7, 0x60), "list_icons_sel.bmp")
print("ok")
