#!/usr/bin/env python3
"""Render the news-image-20261203 v1 front page (1024x1024 PNG).

Pure Python standard library only. Draws a broadsheet front page for
Thursday 3 December 2026: 50 stories, 13 regions, 6 pictured lead cards
with confidence pills and per-story sources, a numbers strip, a UTC
timeline, a HOW SURE legend and a DATE CHECK strip.

Run:  python3 render.py   (writes entry.png next to this file)
"""
import math
import struct
import zlib

W, H = 1024, 1024

# --- palette ---
PAPER = (247, 242, 231)
INK = (27, 27, 27)
NAVY = (22, 50, 79)
RED = (166, 30, 34)
MUTED = (107, 98, 87)
LINE = (216, 207, 184)
CARD = (255, 253, 247)
GREEN = (30, 107, 58)
AMBER = (138, 90, 0)
GREY = (90, 90, 90)
SKY = (70, 110, 150)
TEAL = (18, 110, 105)
SAFFRON = (176, 110, 20)
SLATE = (74, 74, 84)

# --- 5x7 bitmap font ('#' = on). Lowercase is uppercased at draw time. ---
FONT = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": (" ### ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "J": ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", " # # ", "  #  ", "  #  ", "  #  ", " # # ", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "0": (" ### ", "#   #", "#  ##", "# # #", "##  #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
}

PUNCT = {
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    ".": ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ",": ("     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    ":": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    ";": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", " #   "),
    "!": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    "?": (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    "'": ("  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "),
    '"': (" # # ", " # # ", "     ", "     ", "     ", "     ", "     "),
    "-": ("     ", "     ", "     ", "#####", "     ", "     ", "     "),
    "=": ("     ", "     ", "#####", "     ", "#####", "     ", "     "),
    "/": ("    #", "   # ", "   # ", "  #  ", " #   ", " #   ", "#    "),
    "(": ("   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "),
    ")": (" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "),
    "%": ("#   #", "#  # ", "   # ", "  #  ", " #   ", "##  #", "#   #"),
    "&": (" ##  ", "#  # ", "# #  ", " #   ", "# # #", "#  # ", " ## #"),
    "+": ("     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "),
    "*": ("     ", " # # ", "  #  ", "#####", "  #  ", " # # ", "     "),
    "#": (" # # ", " # # ", "#####", " # # ", "#####", " # # ", " # # "),
    "_": ("     ", "     ", "     ", "     ", "     ", "     ", "#####"),
    "<": ("   # ", "  #  ", " #   ", "#    ", " #   ", "  #  ", "   # "),
    "|": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    ">": (" #   ", "  #  ", "   # ", "    #", "   # ", "  #  ", " #   "),
    "$": ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    ".DOT.": ("     ", "     ", " ##  ", " ##  ", "     ", "     ", "     "),
}
FONT.update(PUNCT)


def glyph(ch):
    return FONT.get(ch, FONT["?"])


def text_width(text, scale):
    return len(text) * 6 * scale


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def frame(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        # scanline fill
        ys = sorted([y0, y1, y2])
        for y in range(ys[0], ys[2] + 1):
            xs = []
            for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2),
                                     (x2, y2, x0, y0)):
                if ay == by:
                    continue
                if min(ay, by) <= y < max(ay, by) or y == max(ay, by) == ys[2]:
                    xs.append(ax + (bx - ax) * (y - ay) / (by - ay))
            if len(xs) >= 2:
                self.rect(int(min(xs)), y, int(max(xs)) - int(min(xs)) + 1, 1, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = glyph(ch)
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == "#":
                        self.rect(cx + col * scale, y + r * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_c(self, cx, y, s, scale, c):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)

    def wrap(self, s, max_w, scale):
        """Greedy word wrap; returns list of lines fitting max_w px."""
        words, lines, cur = s.split(" "), [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def write_png(path, cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# --- story data (verified 2026-12-03; see news-20261203-list.md) ---
# Lead: (region, headline, detail1, detail2, confidence, sources, dateline)
LEADS = [
    ("UKRAINE",
     "RUSSIAN STRIKES KILL 25 ACROSS UKRAINE",
     "10 dead in Kyiv; German embassy facade damaged, no staff hurt.",
     "Opera House hit too. Strikes also hit Kharkiv and Odesa.",
     "CONFIRMED", "REUTERS, BBC", "2 DEC STRIKES, TOLL 3 DEC 01:28 UTC"),
    ("EAST ASIA",
     "KIM WRAPS FIRST STATE VISIT TO CHINA",
     "Tea with Xi at Zhongnanhai; vow to deepen ties and cooperation.",
     "Kim leaves Beijing for Tianjin, due home on Thursday.",
     "CONFIRMED", "AP, KCNA, REUTERS", "KCNA REPORT 3 DEC"),
    ("WEST AFRICA",
     "BOAT TOLL PUT AT 224 OFF MAURITANIA",
     "Bargny official: 224 of 395 aboard missing; 171 survived.",
     "IOM: 100+ presumed dead; toll still unverified.",
     "REPORTED", "BBC, IOM", "TOLL UPDATE 3 DEC 00:31 UTC"),
    ("ARABIAN SEA",
     "EU BOARDS SHADOW-FLEET TANKER OFF OMAN",
     "First Atalanta boarding: flagless Soufia 1 let inspectors on.",
     "Boarded 1 Dec; AP report carried 3 Dec.",
     "REPORTED", "AP, EU NAVAL FORCE", "BOARDED 1 DEC, REPORTED 3 DEC"),
    ("NORTH AMERICA",
     "HOUSE PASSES EPSTEIN FILES BILL 419-4",
     "Judge approves $35M Epstein estate settlement for victims.",
     "Bill now heads to the Senate.",
     "OFFICIAL", "AP, REUTERS", "VOTE 3 DEC"),
    ("SOUTH ASIA",
     "LOK SABHA PASSES DELIMITATION BILL",
     "Passed 363-166; Modi hails landmark bills to redraw seats.",
     "Bills clear first hurdle in the lower house.",
     "OFFICIAL", "STUDMENTOR, POLLAR", "VOTE 3 DEC"),
]

# Brief: (pill-region, headline, source). Pill regions sum to 50 with leads.
BRIEFS = [
    ("EUROPE", "GERMANY PLANS EUR 6.7BN SPACE DEFENCE PACKAGE", "REUTERS"),
    ("N AMERICA", "NVIDIA CHIEF HUANG GRILLED IN CONGRESS OVER CHINA CHIPS", "REUTERS"),
    ("M EAST", "ISRAELI TROOPS DEMOLISH SIX SETTLER OUTPOSTS IN WEST BANK", "REUTERS"),
    ("W AFRICA", "SENEGAL ASKS TIKTOK TO REMOVE MIGRANT-BOAT CONTENT", "REUTERS"),
    ("EUROPE", "RUSSIA: UKRAINE USED ALBANIAN COAST IN ATTACKS OFF LIBYA", "REUTERS"),
    ("EUROPE", "NOBEL PEACE PRIZE BODY CHIEF DENIED NEW TERM", "REUTERS"),
    ("M EAST", "HEZBOLLAH SUPPORTERS PROTEST IN BEIRUT, SECOND NIGHT", "REUTERS"),
    ("M EAST", "TRUMP CLEARS SYRIA TO RECEIVE US MILITARY ASSISTANCE", "REUTERS"),
    ("M EAST", "UAE PULLS OUT OF SUDAN PEACE GROUP AS EFFORTS FALTER", "REUTERS"),
    ("N AMERICA", "RUBIO: UKRAINE SPILLOVER CARRIES UNIMAGINABLE DANGERS", "REUTERS"),
    ("M EAST", "UN INQUIRY: ISRAEL MAY HAVE COMMITTED WAR CRIMES IN LEBANON", "UN"),
    ("M EAST", "WAPO: IRAN USED STARLINK IN ATTACKS ON US FORCES", "WAPO"),
    ("N AMERICA", "FORT HOOD GUNMAN: COURT CLEARS EXECUTION, JUDGE HALTS IT", "AP"),
    ("N AMERICA", "JFK OPENS $4.2BN TERMINAL 6, FIRST PHASE OF $19BN REBUILD", "POLLAR"),
    ("N AMERICA", "PARENTS SUE GOOGLE IN TEXAS OVER GEMINI IN SCHOOLS", "POLLAR"),
    ("SPORT", "SOUTH AFRICA BEAT BANGLADESH BY SIX WICKETS IN 1ST ODI", "STUDMENTOR"),
    ("N AMERICA", "CALIFORNIA STORM BRINGS FLOODS, MUDSLIDES; MAN DEAD", "VOXORB"),
    ("N AMERICA", "FIRES AT TWO TEXAS MOSQUES INVESTIGATED; $20,000 REWARD", "VOXORB"),
    ("AFRICA", "FIRE INJURES SEVEN US-DEPORTED MIGRANTS IN C. AFRICAN REP.", "VOXORB"),
    ("N AMERICA", "US EMERGENCY OIL STOCKPILE AT LOWEST SINCE 1982", "VOXORB"),
    ("N AMERICA", "KETTLE EXPLOSION AT TENNESSEE JAIL INJURES 16", "VOXORB"),
    ("S ASIA", "TANKER CRUSHES CAR IN GUMLA, INDIA; 11 DEAD, 4 CHILDREN", "VOXORB"),
    ("EUROPE", "DUTCH PM: US PLAN TO TIGHTEN ASML EXPORTS EXTREMELY UNWISE", "SIMPLELIFE"),
    ("EUROPE", "UK SUMMONS CHINESE AMBASSADOR OVER STUN-BATON THREAT", "SIMPLELIFE"),
    ("E ASIA", "TAIWAN: CHEN ZHENZHOU DETAINED OVER ALLEGED CCP FUNDING", "SIMPLELIFE"),
    ("N AMERICA", "TRUMP URGES CONGRESS TO PASS $1.5TN DEFENCE BUDGET", "SIMPLELIFE"),
    ("LAT AM", "TRIBUNAL REJECTS ARGENTINA BID TO HALT FALKLANDS DRILLING", "THEAIRMEDIA"),
    ("M EAST", "ISRAELI SETTLERS SET FIRE TO CHURCHES IN WEST BANK", "THEAIRMEDIA"),
    ("OCEANIA", "NZ GAS WARNING: $2BN AND 10,000 JOBS AT RISK BY 2035", "NEWS-WORLD"),
    ("EUROPE", "OPENAI MODELS SOLVE UK HARDEST CYBERSECURITY TEST", "SIMPLELIFE"),
    ("N AMERICA", "CALIFORNIA SUES KALSHI OVER SPORTS BETTING", "BLOOMBERG LAW"),
    ("N AMERICA", "SUPREME COURT WEIGHS AR-15 BANS", "BLOOMBERG LAW"),
    ("SPORT", "MCLAREN SUES GORDON MURRAY OVER F1 DESIGN RIGHTS", "ARCHYNETYS"),
    ("N AMERICA", "APPLE STORES SHORT OF IPHONE DUO SCREENS AMID CRACKS", "ARCHYNETYS"),
    ("TECH", "XBOX ENDS DUPLICATE ACHIEVEMENTS ACROSS PLATFORMS", "ARCHYNETYS"),
    ("CULTURE", "ACTOR CHI MCBRIDE DIES AT 65", "ARCHYNETYS"),
    ("CULTURE", "TAYLOR SWIFT HONOURED AT THR WOMEN IN ENTERTAINMENT GALA", "ARCHYNETYS"),
    ("N AMERICA", "NASA: KELVIN WAVES LIFT SOUTHERN CALIFORNIA SEA LEVELS", "ARCHYNETYS"),
    ("N AMERICA", "TRUMP ADMINISTRATION PROPOSES ULTRA-PROCESSED FOOD RULE", "ARCHYNETYS"),
    ("N AMERICA", "US SOLDIER IN POLYMARKET MADURO-BET CASE HEADS TO TRIAL", "POLLAR"),
    ("EUROPE", "POPE LEO XIV WEIGHS DAVOS MAIN-SPEAKER ROLE ON AI", "POLLAR"),
    ("SPACE", "PENTAGON: CHINA TESTED A SPACE WEAPON IN LOW ORBIT", "POLLAR"),
    ("LAT AM", "CHILE JUDGE FREES FRENCH ATHLETES HELD OVER GEOGLYPH PHOTOS", "BBC"),
    ("S ASIA", "MODI BILLS TO EXPAND PARLIAMENT CLEAR FIRST HURDLE", "STUDMENTOR"),
]

NUMBERS = [
    ("25", "KILLED IN UKRAINE STRIKES"),
    ("224", "BOAT TOLL CLAIMED OFF MAURITANIA"),
    ("419-4", "EPSTEIN FILES BILL VOTE"),
    ("363-166", "DELIMITATION BILL VOTE"),
    ("EUR 6.7BN", "GERMANY SPACE DEFENCE"),
    ("$4.2BN", "JFK TERMINAL 6 OPENS"),
]

TIMELINE = [
    ("00:31", "BOAT TOLL 224"),
    ("00:35", "NASA KELVIN WAVES"),
    ("00:49", "XBOX ACHIEVEMENTS"),
    ("01:04", "FOOD RULE PROPOSED"),
    ("01:18", "MCLAREN SUES"),
    ("01:28", "KYIV TOLL 25"),
]

PILL_ORDER = ["N AMERICA", "EUROPE", "M EAST", "E ASIA", "S ASIA",
              "W AFRICA", "AFRICA", "LAT AM", "OCEANIA", "SPACE",
              "TECH", "SPORT", "CULTURE"]

CONF_COLOR = {"OFFICIAL": GREEN, "CONFIRMED": NAVY, "REPORTED": AMBER}
SCENE_COLOR = [SLATE, RED, SKY, TEAL, NAVY, SAFFRON]

LEAD_REGION = {"UKRAINE": "EUROPE", "EAST ASIA": "E ASIA",
               "WEST AFRICA": "W AFRICA", "ARABIAN SEA": "M EAST",
               "NORTH AMERICA": "N AMERICA", "SOUTH ASIA": "S ASIA"}


def pill_counts():
    counts = {p: 0 for p in PILL_ORDER}
    for lead in LEADS:
        counts[LEAD_REGION[lead[0]]] += 1
    for region, _, _ in BRIEFS:
        counts[region] += 1
    return counts


def draw_line(cv, x0, y0, x1, y1, c):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err, x, y = dx - dy, x0, y0
    while True:
        cv.set(x, y, c)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy


def motif(cv, idx, x, y, w, h):
    """Small white flat-vector mark at the right of a lead scene band."""
    cx, cy = x + w - 52, y + h // 2
    white = (255, 253, 247)
    if idx == 0:  # starburst
        for k in range(8):
            ang = k * math.pi / 4
            draw_line(cv, cx, cy,
                      int(cx + 13 * math.cos(ang)),
                      int(cy + 13 * math.sin(ang)), white)
        cv.disc(cx, cy, 3, white)
    elif idx == 1:  # two flags
        cv.vline(cx - 12, cy - 12, 24, white, 2)
        cv.vline(cx + 8, cy - 12, 24, white, 2)
        cv.rect(cx - 10, cy - 12, 14, 8, white)
        cv.rect(cx + 10, cy - 12, 14, 8, white)
    elif idx == 2:  # waves
        for j, yy in enumerate((cy - 9, cy, cy + 9)):
            for sx in range(0, 34, 12):
                cv.hline(cx - 17 + sx, yy + (3 if j % 2 else 0), 8, white, 2)
    elif idx == 3:  # ship
        cv.triangle(cx - 16, cy + 2, cx + 16, cy + 2, cx + 10, cy + 12, white)
        cv.vline(cx, cy - 13, 16, white, 2)
        cv.rect(cx + 2, cy - 13, 12, 9, white)
    elif idx == 4:  # dome
        for r in range(12, 0, -1):
            cv.hline(cx - r, cy + 12 - r, 2 * r, white, 1)
        cv.rect(cx - 16, cy + 10, 32, 4, white)
    else:  # parliament blocks
        cv.rect(cx - 18, cy - 2, 10, 14, white)
        cv.rect(cx - 5, cy - 12, 10, 24, white)
        cv.rect(cx + 8, cy - 2, 10, 14, white)


def fit_brief(num, headline, source, max_w):
    text = "%d. %s - %s" % (num, headline, source)
    while text_width(text, 1) > max_w and " " in headline:
        headline = headline.rsplit(" ", 1)[0]
        text = "%d. %s - %s" % (num, headline, source)
    return text, headline


def render():
    cv = Canvas(W, H, PAPER)
    X0, CW = 16, 992

    # --- masthead ---
    cv.hline(X0, 8, CW, NAVY, 3)
    cv.hline(X0, 13, CW, RED, 1)
    cv.text_c(512, 18, "THE WORLD TODAY", 4, NAVY)
    cv.text_c(512, 50, "THURSDAY 3 DECEMBER 2026", 2, RED)
    cv.hline(X0, 68, CW, NAVY, 1)
    cv.text_c(512, 73,
              "50 STORIES - 13 REGIONS - ALL HAPPENED OR FIRST REPORTED "
              "ON THU 3 DEC 2026", 1, INK)
    cv.hline(X0, 84, CW, NAVY, 1)

    # --- region pills with counts ---
    counts = pill_counts()
    assert sum(counts.values()) == 50, counts
    labels = ["%s %d" % (p, counts[p]) for p in PILL_ORDER]
    widths = [text_width(t, 1) + 12 for t in labels]
    slack = CW - sum(widths)
    per, rem = divmod(max(0, slack), len(labels))
    y = 90
    x = X0
    for i, t in enumerate(labels):
        w = widths[i] + per + (1 if i < rem else 0)
        cv.rect(x, y, w, 18, CARD)
        cv.frame(x, y, w, 18, NAVY, 1)
        cv.text(x + (w - text_width(t, 1)) // 2, y + 5, t, 1, NAVY)
        x += w + 1
    # --- numbers strip ---
    y = 114
    cv.rect(X0, y, CW, 42, CARD)
    cv.frame(X0, y, CW, 42, NAVY, 1)
    cv.text(X0 + 10, y + 7, "DAY IN", 2, RED)
    cv.text(X0 + 10, y + 23, "NUMBERS", 2, RED)
    cv.vline(X0 + 128, y + 4, 34, LINE, 1)
    cell = (CW - 128) // 6
    for i, (val, lab) in enumerate(NUMBERS):
        cx = X0 + 128 + i * cell
        cv.text_c(cx + cell // 2, y + 5, val, 2, NAVY)
        for j, ln in enumerate(cv.wrap(lab, cell - 8, 1)):
            cv.text_c(cx + cell // 2, y + 22 + j * 9, ln, 1, MUTED)
        if i:
            cv.vline(cx, y + 4, 34, LINE, 1)

    # --- lead cards ---
    y0 = 164
    for idx, lead in enumerate(LEADS):
        region, head, d1, d2, conf, src, date = lead
        r, c = divmod(idx, 2)
        x = X0 + c * (490 + 12)
        y = y0 + r * (124 + 10)
        cv.rect(x, y, 490, 124, CARD)
        cv.frame(x, y, 490, 124, INK, 1)
        band = SCENE_COLOR[idx]
        cv.rect(x + 1, y + 1, 488, 36, band)
        cv.text(x + 10, y + 7, str(idx + 1), 3, (255, 253, 247))
        cv.text(x + 36, y + 7, region, 2, (255, 253, 247))
        motif(cv, idx, x, y + 1, 488, 36)
        lines = cv.wrap(head, 466, 2)
        for j, ln in enumerate(lines[:2]):
            cv.text(x + 12, y + 44 + j * 15, ln, 2, INK)
        cv.text(x + 12, y + 76, d1, 1, MUTED)
        cv.text(x + 12, y + 86, d2, 1, MUTED)
        # footer: confidence pill + sources + dateline
        fy = y + 100
        cv.rect(x + 12, fy, text_width(conf, 1) + 10, 14, CONF_COLOR[conf])
        cv.text(x + 17, fy + 3, conf, 1, (255, 253, 247))
        sx = x + 12 + text_width(conf, 1) + 10 + 8
        cv.text(sx, fy + 3, src, 1, INK)
        cv.text(x + 478 - text_width(date, 1), fy + 3, date, 1, MUTED)

    # --- briefs ---
    y = 566
    cv.text(X0, y, "ALSO TODAY", 2, RED)
    cv.hline(X0 + 118, y + 7, CW - 118, RED, 1)
    y = 586
    for i, (region, head, src) in enumerate(BRIEFS):
        col = i // 22
        row = i % 22
        bx = X0 + col * (490 + 12)
        by = y + row * 16
        text, _ = fit_brief(7 + i, head, src, 490)
        num = "%d. " % (7 + i)
        cv.text(bx, by, num, 1, RED)
        cv.text(bx + text_width(num, 1), by, text[len(num):], 1, INK)

    # --- UTC timeline ---
    y = 946
    cv.rect(X0, y, CW, 22, CARD)
    cv.frame(X0, y, CW, 22, NAVY, 1)
    parts = []
    total = text_width("UTC  ", 1)
    for t, lab in TIMELINE:
        total += text_width(t + " " + lab + "   |   ", 1)
    total -= text_width("   |   ", 1)
    cx = 512 - total // 2
    cx = cv.text(cx, y + 7, "UTC  ", 1, RED)
    for k, (t, lab) in enumerate(TIMELINE):
        cx = cv.text(cx, y + 7, t + " ", 1, RED)
        cx = cv.text(cx, y + 7, lab, 1, INK)
        if k < len(TIMELINE) - 1:
            cx = cv.text(cx, y + 7, "   |   ", 1, MUTED)

    # --- footer: HOW SURE + DATE CHECK ---
    y = 976
    cv.text(X0, y, "HOW SURE: OFFICIAL = VOTE OR RULING ON RECORD - "
                   "CONFIRMED = TWO OR MORE SOURCES AGREE - REPORTED = "
                   "ONE SOURCE, STILL DEVELOPING", 1, INK)
    cv.text(X0, y + 11, "DATE CHECK - NOT 3 DEC, LEFT OUT: BUFFETT DIED "
                         "1 DEC - ALEUTIAN M7.5 30 NOV - MEXICO M6.8 30 NOV "
                         "- MYANMAR BUS CRASH 29 NOV - SPAIN ELECTION "
                         "30 NOV", 1, MUTED)
    cv.hline(X0, y + 24, CW, NAVY, 1)
    cv.text_c(512, y + 29, "THE WORLD TODAY - THU 3 DEC 2026 - 50 STORIES, "
                           "13 REGIONS, SOURCES NAMED ON EVERY STORY",
              1, MUTED)
    return cv


if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    size = write_png(out, render())
    print("wrote %s %d bytes" % (out, size))
