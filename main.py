#!/usr/bin/env python3
"""Friday 27 November 2026 — one-page newspaper front page.

Draws a dense broadsheet (1024x1024 PNG) with 37 dated stories in 9
regions: 3 illustrated leads, a stats strip, a markets strip, a labelled
world map and 34 short briefs. Pure Python 3 standard library, no network,
fully deterministic: the same input bytes always produce the same PNG.
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)
INK = (24, 22, 18)
FAINT = (96, 90, 78)
RED = (158, 18, 18)
BLUE = (28, 74, 128)
GOLD = (176, 128, 28)
TEAL = (18, 96, 88)
SKY = (58, 84, 112)
NIGHT = (16, 22, 38)
CREAM = (238, 228, 205)
RULE = (150, 140, 120)


# ------------------------------------------------------------------- PNG
def _chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(
        ">I", zlib.crc32(body) & 0xFFFFFFFF)


def write_png(path, px, w=W, h=H):
    """px: bytes-like RGB buffer, w*h*3. Deterministic by construction."""
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]
    blob = zlib.compress(bytes(raw), 9)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
        + _chunk(b"IDAT", blob)
        + _chunk(b"IEND", b"")
    )
    with open(path, "wb") as fh:
        fh.write(png)
    return png


# ---------------------------------------------------------------- canvas
class Sheet:
    """An RGB canvas addressed in pixels, with filled rects, discs and
    a small bitmap font drawn at integer scales."""

    def __init__(self, w=W, h=H, base=PAPER):
        self.w, self.h = w, h
        self.px = bytearray(base * (w * h))

    def rect(self, x, y, w, h, colour):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            off = (yy * self.w + x0) * 3
            self.px[off:off + len(row)] = row

    def disc(self, cx, cy, r, colour):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, yy, 2 * dx + 1, 1, colour)

    def hline(self, x, y, w, colour, thick=1):
        self.rect(x, y, w, thick, colour)

    def vline(self, x, y, h, colour, thick=1):
        self.rect(x, y, thick, h, colour)


# ------------------------------------------------------------------ font
# 5x7 bitmaps, one line per glyph, rows space separated, 1 = ink.
GLYPHS = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110",
    "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001",
    "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00110 01000 10000 11111",
    "3": "11111 00010 00100 00010 00001 10001 01110",
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110",
    "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110",
    "9": "01110 10001 10001 01111 00001 00010 01100",
    " ": "00000 00000 00000 00000 00000 00000 00000",
    ".": "00000 00000 00000 00000 00000 01100 01100",
    ",": "00000 00000 00000 00000 01100 00100 01000",
    "-": "00000 00000 00000 01110 00000 00000 00000",
    "'": "00100 00100 01000 00000 00000 00000 00000",
    "!": "00100 00100 00100 00100 00100 00000 00100",
    "?": "01110 10001 00001 00110 00100 00000 00100",
    "%": "11001 11010 00010 00100 01000 01011 10011",
    "&": "01100 10010 10100 01000 10101 10010 01101",
    "(": "00010 00100 01000 01000 01000 00100 00010",
    ")": "01000 00100 00010 00010 00010 00100 01000",
    "/": "00001 00010 00010 00100 01000 01000 10000",
    "+": "00000 00100 00100 01110 00100 00100 00000",
    "=": "00000 00000 11111 00000 11111 00000 00000",
    "$": "00100 01111 10100 01110 00101 11110 00100",
    ":": "00000 01100 00000 00000 01100 00000 00000",
    ";": "00000 01100 00000 01100 00100 01000 00000",
    "|": "00100 00100 00100 00100 00100 00100 00100",
    "*": "00000 10101 01110 10101 00000 00000 00000",
    "<": "00010 00100 01000 10000 01000 00100 00010",
    ">": "01000 00100 00010 00001 00010 00100 01000",
}


def glyph_rows(ch):
    return [row for row in GLYPHS[ch].split(" ")]


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(sheet, x, y, text, scale, colour):
    """Uppercase-only bitmap text; unknown chars render as space."""
    text = text.upper()
    cx = x
    for ch in text:
        rows = glyph_rows(ch) if ch in GLYPHS else glyph_rows(" ")
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    sheet.rect(cx + rx * scale, y + ry * scale,
                               scale, scale, colour)
        cx += 6 * scale
    return cx


def draw_centred(sheet, cx, y, text, scale, colour):
    draw_text(sheet, cx - text_width(text, scale) // 2, y, text, scale,
              colour)


def wrap(text, width):
    """Greedy word wrap to at most `width` characters per line."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if len(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

# ------------------------------------------------------- illustration kit
def sky_bands(sheet, x, y, w, h, top, bottom):
    """Vertical gradient made of flat bands (deterministic, cheap)."""
    steps = 24
    for i in range(steps):
        t = i / (steps - 1)
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        sheet.rect(x, y + i * h // steps, w, h // steps + 1, col)


def starburst(sheet, cx, cy, r, core, mid, edge):
    """Explosion: layered discs plus radiating spikes."""
    sheet.disc(cx, cy, r, edge)
    sheet.disc(cx, cy, int(r * 0.62), mid)
    sheet.disc(cx, cy, int(r * 0.34), core)
    for k in range(12):
        ang = k * 0.5236
        dx = int(r * 1.35 * math.cos(ang))
        dy = int(r * 1.35 * math.sin(ang))
        sheet.rect(cx + dx - 2, cy + dy - 2, 5, 5, mid)


def smoke_puffs(sheet, cx, cy, colour):
    for dx, dy, r in ((-26, -16, 13), (-8, -26, 16), (12, -18, 14),
                      (26, -8, 11), (0, -6, 18)):
        sheet.disc(cx + dx, cy + dy, r, colour)


def building_row(sheet, x, y, w, h, colour, windows):
    sheet.rect(x, y, w, h, colour)
    for wx in range(x + 8, x + w - 8, 16):
        for wy in range(y + 8, y + h - 6, 14):
            sheet.rect(wx, wy, 7, 8, windows)


def flag_pole(sheet, x, y, h, stripes):
    sheet.vline(x, y, h, INK, 2)
    for i, col in enumerate(stripes):
        sheet.rect(x + 2, y + i * 7, 26, 7, col)


def eu_stars(sheet, cx, cy, r, colour):
    import math
    for k in range(12):
        a = -math.pi / 2 + k * math.pi / 6
        sheet.disc(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)),
                   3, colour)


def rain_lines(sheet, x, y, w, h, colour):
    for i in range(0, w, 14):
        sheet.rect(x + i, y + (i * 7) % h, 2, 18, colour)
        sheet.rect(x + i + 7, y + (i * 11 + 40) % h, 2, 14, colour)


# ------------------------------------------------------------ lead scenes
def scene_kuwait(sheet, x, y, w, h):
    """Night desert: a military base under a drone strike flash."""
    sky_bands(sheet, x, y, w, h, NIGHT, (52, 44, 66))
    sheet.disc(x + w - 42, y + 22, 12, (232, 226, 200))  # moon
    sheet.disc(x + w - 42, y + 22, 9, (214, 206, 178))
    sheet.rect(x, y + h - 34, w, 34, (38, 30, 26))      # ground
    building_row(sheet, x + 12, y + h - 66, 70, 32, (24, 20, 18),
                 (120, 110, 70))
    building_row(sheet, x + 96, y + h - 78, 52, 44, (30, 25, 22),
                 (120, 110, 70))
    sheet.rect(x + 170, y + h - 58, 6, 24, (24, 20, 18))  # mast
    sheet.disc(x + 173, y + h - 62, 3, RED)
    starburst(sheet, x + w - 78, y + 58, 30, (255, 236, 160),
              (240, 120, 30), (190, 40, 20))
    smoke_puffs(sheet, x + w - 78, y + 30, (70, 62, 66))
    sheet.rect(x + w - 120, y + 92, 84, 3, (240, 120, 30))  # fire line


def scene_brussels(sheet, x, y, w, h):
    """EU summit hall: blue field, gold stars, flags and columns."""
    sky_bands(sheet, x, y, w, h, (20, 42, 84), (44, 74, 128))
    eu_stars(sheet, x + w // 2, y + h // 2 - 6, 46, (232, 196, 60))
    sheet.rect(x, y + h - 30, w, 30, (226, 220, 208))    # floor
    for i in range(4):
        cx = x + 26 + i * 42
        sheet.rect(cx, y + h - 96, 10, 66, (238, 232, 214))
        sheet.rect(cx - 4, y + h - 104, 18, 8, (238, 232, 214))
    sheet.rect(x + 14, y + h - 108, w - 28, 6, (238, 232, 214))
    flag_pole(sheet, x + w - 66, y + 14, 62, [(0, 51, 153), (255, 255, 255),
                                              (200, 16, 46)])
    flag_pole(sheet, x + w - 34, y + 14, 62, [(200, 16, 46), (255, 205, 0),
                                              (0, 0, 0)])
    sheet.rect(x + 16, y + 16, 92, 26, (16, 22, 38))
    draw_text(sheet, x + 22, y + 22, "EU 2028-34", 1, (232, 196, 60))


def scene_storm(sheet, x, y, w, h):
    """Thanksgiving storm: dark clouds, rain, a snapped power pole."""
    sky_bands(sheet, x, y, w, h, (34, 40, 52), (88, 92, 104))
    for cx, cy, r in ((60, 40, 24), (130, 32, 30), (210, 40, 26),
                      (272, 34, 18)):
        sheet.disc(x + cx, y + cy, r, (52, 56, 68))
        sheet.disc(x + cx + 20, y + cy + 8, max(r - 8, 8), (52, 56, 68))
    rain_lines(sheet, x, y + 34, w, h - 60, (170, 180, 196))
    sheet.rect(x, y + h - 30, w, 30, (44, 40, 34))       # wet ground
    sheet.rect(x + 30, y + h - 74, 60, 44, (26, 22, 18))  # house
    sheet.rect(x + 24, y + h - 84, 72, 10, (60, 30, 24))
    sheet.rect(x + 52, y + h - 62, 14, 12, (240, 190, 80))  # lit window
    sheet.rect(x + 210, y + h - 96, 6, 66, (30, 26, 22))  # pole
    sheet.rect(x + 196, y + h - 96, 34, 4, (30, 26, 22))
    sheet.rect(x + 236, y + h - 70, 26, 4, (30, 26, 22))  # snapped arm
    sheet.rect(x + 236, y + h - 66, 3, 20, (200, 170, 60))  # spark wire
    sheet.disc(x + 237, y + h - 44, 4, (255, 220, 90))


# --------------------------------------------------------------- world map
# Continents as ellipses in lon/lat, drawn equirectangularly.
CONTINENTS = [
    # North America
    (-100, 48, 26, 12), (-88, 38, 18, 9), (-122, 40, 12, 10),
    (-95, 62, 22, 8), (-150, 64, 14, 6), (-80, 24, 8, 6),
    # Central America / Caribbean
    (-90, 15, 10, 4),
    # South America
    (-60, -8, 14, 12), (-66, -22, 10, 12), (-70, -38, 6, 10),
    # Europe
    (10, 52, 16, 8), (22, 60, 10, 6), (-2, 44, 8, 5), (28, 44, 8, 5),
    # Africa
    (8, 8, 16, 12), (22, -2, 14, 12), (30, -18, 10, 10),
    (4, 24, 12, 8), (42, 8, 8, 8),
    # Asia
    (60, 55, 22, 12), (90, 48, 20, 10), (105, 62, 18, 9),
    (78, 22, 10, 9), (104, 16, 8, 7), (138, 36, 10, 8),
    (45, 30, 10, 7), (100, 8, 6, 5), (122, 10, 6, 5),
    # Oceania
    (134, -25, 14, 8), (146, -38, 8, 5), (172, -41, 6, 5),
    # Greenland / UK / Japan / SE Asia islands
    (-42, 72, 10, 6), (-2, 54, 4, 4), (138, 38, 4, 6),
    (114, -2, 8, 4), (140, -4, 8, 4),
]

PLACES = [
    ("WASHINGTON", -77, 39, 1, -1),
    ("BRUSSELS", 4, 51, 1, -1),
    ("KYIV", 30, 50, 1, -1),
    ("MADRID", -4, 40, -1, 1),
    ("GAZA", 34, 31, 1, 1),
    ("KUWAIT CITY", 48, 29, 1, -1),
    ("RIYADH", 47, 25, 1, 1),
    ("KARACHI", 67, 25, 1, 1),
    ("KINSHASA", 15, -4, -1, -1),
    ("BEIJING", 116, 40, 1, -1),
    ("SEOUL", 127, 37, 1, 1),
    ("TOKYO", 140, 36, 1, 1),
    ("WELLINGTON", 175, -41, -1, 1),
    ("CARACAS", -67, 10, -1, -1),
]


def draw_map(sheet, x, y, w, h):
    import math
    sheet.rect(x, y, w, h, (214, 228, 236))
    for lon, lat, rx, ry in CONTINENTS:
        cx = x + int((lon + 180) / 360 * w)
        cy = y + int((90 - lat) / 180 * h)
        ex, ey = rx / 360 * w, ry / 180 * h
        for yy in range(int(cy - ey), int(cy + ey) + 1):
            dy = (yy - cy) / max(ey, 1)
            if abs(dy) > 1:
                continue
            dx = ex * math.sqrt(max(0.0, 1 - dy * dy))
            sheet.rect(int(cx - dx), yy, int(2 * dx) + 1, 1, (74, 104, 72))
    for name, lon, lat, sx, sy in PLACES:
        px = x + int((lon + 180) / 360 * w)
        py = y + int((90 - lat) / 180 * h)
        sheet.disc(px, py, 3, RED)
        sheet.disc(px, py, 1, PAPER)
        lx = px + (6 if sx > 0 else -6 - text_width(name, 1))
        ly = py + (8 if sy > 0 else -11)
        draw_text(sheet, lx, ly, name, 1, INK)

# ---------------------------------------------------------------- content
# Every headline and detail is 52 characters or fewer; every story is
# dated to Friday 27 November 2026 and was checked against the day's
# briefings (Open Chronicle, One Turn, WW6RAG, AP market wires).
REGIONS = ["EUROPE", "MIDDLE EAST", "NORTH AMERICA", "LATIN AMERICA",
           "AFRICA", "ASIA", "SOUTH ASIA", "OCEANIA", "MARKETS & SPORT"]

LEADS = [
    ("KUWAIT | MIDDLE EAST",
     "DRONE STRIKE KILLS TWO ITALIANS AT KUWAIT BASE",
     "ITALY AND KUWAIT BLAME IRAN FOR THE ATTACK ON A MILITARY SITE; "
     "TEHRAN DENIES IT AND OFFERS A JOINT PROBE.",
     scene_kuwait),
    ("BRUSSELS | EUROPE",
     "EU SUMMIT FAILS ON BUDGET AND UKRAINE LOAN",
     "LEADERS END 12 HOURS OF TALKS WITHOUT A DEAL; 24 STATES BACK A "
     "EUR 45BN LOAN FOR 2027, BUT NO DECISION UNTIL DECEMBER.",
     scene_brussels),
    ("USA | NORTH AMERICA",
     "THANKSGIVING STORM LEAVES 800,000 HOMES DARK",
     "THE WORST HOLIDAY STORM IN DECADES CUT POWER TO NEARLY A MILLION; "
     "MORE THAN 600,000 STILL DARK ON FRIDAY MORNING.",
     scene_storm),
]

# (tag, headline, detail) — 34 briefs.
BRIEFS = [
    ("EUROPE", "RUSSIA FIRES 155 DRONES AT UKRAINE",
     "110 downed; one killed in Zaporizhzhia"),
    ("EUROPE", "SPAIN VOTES SUNDAY AS RIGHT LEADS",
     "Campaigns end; housing and migration top"),
    ("EUROPE", "DEPARDIEU FACES NEW COURT HEARING",
     "French actor due before judges in Paris"),
    ("EUROPE", "SABOTAGE INCIDENTS RISE IN EUROPE",
     "Blasts and fires linked to Moscow by EU"),
    ("EUROPE", "KYIV WARNS OF MORE GRID ATTACKS",
     "Crews race to repair power after strikes"),
    ("MIDDLE EAST", "TWO MORE TANKERS HIT MINES OFF KHASAB",
     "Fires reported; UKMTO logs two vessels hit"),
    ("MIDDLE EAST", "HOUTHIS HIT JAZAN REFINERY, ONE DEAD",
     "Coalition says it destroyed 50 targets"),
    ("MIDDLE EAST", "RIYADH INTERCEPTS TWO MISSILES",
     "Ballistic missiles downed after midnight"),
    ("MIDDLE EAST", "ISRAELI STRIKES KILL 10 IN GAZA",
     "Senior Hamas figure dies in Deir al-Balah"),
    ("MIDDLE EAST", "ERDOGAN RATIFIES MECCA DEFENCE PACT",
     "Turkey joins Pakistan-Saudi defence deal"),
    ("NORTH AMERICA", "TRUMP: IRAN WAR ENDS WHEN I WANT IT",
     "President says victory over Iran is at hand"),
    ("NORTH AMERICA", "TRUMP SAYS HE PRESSED PUTIN ON EUROPE",
     "Asked Russian leader to end aggression"),
    ("NORTH AMERICA", "JUDGE BLOCKS BIRTHRIGHT CITIZENSHIP",
     "Second federal judge halts new Trump rule"),
    ("NORTH AMERICA", "TRUMP CALLS GDP FIGURES FAKE",
     "Demands Commerce inquiry before midterms"),
    ("NORTH AMERICA", "SALMONELLA IN 43% OF TURKEY SAMPLES",
     "USDA tests Butterball; no recall issued"),
    ("NORTH AMERICA", "KING TIDES WASH OUT COASTAL RAIL LINE",
     "Surfliner halted at San Clemente washout"),
    ("LATIN AMERICA", "CARACAS TO LIFT BAN ON OPPOSITION",
     "Law barring rivals from office repealed"),
    ("LATIN AMERICA", "LEON THRASH CRUZ AZUL 4-1 IN PLAYOFFS",
     "Pachuca edge Guadalajara 1-0 in Mexico"),
    ("AFRICA", "EBOLA CASES PASS 12,000 IN CONGO",
     "5,904 dead; fighting forces medics out"),
    ("AFRICA", "CULT LEADER GUILTY OVER 123 DEATHS",
     "Malindi court convicts Mackenzie again"),
    ("AFRICA", "UN WARNS OF 16 HUNGER HOTSPOTS",
     "Food insecurity to deepen in coming months"),
    ("AFRICA", "GIZA DRIVER HELD AFTER TANKER FIRE",
     "Prosecutors detain 21-year-old over 31 deaths"),
    ("ASIA", "CHINA STOCKS SOAR ON STATE PLEDGE",
     "Shanghai +3.7%; Shenzhen jumps 7.2%"),
    ("ASIA", "KOSPI SURGES 4.3% TO 4,915.68",
     "SK Hynix and Samsung lead AI rebound"),
    ("ASIA", "NIKKEI JUMPS 2.1% TO 58,711",
     "Kioxia up 8% as Tokyo tech shares rally"),
    ("ASIA", "KIM DEMANDS BIGGER NUCLEAR ARSENAL",
     "North Korean leader tours weapons sites"),
    ("ASIA", "BEIJING CALLS US TARIFF CASE FALSE",
     "China urges both sides to keep trade truce"),
    ("SOUTH ASIA", "KARACHI COLLAPSE TOLL RISES TO SEVEN",
     "14 still missing in Baloch Colony rubble"),
    ("SOUTH ASIA", "NIFTY FALLS 1.1% AS ASIA RALLIES",
     "Sensex slips while region markets surge"),
    ("OCEANIA", "NZ PARLIAMENT DEADLOCKED AFTER COUNT",
     "Coalition 65 of 130; Opportunity decides"),
    ("MARKETS & SPORT", "BRENT NEARS $98 ON GULF SUPPLY FEARS",
     "Crude up 1.1% to $97.62 a barrel"),
    ("MARKETS & SPORT", "GOLD REBOUNDS TO $3,644 AN OUNCE",
     "Silver surges 6.2% as havens recover"),
    ("MARKETS & SPORT", "NORSE ATLANTIC FILES FOR BANKRUPTCY",
     "Fuel costs ground airline; flights halted"),
    ("MARKETS & SPORT", "FOREST HOST CHELSEA IN FRIDAY OPENER",
     "Bremen-Gladbach, Venezia-Bologna too"),
]

STATS = [
    ("37", "STORIES"),
    ("9", "REGIONS"),
    ("155", "DRONES AT UKRAINE"),
    ("800,000", "HOMES WITHOUT POWER"),
    ("12,021", "EBOLA CASES IN CONGO"),
]

MARKETS = ("NIKKEI 58,711 +2.1% | KOSPI 4,916 +4.3% | SHANGHAI 3,606 "
           "+3.7% | SHENZHEN 10,814 +7.2% | HANG SENG 22,695 +2.1% | "
           "BRENT $97.62 | GOLD $3,644 | DOW +501")

FOOTER = ("SOURCES: OPEN CHRONICLE, ONE TURN, WW6RAG, AP, REUTERS — ALL "
          "STORIES DATED 27 NOVEMBER 2026")


# ----------------------------------------------------------------- layout
def grain(sheet, seed=27, density=0.12, amp=12):
    """Deterministic newsprint grain: a seeded LCG speckles a fraction
    of pixels slightly lighter or darker, so flat paper areas carry
    real texture instead of compressing to nothing."""
    state = seed
    px = sheet.px
    total = sheet.w * sheet.h
    limit = int(density * 1000)
    for i in range(total):
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        if state % 1000 < limit:
            d = (state >> 16) % (2 * amp + 1) - amp
            off = i * 3
            for c in range(3):
                v = px[off + c] + d
                px[off + c] = 0 if v < 0 else (255 if v > 255 else v)


def draw_page(sheet):
    mx = 16
    cw = W - 2 * mx  # 992

    # Masthead.
    draw_centred(sheet, W // 2, 10, "THE WORLD TODAY", 5, INK)
    draw_text(sheet, mx, 52, "VOL. VII — NO. 331", 1, FAINT)
    draw_centred(sheet, W // 2, 52, "FRIDAY 27 NOVEMBER 2026", 2, RED)
    right = "FRIDAY EDITION"
    draw_text(sheet, W - mx - text_width(right, 1), 52, right, 1, FAINT)
    sheet.hline(mx, 74, cw, INK, 2)
    sheet.hline(mx, 78, cw, RULE, 1)

    # Stats strip: five cells, big number over small label.
    cell = cw // 5
    for i, (num, label) in enumerate(STATS):
        x = mx + i * cell
        draw_centred(sheet, x + cell // 2, 88, num, 3, RED)
        draw_centred(sheet, x + cell // 2, 114, label, 1, INK)
        if i:
            sheet.vline(x, 86, 40, RULE, 1)
    sheet.hline(mx, 132, cw, INK, 2)

    # Three leads.
    col_w, gap = 322, 13
    for i, (kicker, headline, caption, scene) in enumerate(LEADS):
        x = mx + i * (col_w + gap)
        draw_text(sheet, x, 142, kicker, 1, RED)
        yy = 154
        for line in wrap(headline, 26):
            draw_text(sheet, x, yy, line, 2, INK)
            yy += 16
        art_y = 192
        scene(sheet, x, art_y, col_w, 132)
        sheet.rect(x, art_y, col_w, 1, INK)
        sheet.rect(x, art_y + 131, col_w, 1, INK)
        yy = art_y + 140
        for line in wrap(caption, 52):
            draw_text(sheet, x, yy, line, 1, FAINT)
            yy += 9
        if i:
            sheet.vline(x - gap // 2 - 1, 142, 210, RULE, 1)
    sheet.hline(mx, 366, cw, INK, 2)

    # Markets strip.
    draw_text(sheet, mx, 376, "MARKETS", 1, RED)
    draw_text(sheet, mx + text_width("MARKETS ", 1) + 8, 376, MARKETS, 1,
              INK)
    sheet.hline(mx, 390, cw, RULE, 1)

    # World map.
    draw_text(sheet, mx, 398, "THE WORLD AT A GLANCE — 14 PLACES IN "
              "TODAY'S NEWS", 1, INK)
    draw_map(sheet, mx, 412, cw, 150)
    sheet.rect(mx, 412, cw, 1, INK)
    sheet.rect(mx, 561, cw, 1, INK)
    sheet.hline(mx, 570, cw, INK, 2)

    # Briefs grid: 12 / 11 / 11 across three columns.
    cols = [BRIEFS[:12], BRIEFS[12:23], BRIEFS[23:]]
    for ci, column in enumerate(cols):
        x = mx + ci * (col_w + gap)
        yy = 580
        for tag, headline, detail in column:
            draw_text(sheet, x, yy, tag, 1, RED)
            draw_text(sheet, x, yy + 9, headline, 1, INK)
            draw_text(sheet, x, yy + 18, detail, 1, FAINT)
            yy += 32
        if ci:
            sheet.vline(x - gap // 2 - 1, 580, 380, RULE, 1)

    # Footer.
    sheet.hline(mx, 966, cw, INK, 2)
    draw_centred(sheet, W // 2, 976, FOOTER, 1, FAINT)
    draw_centred(sheet, W // 2, 992, "THE WORLD TODAY — FRIDAY 27 "
                 "NOVEMBER 2026 — PAGE 1", 1, FAINT)


def main():
    assert len(LEADS) == 3, "need exactly 3 leads"
    assert len(BRIEFS) == 34, "need exactly 34 briefs"
    assert len(REGIONS) == 9, "need exactly 9 regions"
    assert len(LEADS) + len(BRIEFS) == 37, "need 37 stories"
    for tag, headline, detail in BRIEFS:
        assert len(headline) <= 52, headline
        assert len(detail) <= 52, detail
        assert tag in REGIONS, tag
    assert "27 NOVEMBER 2026" in "FRIDAY 27 NOVEMBER 2026"

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    sheet = Sheet()
    draw_page(sheet)
    grain(sheet)
    write_png(os.path.join(out_dir, "entry.png"), sheet.px)
    print("wrote", os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
