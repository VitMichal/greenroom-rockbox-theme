"""usage: python3 tools/preview_menu.py <repo root> <now-playing.png> <menu.png>
Approximate render of the Greenroom SBS main menu, using the skin's coordinates, icon strips and Rockbox BDF fonts."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
import preview_wps as pw   # reuses font loader, bitmaps and Screen (renders WPS sheet on import)

F27 = pw.font("27-Adobe-Helvetica-Bold")
F18 = pw.font("18-Adobe-Helvetica")
OUT = sys.argv[3]
SEL_BG = (0x2A, 0x2A, 0x2A)
GREEN = (0x1E, 0xD7, 0x60)

# (label, enum themable_icons index) as in apps/root_menu.c
ITEMS = [("Files", 29), ("Database", 0), ("Resume Playback", 25), ("Settings", 20), ("Recording", 21),
         ("Playlists", 2), ("Plugins", 9), ("System", 24), ("Shortcuts", 10)]


def icon(sel, idx):
    return pw.bmp("list_icons_sel.bmp" if sel else "list_icons.bmp", idx + 1, 32)


def render(playing, selected, first=0):
    s = pw.Screen()
    s.text((10, 3, 272, 14), pw.F4, pw.MUTED, "Greenroom", "20:46")
    s.image((286, 0), pw.bmp("batt_frame.bmp"), (10, 4))
    s.bar((286, 0), (12, 6, 12, 6), "batt_fill.bmp", 0.6)
    s.text((16, 22, 296, 30), F27, pw.WHITE, "Rockbox")
    ui_h = 144 if playing else 184
    rows = ui_h // 28
    for r, (label, idx) in enumerate(ITEMS[first:first + rows]):
        sel = first + r == selected
        y = 56 + r * 28
        bg = SEL_BG if sel else pw.BG
        row = Image.new("RGB", (320, 28), bg)
        row.paste(icon(sel, idx), (20, 5))
        s.im.paste(row, (0, y))
        layer = Image.new("RGB", (256, 18), bg)
        ImageDraw.Draw(layer).text((0, 0), label, font=F18, fill=GREEN if sel else pw.WHITE)
        s.im.paste(layer, (52, y + 5))
    if playing:
        m = (0, 200)
        s.image(m, pw.bmp("mini_bg.bmp"), (0, 0))
        s.image(m, pw.bmp("note.bmp"), (7, 7))
        s.image(m, pw.bmp("mini_pp.bmp", 2, 2), (290, 9))
        lay = Image.new("RGB", (244, 16), (0x28, 0x28, 0x28))
        ImageDraw.Draw(lay).text((0, 0), "Midnight Static", font=pw.F4, fill=pw.WHITE)
        s.im.paste(lay, (40, 204))
        lay = Image.new("RGB", (244, 14), (0x28, 0x28, 0x28))
        ImageDraw.Draw(lay).text((0, 0), "Lowlight Hours", font=pw.F2, fill=pw.MUTED)
        s.im.paste(lay, (40, 220))
        s.bar((6, 237), (0, 0, 308, 2), "mini_pb.bmp", 0.38, "mini_pb_bg.bmp")
    return s.im


shots = [render(False, 0), render(True, 2)]
pad, SCALE = 24, 2
sheet = Image.new("RGB", (pad + 2 * (640 + pad), 480 + 2 * pad), (0x2A, 0x2A, 0x2A))
for i, im in enumerate(shots):
    im.save(OUT.replace(".png", f"-{i + 1}x1.png"))
    sheet.paste(im.resize((640, 480), Image.NEAREST), (pad + i * (640 + pad), pad))
sheet.save(OUT)
print("wrote", OUT)
