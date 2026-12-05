"""Render a one-page newspaper front page as a 1024x1024 PNG.

Pure standard library: a hand-drawn 5x7 bitmap font, a flat pixel
canvas, and a minimal PNG writer built on struct + zlib.
Deterministic: no network, no randomness, no timestamps.
"""

import os
import struct
import zlib

# ---------------------------------------------------------------- font
# Each glyph is 7 rows of 5 bits; bit 4 is the leftmost pixel.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1C, 0x12, 0x11, 0x11, 0x11, 0x12, 0x1C),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x0A, 0x04, 0x04, 0x04, 0x0A, 0x11),
    "Y": (0x11, 0x0A, 0x04, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "a": (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    "b": (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x1E),
    "c": (0x00, 0x00, 0x0E, 0x10, 0x10, 0x11, 0x0E),
    "d": (0x01, 0x01, 0x0D, 0x13, 0x11, 0x11, 0x0F),
    "e": (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    "f": (0x06, 0x08, 0x1E, 0x08, 0x08, 0x08, 0x08),
    "g": (0x00, 0x00, 0x0F, 0x11, 0x0F, 0x01, 0x0E),
    "h": (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x11),
    "i": (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    "j": (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    "k": (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    "l": (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "m": (0x00, 0x00, 0x1A, 0x15, 0x15, 0x15, 0x15),
    "n": (0x00, 0x00, 0x16, 0x19, 0x11, 0x11, 0x11),
    "o": (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    "p": (0x00, 0x00, 0x1E, 0x11, 0x1E, 0x10, 0x10),
    "q": (0x00, 0x00, 0x0D, 0x13, 0x0F, 0x01, 0x01),
    "r": (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    "s": (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    "t": (0x08, 0x08, 0x1E, 0x08, 0x08, 0x09, 0x06),
    "u": (0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D),
    "v": (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "w": (0x00, 0x00, 0x11, 0x15, 0x15, 0x15, 0x0A),
    "x": (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    "y": (0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "z": (0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    "3": (0x0E, 0x11, 0x01, 0x06, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    "-": (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "%": (0x18, 0x19, 0x02, 0x04, 0x08, 0x13, 0x03),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
}

W = H = 1024

# ------------------------------------------------------------- colours
PAPER = (243, 236, 214)
CREAM = (248, 243, 226)
INK = (32, 30, 34)
MAROON = (104, 16, 30)
RED = (168, 28, 34)
GREY = (120, 116, 108)

ORANGE = (192, 118, 18)
PURPLE = (128, 38, 138)
TEAL = (0, 108, 108)
BLUE = (28, 78, 158)
GREEN = (28, 118, 58)
DARKBLUE = (22, 52, 128)
OCHRE = (178, 118, 22)


# -------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(col)

    def rect(self, x, y, w, h, col):
        # Clip once, then fill whole rows with a single slice write each:
        # rect() is the hot path for every glyph block, so avoid per-pixel
        # bounds checks here (disc() and set() still clip individually).
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(col) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x, y, w, h, col, t=2):
        self.rect(x, y, w, t, col)
        self.rect(x, y + h - t, w, t, col)
        self.rect(x, y, t, h, col)
        self.rect(x + w - t, y, t, h, col)

    def disc(self, cx, cy, r, col):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, col)

    def text(self, x, y, s, scale, col, bold=False):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT["?"])
            for row in range(7):
                bits = glyph[row]
                for col_i in range(5):
                    if bits & (1 << (4 - col_i)):
                        self.rect(cx + col_i * scale, y + row * scale,
                                  scale, scale, col)
                        if bold:
                            self.rect(cx + col_i * scale + 1,
                                      y + row * scale, scale, scale, col)
            cx += 6 * scale
        return cx - x

    def text_w(self, s, scale):
        return len(s) * 6 * scale

    def centered(self, y, s, scale, col, bold=False):
        x = (self.w - self.text_w(s, scale)) // 2
        self.text(x, y, s, scale, col, bold)


# ---------------------------------------------------------- PNG writer
def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for yy in range(canvas.h):
        raw.append(0)
        raw += canvas.px[yy * stride:(yy + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h,
                                      8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


# --------------------------------------------------------- illustration
def skyline(c):
    """Night city block for the lead story: moon, smoke, lit towers."""
    x0, y0, w, h = 684, 232, 300, 128
    c.rect(x0, y0, w, 52, (24, 28, 62))          # night sky
    c.rect(x0, y0 + 52, w, 30, (94, 52, 72))     # dusk band
    c.rect(x0, y0 + 82, w, h - 82, (16, 14, 20))  # ground shadow
    c.disc(x0 + 42, y0 + 24, 13, (238, 204, 92))  # moon
    for cx, cy, r in ((252, 16, 15), (228, 26, 11), (206, 34, 8)):
        c.disc(x0 + cx, y0 + cy, r, (104, 100, 104))  # smoke puffs
    towers = ((6, 62, 30), (42, 78, 34), (82, 66, 28), (116, 84, 36),
              (158, 52, 30), (194, 76, 32), (232, 64, 28), (264, 80, 30))
    base = y0 + h
    for tx, th, tw in towers:
        top = base - th
        c.rect(x0 + tx, top, tw, th, (8, 8, 12))
        for wy in range(top + 8, base - 6, 12):
            for wx in range(x0 + tx + 5, x0 + tx + tw - 5, 10):
                if (wx + wy) % 3 != 0:
                    c.rect(wx, wy, 4, 5, (240, 196, 84))
    c.frame(x0, y0, w, h, INK, 2)


# -------------------------------------------------------------- stories
LEFT = [
    ("UNITED STATES - NATO", ORANGE,
     "Rubio warns NATO on war spread",
     ["Rubio cautions allies of grave danger",
      "if the Ukraine war spreads wider."]),
    ("INDIA - PARLIAMENT", PURPLE,
     "Women's quota bills pass in India",
     ["Parliament approves 33% women's",
      "reservation and new constituency maps."]),
    ("UNITED NATIONS - AFRICA", TEAL,
     "UN seeks $2.8bn for Horn of Africa",
     ["The UN appeals for aid to fight hunger",
      "and famine risk in the Horn."]),
    ("BRITAIN - TECHNOLOGY", BLUE,
     "King hosts tech titans on AI",
     ["Nvidia, OpenAI and Anthropic unveil",
      "shared AI principles at the palace."]),
    ("SPORT - CHESS", PURPLE,
     "Gukesh draws Game 8 in Geneva",
     ["The world champion still trails",
      "Sindarov in the title match."]),
]

RIGHT = [
    ("INDIA - MONEY", RED,
     "RBI hikes repo rate to 6 percent",
     ["India's central bank lifts its key",
      "rate by 50 points to tame inflation."]),
    ("NORTH KOREA - CHINA", DARKBLUE,
     "Kim ends China visit, meets Xi",
     ["Kim Jong Un wraps up a state visit to",
      "Beijing aimed at closer ties."]),
    ("GAZA", OCHRE,
     "Winter rains flood Gaza camps",
     ["Torrential rains floods tents and",
      "worsens life for displaced families."]),
    ("INDIA - WILDLIFE", GREEN,
     "Four cheetah cubs born at Kuno",
     ["A Botswana-born cheetah's cubs take",
      "India's cheetah count to 66."]),
    ("NEW ZEALAND", TEAL,
     "NZ approves $4.4bn gold mine",
     ["Fast-track nod for a Dunstan Mountains",
      "mine alarms conservationists."]),
]


def story(c, x, y, item):
    label, col, head, body = item
    c.rect(x, y, 4, 78, col)
    tx = x + 14
    c.text(tx, y, label, 2, col, bold=True)
    c.text(tx, y + 22, head, 2, INK, bold=True)
    for i, line in enumerate(body):
        c.text(tx, y + 44 + i * 20, line, 2, INK)


# ---------------------------------------------------------------- page
def render():
    c = Canvas(W, H, PAPER)

    # double outer frame
    c.frame(10, 10, W - 20, H - 20, INK, 3)
    c.frame(18, 18, W - 36, H - 36, INK, 1)

    # masthead
    c.rect(28, 28, W - 56, 112, MAROON)
    c.centered(38, "THE WORLD IN ONE PAGE", 2, CREAM)
    c.centered(60, "THE DAILY SUM-UP", 9, CREAM)

    # dateline + strapline
    c.centered(152, "SATURDAY, 5 DECEMBER 2026", 3, RED, bold=True)
    c.centered(182, "The day's world news, summed up in one image", 2, INK)
    c.rect(28, 206, W - 56, 3, INK)
    c.rect(28, 212, W - 56, 1, INK)

    # lead story panel
    c.frame(28, 222, W - 56, 146, INK, 2)
    c.text(44, 236, "UKRAINE  -  LEAD STORY", 2, RED, bold=True)
    c.text(44, 262, "Russian strikes kill 25 in Kyiv,", 3, INK, bold=True)
    c.text(44, 290, "German embassy hit", 3, INK, bold=True)
    c.text(44, 326, "Berlin summons Russia's ambassador as rescuers dig", 2, INK)
    c.text(44, 346, "through rubble in the capital.", 2, INK)
    skyline(c)

    # story grid: two columns, five rows
    top, step = 388, 94
    for i in range(5):
        y = top + i * step
        story(c, 30, y, LEFT[i])
        story(c, 524, y, RIGHT[i])

    # also-today strip
    c.rect(28, 862, W - 56, 2, INK)
    c.text(30, 874,
           "ALSO TODAY: Odisha hooch toll reaches 32. A 5.5 quake shakes "
           "central Turkey.", 2, INK)
    c.text(30, 896,
           "Syria will not pay Assad-era debts. Gagan Narang to lead "
           "India's Olympic body.", 2, INK)
    c.rect(28, 922, W - 56, 2, INK)

    # footer
    c.centered(940,
               "All events happened, or were first reported, on "
               "Saturday 5 December 2026.", 2, INK)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(render(), os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
