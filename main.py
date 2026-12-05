#!/usr/bin/env python3
"""news-image-20261205: one-page newspaper summing up the world news of
Saturday 5 December 2026, rendered to entry.png.

Written from scratch with the Python standard library alone: a 5x7
bitmap typeface, a plain RGB pixel canvas and a minimal PNG writer.
The program takes no input, reads no clock and uses no randomness, so
repeated runs produce exactly the same file bytes.
"""
import os
import struct
import zlib

WIDTH, HEIGHT = 1024, 1024

# ------------------------------------------------------------ palette
PAPER = (248, 244, 233)
INK = (18, 18, 20)
GREY = (74, 70, 62)
CRIMSON = (158, 27, 32)
MAROON = (96, 20, 28)
NAVY = (20, 38, 74)
STEEL = (34, 74, 128)
TEAL = (10, 96, 96)
GREEN = (24, 92, 50)
OCHRE = (164, 108, 16)
PLUM = (96, 48, 116)
FAINT = (228, 221, 200)
DUSK_TOP = (44, 52, 88)
DUSK_MID = (104, 74, 84)
DUSK_LOW = (196, 120, 70)
SMOKE = (88, 84, 88)
WINDOW = (250, 204, 96)

# ------------------------------------------------------------ 5x7 font
# Each glyph: 7 strings of 5 characters, '#' marks a filled pixel.
GLYPHS = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    'a': (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".###.", "#...#", "#....", "#...#", ".###."),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': (".##..", "#..#.", "#....", "####.", "#....", "#....", "#...."),
    'g': (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    'j': ("...#.", ".....", "..##.", "...#.", "...#.", "#..#.", ".##.."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....",) * 7,
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    '&': (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".#.##"),
    '%': ("##..#", "##.#.", "....#", "...#.", "..#..", ".#.##", "#..##"),
    '+': (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
}
EMPTY = (".....",) * 7
ADV, PITCH = 6, 8  # character advance and line pitch, font units


def text_width(s, scale):
    return len(s) * ADV * scale - scale


def wrapped(s, scale, max_w):
    out, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


# ------------------------------------------------------------ canvas
class Page:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))

    def put(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(rgb)

    def box(self, x, y, w, h, rgb):
        x0, x1 = max(x, 0), min(x + w, self.w)
        y0, y1 = max(y, 0), min(y + h, self.h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(rgb) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def disc(self, cx, cy, r, rgb):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.put(xx, yy, rgb)

    def say(self, x, y, s, scale, rgb):
        cx = x
        for ch in s:
            glyph = GLYPHS.get(ch, EMPTY)
            for r in range(7):
                for c in range(5):
                    if glyph[r][c] == '#':
                        self.box(cx + c * scale, y + r * scale,
                                 scale, scale, rgb)
            cx += ADV * scale
        return cx

    def say_c(self, cx, y, s, scale, rgb):
        self.say(cx - text_width(s, scale) // 2, y, s, scale, rgb)

    def block(self, x, y, s, scale, rgb, max_w, leading):
        for line in wrapped(s, scale, max_w):
            self.say(x, y, line, scale, rgb)
            y += leading
        return y


# ------------------------------------------------------------ PNG sink
def _chunk(tag, payload):
    return (struct.pack(">I", len(payload)) + tag + payload
            + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF))


def save_png(page, path):
    raw = bytearray()
    stride = page.w * 3
    for yy in range(page.h):
        raw.append(0)
        raw += page.buf[yy * stride:(yy + 1) * stride]
    head = struct.pack(">IIBBBBB", page.w, page.h, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", head)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(data)


# ------------------------------------------------------------ the day's news
# All items happened, or were first reported, on Saturday 5 Dec 2026.
LEAD_KICKER = "UKRAINE  -  LEAD STORY"
LEAD_HEAD = "Russian strikes kill 25 in Kyiv, German embassy hit"
LEAD_BODY = ("Berlin summons Russia's ambassador as rescuers dig "
             "through rubble in the capital.")

ITEMS = [
    ("UNITED STATES - NATO", OCHRE, "Rubio warns NATO on war spread",
     "Rubio cautions allies of grave danger if the Ukraine war spreads wider."),
    ("INDIA - MONEY", CRIMSON, "RBI hikes repo rate to 6 percent",
     "India's central bank lifts its key rate by 50 points to tame inflation."),
    ("INDIA - PARLIAMENT", PLUM, "Women's quota bills pass in India",
     "Parliament approves 33% women's reservation and new constituency maps."),
    ("NORTH KOREA - CHINA", STEEL, "Kim ends China visit, meets Xi",
     "Kim Jong Un wraps up a state visit to Beijing aimed at closer ties."),
    ("UNITED NATIONS - AFRICA", TEAL, "UN seeks $2.8bn for Horn of Africa",
     "The UN appeals for aid to fight hunger and famine risk in the Horn."),
    ("GAZA", OCHRE, "Winter rains flood Gaza camps",
     "Torrential rain floods tents and worsens life for displaced families."),
    ("BRITAIN - TECHNOLOGY", STEEL, "King hosts tech titans on AI",
     "Nvidia, OpenAI and Anthropic unveil shared AI principles at the palace."),
    ("INDIA - WILDLIFE", GREEN, "Four cheetah cubs born at Kuno",
     "A Botswana-born cheetah's cubs take India's cheetah count to 66."),
    ("SPORT - CHESS", PLUM, "Gukesh draws Game 8 in Geneva",
     "The world champion still trails Sindarov in the title match."),
    ("NEW ZEALAND", TEAL, "NZ approves $4.4bn gold mine",
     "Fast-track nod for a Dunstan Mountains mine alarms conservationists."),
]

STRIP = ("ALSO TODAY: Odisha hooch toll reaches 32. A 5.5 quake shakes "
         "central Turkey. Syria will not pay Assad-era debts. Gagan "
         "Narang to lead India's Olympic body.")


# ------------------------------------------------------------ artwork
def draw_kyiv(pg, x, y, w, h):
    """Dusk skyline: banded sky, tower blocks, lit windows, smoke."""
    band = h // 3
    pg.box(x, y, w, band, DUSK_TOP)
    pg.box(x, y + band, w, band, DUSK_MID)
    pg.box(x, y + 2 * band, w, h - 2 * band, DUSK_LOW)
    pg.disc(x + 40, y + 30, 15, (246, 214, 130))
    # tower blocks along the bottom
    base = y + h
    blocks = [(0, 62, 34), (40, 88, 26), (72, 52, 40), (118, 96, 30),
              (154, 66, 36), (196, 84, 28), (230, 58, 38)]
    for bx, bh, bw in blocks:
        pg.box(x + bx, base - bh, bw, bh, (24, 24, 34))
        for wy in range(base - bh + 7, base - 8, 13):
            for wx in range(x + bx + 5, x + bx + bw - 6, 11):
                if (wx + wy) % 3 != 0:
                    pg.box(wx, wy, 5, 6, WINDOW)
    # smoke plume rising from the middle block
    for i, (sx, sy, sr) in enumerate([(150, 62, 10), (162, 48, 13),
                                      (178, 36, 16), (198, 28, 19)]):
        pg.disc(x + sx, y + sy, sr, SMOKE if i % 2 == 0 else (110, 104, 108))
    # ground line
    pg.box(x, base - 3, w, 3, (12, 12, 16))


def render(pg):
    M = 28
    pg.box(0, 0, WIDTH, HEIGHT, PAPER)
    # double border
    pg.box(8, 8, WIDTH - 16, 3, INK)
    pg.box(8, HEIGHT - 11, WIDTH - 16, 3, INK)
    pg.box(8, 8, 3, HEIGHT - 16, INK)
    pg.box(WIDTH - 11, 8, 3, HEIGHT - 16, INK)
    pg.box(15, 15, WIDTH - 30, 1, GREY)
    pg.box(15, HEIGHT - 16, WIDTH - 30, 1, GREY)
    pg.box(15, 15, 1, HEIGHT - 30, GREY)
    pg.box(WIDTH - 16, 15, 1, HEIGHT - 30, GREY)

    # ---- crimson masthead
    y = 24
    pg.box(M, y, WIDTH - 2 * M, 100, MAROON)
    pg.say_c(WIDTH // 2, y + 12, "THE WORLD IN ONE PAGE", 2,
             (232, 200, 170))
    pg.say_c(WIDTH // 2, y + 32, "THE DAILY SUM-UP", 8, (255, 252, 240))
    y += 100 + 8
    pg.say_c(WIDTH // 2, y, "SATURDAY, 5 DECEMBER 2026", 4, CRIMSON)
    y += 32 + 6
    pg.say_c(WIDTH // 2, y, "The day's world news, summed up in one image",
             2, GREY)
    y += 16 + 8
    pg.box(M, y, WIDTH - 2 * M, 4, INK)
    y += 10

    # ---- lead story
    lead_h = 186
    pg.box(M, y, WIDTH - 2 * M, lead_h, INK)
    pg.box(M + 1, y + 1, WIDTH - 2 * M - 2, lead_h - 2, (255, 253, 244))
    lx, ly = M + 16, y + 12
    pg.say(lx, ly, LEAD_KICKER, 2, CRIMSON)
    ly += 16 + 10
    ly = pg.block(lx, ly, LEAD_HEAD, 3, INK, 640, leading=30)
    ly += 6
    pg.block(lx, ly, LEAD_BODY, 2, (56, 53, 47), 640, leading=20)
    draw_kyiv(pg, M + 684, y + 14, 268, lead_h - 28)
    y += lead_h + 10

    # ---- story grid, two columns by five rows
    gw = WIDTH - 2 * M
    cw = (gw - 16) // 2
    ch = 102
    for idx, (region, colour, head, body) in enumerate(ITEMS):
        r, c = divmod(idx, 2)
        x0 = M + c * (cw + 16)
        y0 = y + r * ch
        pg.box(x0, y0 + 4, 5, ch - 12, colour)
        tx, ty = x0 + 14, y0 + 2
        pg.say(tx, ty, region, 2, colour)
        ty += 16 + 6
        ty = pg.block(tx, ty, head, 2, INK, cw - 16, leading=19)
        ty += 3
        pg.block(tx, ty, body, 2, (66, 62, 54), cw - 16, leading=19)
        if r < 4:
            pg.box(x0, y0 + ch - 6, cw, 1, FAINT)
    y += 5 * ch + 2

    # ---- strip and footer
    pg.box(M, y, WIDTH - 2 * M, 3, INK)
    y += 8
    y = pg.block(M, y, STRIP, 2, (56, 53, 47), WIDTH - 2 * M, leading=20)
    y += 6
    pg.box(M, y, WIDTH - 2 * M, 1, INK)
    y += 8
    pg.say_c(WIDTH // 2, y,
             "All events happened, or were first reported, on "
             "Saturday 5 December 2026.", 2, GREY)


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if not out:
        out = "/output" if os.path.isdir("/output") else "."
    pg = Page(WIDTH, HEIGHT, PAPER)
    render(pg)
    save_png(pg, os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
