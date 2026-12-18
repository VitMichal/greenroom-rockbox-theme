"""Minimal reader for Rockbox RB12 .fnt fonts (1-bit and 4-bit antialiased), for drawing previews with Pillow.

4-bit glyphs (depth 1) are stored row-major, two pixels per byte, low nibble first;
15 means empty and 0 means full ink (see tools/convttf.c in the Rockbox source).
"""
import struct
from PIL import Image


class RbFont:
    def __init__(self, path):
        data = open(path, "rb").read()
        if data[:4] != b"RB12":
            raise ValueError(f"{path}: not an RB12 font")
        (self.maxwidth, self.height, self.ascent, self.depth) = struct.unpack_from("<4H", data, 4)
        (self.firstchar, self.defaultchar, self.size,
         nbits, noffset, nwidth) = struct.unpack_from("<6I", data, 12)
        pos = 36
        self.bits = data[pos:pos + nbits]
        pos += nbits
        long_offsets = nbits >= 0xFFDB
        if long_offsets:
            pos = (pos + 3) & ~3
            self.offsets = struct.unpack_from(f"<{noffset}I", data, pos)
            pos += 4 * noffset
        else:
            pos = (pos + 1) & ~1
            self.offsets = struct.unpack_from(f"<{noffset}H", data, pos)
            pos += 2 * noffset
        self.widths = data[pos:pos + nwidth]
        self._cache = {}

    def _index(self, ch):
        i = ord(ch) - self.firstchar
        if i < 0 or i >= self.size:
            i = self.defaultchar - self.firstchar
        return i

    def width_of(self, ch):
        i = self._index(ch)
        return self.widths[i] if self.widths else self.maxwidth

    def textlength(self, text):
        return sum(self.width_of(c) for c in text)

    def glyph_mask(self, ch):
        """Return an 'L' image (0 = background, 255 = full ink) for one glyph."""
        i = self._index(ch)
        if i in self._cache:
            return self._cache[i]
        w, h = self.width_of(ch), self.height
        off = self.offsets[i] if self.offsets else i * ((w * h + 1) // 2)
        mask = Image.new("L", (max(w, 1), h), 0)
        px = mask.load()
        if self.depth == 1:
            for n in range(w * h):
                byte = self.bits[off + n // 2]
                v = (byte >> 4) if n % 2 else (byte & 0x0F)
                px[n % w, n // w] = round((15 - v) * 255 / 15)
        else:
            # 1-bit fonts: column strips of 8 rows, LSB at top
            stride = (h + 7) // 8
            for x in range(w):
                for y in range(h):
                    byte = self.bits[off + (y // 8) * w + x]
                    if byte >> (y % 8) & 1:
                        px[x, y] = 255
        self._cache[i] = mask
        return mask

    def draw(self, img, xy, text, fill):
        x, y = xy
        for ch in text:
            m = self.glyph_mask(ch)
            img.paste(Image.new("RGB", m.size, fill), (int(x), int(y)), m)
            x += self.width_of(ch)
