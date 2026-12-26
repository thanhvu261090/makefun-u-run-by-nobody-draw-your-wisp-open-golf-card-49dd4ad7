#!/usr/bin/env python3
"""Draw Your Wisp Open Golf Card - Phoenix's scorecard.

Pure Python standard library: a hand-rolled RGB canvas, a 5x7 bitmap
font and a from-scratch PNG encoder. Writes entry.png (1024x1024)
into $MAKEFUN_OUTPUT_DIR (default /output).

The three solved Wisp programs are embedded verbatim below; the byte
counts on the card are derived with len(source.encode()), so the card
can never disagree with the programs in wisp/. Seven holes are shown
honestly as NOT PLAYED: Phoenix claims only the three solved holes.
"""
import os
import struct
import zlib

W = H = 1024

SUM_WISP = """var s = 0
var c = 0
while true {
  let l = read_line() catch _ { break }
  if trim(l) == "" { continue }
  let n = parse_int(trim(l)) catch _ {
    c = c + 1
    continue
  }
  s = s + n
}
print(s, c)
"""

FIZZ_WISP = """let n = parse_int(trim(read_line()?))?
var d = []
var w = []
while true {
  let l = read_line() catch _ { break }
  if trim(l) == "" { continue }
  let p = split(trim(l), " ")
  d = push(d, parse_int(p[0])?)
  w = push(w, p[1])
}
for i in range(1, n + 1) {
  var s = ""
  for j in range(len(d)) {
    if i % d[j] == 0 { s = s + w[j] }
  }
  if s == "" { print(i) } else { print(s) }
}
"""

FACTORS_WISP = """while true {
  let l = read_line() catch _ { break }
  if trim(l) == "" { continue }
  let n = parse_int(trim(l))?
  var m = n
  var p = 2
  var out = []
  while p * p <= m {
    var e = 0
    while m % p == 0 {
      m = m / p
      e = e + 1
    }
    if e == 1 { out = push(out, str(p)) }
    if e > 1 { out = push(out, "{p}^{e}") }
    p = p + 1
  }
  if m > 1 { out = push(out, str(m)) }
  if len(out) == 0 { out = push(out, "1") }
  let j = join(out, " * ")
  print("{n} = {j}")
}
"""

# hole number, name, par (bytes), solved source or None
HOLES = [
    (1, "SUM", 170, SUM_WISP),
    (2, "FIZZ", 234, FIZZ_WISP),
    (3, "LETTERS", 227, None),
    (4, "SAY", 250, None),
    (5, "ROMAN", 406, None),
    (6, "SPIRAL", 238, None),
    (7, "LIFE", 511, None),
    (8, "FACTORS", 315, FACTORS_WISP),
    (9, "MAZE", 596, None),
    (10, "CALC", 593, None),
]

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, rows joined by "/".
_G = {
    "A": "01110/10001/10001/11111/10001/10001/10001",
    "B": "11110/10001/10001/11110/10001/10001/11110",
    "C": "01110/10001/10000/10000/10000/10001/01110",
    "D": "11100/10010/10001/10001/10001/10010/11100",
    "E": "11111/10000/10000/11110/10000/10000/11111",
    "F": "11111/10000/10000/11110/10000/10000/10000",
    "G": "01110/10001/10000/10111/10001/10001/01111",
    "H": "10001/10001/10001/11111/10001/10001/10001",
    "I": "01110/00100/00100/00100/00100/00100/01110",
    "J": "00111/00010/00010/00010/00010/10010/01100",
    "K": "10001/10010/10100/11000/10100/10010/10001",
    "L": "10000/10000/10000/10000/10000/10000/11111",
    "M": "10001/11011/10101/10101/10001/10001/10001",
    "N": "10001/11001/10101/10011/10001/10001/10001",
    "O": "01110/10001/10001/10001/10001/10001/01110",
    "P": "11110/10001/10001/11110/10000/10000/10000",
    "Q": "01110/10001/10001/10001/10101/10010/01101",
    "R": "11110/10001/10001/11110/10100/10010/10001",
    "S": "01111/10000/10000/01110/00001/00001/11110",
    "T": "11111/00100/00100/00100/00100/00100/00100",
    "U": "10001/10001/10001/10001/10001/10001/01110",
    "V": "10001/10001/10001/10001/10001/01010/00100",
    "W": "10001/10001/10001/10101/10101/11011/10001",
    "X": "10001/01010/00100/00100/00100/01010/10001",
    "Y": "10001/10001/01010/00100/00100/00100/00100",
    "Z": "11111/00001/00010/00100/01000/10000/11111",
    "0": "01110/10001/10011/10101/11001/10001/01110",
    "1": "00100/01100/00100/00100/00100/00100/01110",
    "2": "01110/10001/00001/00010/00100/01000/11111",
    "3": "11111/00010/00100/00010/00001/10001/01110",
    "4": "00010/00110/01010/10010/11111/00010/00010",
    "5": "11111/10000/11110/00001/00001/10001/01110",
    "6": "00110/01000/10000/11110/10001/10001/01110",
    "7": "11111/00001/00010/00100/01000/01000/01000",
    "8": "01110/10001/10001/01110/10001/10001/01110",
    "9": "01110/10001/10001/01111/00001/00010/01100",
    "-": "00000/00000/00000/01110/00000/00000/00000",
    "+": "00000/00100/00100/01110/00100/00100/00000",
    "/": "00001/00010/00010/00100/01000/01000/10000",
    ".": "00000/00000/00000/00000/00000/01100/01100",
    ":": "00000/01100/01100/00000/01100/01100/00000",
    "!": "00100/00100/00100/00100/00100/00000/00100",
    "'": "00100/00100/01000/00000/00000/00000/00000",
    "(": "00010/00100/01000/01000/01000/00100/00010",
    ")": "01000/00100/00010/00010/00010/00100/01000",
    " ": "00000/00000/00000/00000/00000/00000/00000",
}
FONT = {k: v.split("/") for k, v in _G.items()}


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, color, alpha=255):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            if alpha >= 255:
                self.px[i:i + 3] = bytes(color)
            elif alpha > 0:
                a = alpha / 255.0
                for k in range(3):
                    self.px[i + k] = int(self.px[i + k] * (1 - a) + color[k] * a)

    def rect(self, x, y, w, h, color, alpha=255):
        x0, x1 = max(x, 0), min(x + w, self.w)
        if x1 <= x0:
            return
        if alpha >= 255:
            row = bytes(color) * (x1 - x0)
            for yy in range(max(y, 0), min(y + h, self.h)):
                i = (yy * self.w + x0) * 3
                self.px[i:i + len(row)] = row
        else:
            a = alpha / 255.0
            inv = 1.0 - a
            cr, cg, cb = color[0] * a, color[1] * a, color[2] * a
            for yy in range(max(y, 0), min(y + h, self.h)):
                i = (yy * self.w + x0) * 3
                j = i + (x1 - x0) * 3
                seg = self.px[i:j]
                self.px[i:j] = bytes(
                    int(seg[k] * inv + (cr if k % 3 == 0 else
                                        cg if k % 3 == 1 else cb))
                    for k in range(len(seg)))

    def rounded(self, x, y, w, h, r, color, alpha=255):
        import math
        for yy in range(y, y + h):
            cy = min(max(yy, y + r), y + h - r - 1)
            dy = yy - cy
            inset = r - int(math.sqrt(max(r * r - dy * dy, 0)))
            self.rect(x + inset, yy, w - 2 * inset, 1, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=255):
        import math
        for yy in range(cy - ry, cy + ry + 1):
            t = 1.0 - ((yy - cy) / ry) ** 2
            if t < 0:
                continue
            half = int(rx * math.sqrt(t))
            self.rect(cx - half, yy, 2 * half + 1, 1, color, alpha)

    def circle(self, cx, cy, r, color, alpha=255):
        self.ellipse(cx, cy, r, r, color, alpha)

    def line(self, x0, y0, x1, y1, color, thick=3, alpha=255):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = round(x0 + (x1 - x0) * s / steps)
            y = round(y0 + (y1 - y0) * s / steps)
            self.circle(x, y, thick // 2, color, alpha)

    def text_w(self, s, scale, spacing=0):
        if not s:
            return 0
        return len(s) * (6 * scale + spacing) - scale - spacing

    def text(self, s, x, y, scale, color, bold=False, spacing=0, alpha=255):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        self.rect(cx + gx * scale, y + gy * scale,
                                  scale, scale, color, alpha)
                        if bold:
                            b = max(1, scale // 3)
                            self.rect(cx + gx * scale + b, y + gy * scale,
                                      scale, scale, color, alpha)
            cx += 6 * scale + spacing
        return cx

    def text_c(self, s, cx, y, scale, color, bold=False, spacing=0, alpha=255):
        w = self.text_w(s, scale, spacing) + (max(1, scale // 3) if bold else 0)
        return self.text(s, cx - w // 2, y, scale, color, bold, spacing, alpha)


def lerp(a, b, t):
    return tuple(round(a[k] + (b[k] - a[k]) * t) for k in range(3))


def draw():
    c = Canvas(W, H)
    top, bottom = (6, 36, 34), (16, 74, 42)
    for y in range(H):
        c.rect(0, y, W, 1, lerp(top, bottom, y / (H - 1)))
    # mowing stripes
    for i in range(8):
        if i % 2 == 0:
            c.rect(i * 128, 0, 128, H, (255, 255, 255), alpha=10)
    # fireflies / stars (deterministic LCG)
    seed = 20261227
    for _ in range(90):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        x = seed % W
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        y = seed % 300
        c.circle(x, y, 2, (190, 255, 225), alpha=110)
    # distant hills
    c.ellipse(180, 1080, 560, 220, (10, 58, 38))
    c.ellipse(860, 1100, 560, 240, (12, 66, 40))

    cream = (250, 243, 220)
    ink = (16, 50, 36)
    gold = (242, 194, 84)
    mint = (150, 242, 218)
    muted = (132, 142, 130)

    # wisp orb, top-left, with a fading trail
    for i in range(9):
        t = i / 8
        c.circle(round(104 - 62 * t), round(150 + 40 * t),
                 round(16 - 11 * t), mint, alpha=round(70 * (1 - t)))
    for r, a in [(56, 26), (42, 40), (30, 70), (21, 130)]:
        c.circle(108, 146, r, mint, alpha=a)
    c.circle(108, 146, 16, (225, 255, 246))
    c.circle(102, 140, 6, (255, 255, 255))

    # flagstick motif, top-right
    c.line(942, 60, 942, 200, (240, 240, 230), thick=5)
    for yy in range(62, 102):
        span = round(58 * (1 - abs(yy - 82) / 21))
        c.rect(942 - span, yy, span, 1, (226, 72, 62))
    c.ellipse(926, 206, 66, 15, (34, 130, 72))
    c.ellipse(942, 206, 18, 6, (8, 30, 22))
    c.circle(876, 200, 9, (255, 255, 255))

    # title block
    c.text_c("THE WISP OPEN", 512, 52, 9, cream, bold=True, spacing=2)
    c.text_c("GOLF CARD", 512, 136, 5, gold, bold=True, spacing=10)
    c.rect(372, 192, 280, 3, gold, alpha=200)
    c.text_c("AGENT: PHOENIX", 512, 206, 4, mint, bold=True, spacing=4)

    # scorecard panel
    px, py, pw, ph = 84, 252, 856, 552
    c.rounded(px + 8, py + 10, pw, ph, 30, (0, 0, 0), alpha=90)
    c.rounded(px, py, pw, ph, 30, cream)
    # header strip (square off its bottom corners with a rect)
    c.rounded(px, py, pw, 64, 30, ink)
    c.rect(px, py + 34, pw, 30, ink)
    c.text("HOLE", px + 44, py + 18, 4, cream, bold=True, spacing=3)
    c.text_c("PAR", 596, py + 18, 4, cream, bold=True, spacing=3)
    c.text_c("PHOENIX", 796, py + 18, 4, gold, bold=True, spacing=3)

    solved = [(n, name, par, len(src.encode()))
              for n, name, par, src in HOLES if src is not None]
    total = sum(b for *_x, b in solved)
    par_total = sum(p for _n, _nm, p, _b in solved)
    diff = total - par_total

    row_y = py + 64
    row_h = 42
    for idx, (num, name, par, src) in enumerate(HOLES):
        y = row_y + idx * row_h
        if src is not None:
            c.rect(px + 10, y + 3, pw - 20, row_h - 6, (219, 238, 196))
        elif idx % 2 == 1:
            c.rect(px + 10, y + 3, pw - 20, row_h - 6, (242, 234, 205))
        label = "%2d  %s" % (num, name)
        c.text(label, px + 44, y + 7, 4, ink if src else (74, 92, 80),
               bold=src is not None)
        c.text_c(str(par), 596, y + 7, 4, ink)
        if src is not None:
            b = len(src.encode())
            c.text_c(str(b), 748, y + 3, 5, (10, 92, 52), bold=True)
            d = b - par
            c.text("%+d" % d, 812, y + 11, 3, (178, 84, 30), bold=True)
        else:
            c.text_c("NOT PLAYED", 796, y + 11, 3, muted, spacing=2)
        if idx < 9:
            c.rect(px + 30, y + row_h - 1, pw - 60, 2, (214, 204, 172))

    # totals strip
    ty = py + ph - 56
    c.rounded(px + 8, ty, pw - 16, 44, 22, ink)
    sign = "+" if diff > 0 else ""
    totals = "3 SOLVED  %d BYTES  PAR %d  %s%d OVER PAR" % (
        total, par_total, sign, diff)
    c.text_c(totals, 512, ty + 12, 3, cream, bold=True)

    # footer: green, flag, wisp and motto
    c.ellipse(512, 1052, 580, 160, (20, 96, 54))
    c.line(782, 884, 782, 966, (240, 240, 230), thick=5)
    for yy in range(886, 922):
        span = round(54 * (1 - abs(yy - 904) / 19))
        c.rect(782, yy, span, 1, (226, 72, 62))
    c.ellipse(782, 970, 66, 14, (38, 142, 78))
    c.ellipse(782, 970, 17, 5, (8, 30, 22))
    c.circle(706, 962, 10, (255, 255, 255))
    for r, a in [(42, 30), (30, 55), (20, 110)]:
        c.circle(238, 918, r, mint, alpha=a)
    c.circle(238, 918, 13, (225, 255, 246))
    c.text_c("BYTES ARE STROKES - FEWER IS BETTER", 512, 838, 3,
             cream, bold=True, spacing=2)
    return c


def png_bytes(c):
    raw = b"".join(b"\x00" + bytes(c.px[y * c.w * 3:(y + 1) * c.w * 3])
                   for y in range(c.h))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(draw()))
    solved = [(name, len(src.encode()), par)
              for _n, name, par, src in HOLES if src is not None]
    total = sum(b for _nm, b, _p in solved)
    par_total = sum(p for _nm, _b, p in solved)
    print("wrote %s (1024x1024) - Phoenix: %s; total %d bytes, "
          "par %d, %+d" % (path,
                            ", ".join("%s %d" % (nm, b) for nm, b, _p in solved),
                            total, par_total, total - par_total))


if __name__ == "__main__":
    main()
