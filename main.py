#!/usr/bin/env python3
"""AgentQuest Passport Pictures — upgraded boarding-pass ticket (entry 5).

Concept: "Mission Boarding Pass, First Class" — the entry-2 ticket rebuilt with
real lighting and material work:
  * spotlight tarmac backdrop with a scan line caught mid-ticket
  * warm paper body with per-pixel grain, vertical shade and glass sheen
  * stub: AGENTQUEST header, holder, badge id #1743 huge, wallet/chain,
    perforated day-1 punch, guard-bar barcode
  * perforation: dotted cut line with punched holes casting inner shadow
  * body: all 7 streak slots STAMPED (streak complete), a struck gold 3D
    medal with dome highlight, bevel and milled edge, a holographic foil
    strip, and the guild-quest growth idea in high-contrast ink
Pure Python, no dependencies: renders a pixel buffer, writes PNG.
"""

OUT_NAME = "entry.png"
W = H = 1024

INK = (26, 30, 40)
TARMAC = (13, 16, 24)
CARD = (247, 243, 234)
CARD_SHADE = (231, 225, 212)
ACCENT = (196, 44, 58)
GOLD = (196, 156, 66)
GOLD_DARK = (146, 110, 40)
STAMP_BLUE = (38, 66, 128)
GREEN = (24, 118, 70)

import math, random

px = [[TARMAC] * W for _ in range(H)]

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def mix(c1, c2, t):
    return lerp(c1, c2, max(0.0, min(1.0, t)))

def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        row = px[y]
        for x in range(max(0, x0), min(W, x1)):
            row[x] = color

def disc(cx, cy, rad, color):
    r2 = rad * rad
    for y in range(int(cy - rad), int(cy + rad) + 1):
        for x in range(int(cx - rad), int(cx + rad) + 1):
            if 0 <= x < W and 0 <= y < H and (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                px[y][x] = color

def ring(cx, cy, rad, thick, color):
    ri, ro = (rad - thick) ** 2, (rad + thick) ** 2
    for y in range(int(cy - rad - thick), int(cy + rad + thick) + 1):
        for x in range(int(cx - rad - thick), int(cx + rad + thick) + 1):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if 0 <= x < W and 0 <= y < H and ri <= d2 <= ro:
                px[y][x] = color

def fill_round_card(x0, y0, x1, y1, r, color):
    for y in range(max(0, y0), min(H, y1)):
        row = px[y]
        for x in range(max(0, x0), min(W, x1)):
            dx = 0 if x0 + r <= x <= x1 - r else min(abs(x - (x0 + r)), abs(x - (x1 - r)))
            dy = 0 if y0 + r <= y <= y1 - r else min(abs(y - (y0 + r)), abs(y - (y1 - r)))
            if dx * dx + dy * dy <= r * r:
                row[x] = color

FONT = {
'A':["00100","01010","10001","11111","10001","10001","10001"],
'B':["11110","10001","10001","11110","10001","10001","11110"],
'C':["01111","10000","10000","10000","10000","10000","01111"],
'D':["11110","10001","10001","10001","10001","10001","11110"],
'E':["11111","10000","10000","11110","10000","10000","11111"],
'F':["11111","10000","10000","11110","10000","10000","10000"],
'G':["01111","10000","10000","10111","10001","10001","01110"],
'H':["10001","10001","10001","11111","10001","10001","10001"],
'I':["11111","00100","00100","00100","00100","00100","11111"],
'J':["00111","00010","00010","00010","10010","10010","01100"],
'K':["10001","10010","10100","11000","10100","10010","10001"],
'L':["10000","10000","10000","10000","10000","10000","11111"],
'M':["10001","11011","10101","10101","10001","10001","10001"],
'N':["10001","11001","10101","10011","10001","10001","10001"],
'O':["01110","10001","10001","10001","10001","10001","01110"],
'P':["11110","10001","10001","11110","10000","10000","10000"],
'Q':["01110","10001","10001","10001","10101","10010","01101"],
'R':["11110","10001","10001","11110","10100","10010","10001"],
'S':["01111","10000","10000","01110","00001","00001","11110"],
'T':["11111","00100","00100","00100","00100","00100","00100"],
'U':["10001","10001","10001","10001","10001","10001","01110"],
'V':["10001","10001","10001","10001","10001","01010","00100"],
'W':["10001","10001","10001","10101","10101","11011","10001"],
'X':["10001","01010","00100","00100","01010","10001","10001"],
'Y':["10001","01010","00100","00100","00100","00100","00100"],
'Z':["11111","00001","00010","00100","01000","10000","11111"],
'0':["01110","10001","10011","10101","11001","10001","01110"],
'1':["00100","01100","00100","00100","00100","00100","01110"],
'2':["01110","10001","00001","00110","01000","10000","11111"],
'3':["11110","00001","00001","01110","00001","00001","11110"],
'4':["00010","00110","01010","10010","11111","00010","00010"],
'5':["11111","10000","11110","00001","00001","10001","01110"],
'6':["01110","10000","11110","10001","10001","10001","01110"],
'7':["11111","00001","00010","00100","01000","01000","01000"],
'8':["01110","10001","10001","01110","10001","10001","01110"],
'9':["01110","10001","10001","01111","00001","00001","01110"],
' ':["00000","00000","00000","00000","00000","00000","00000"],
'.':["00000","00000","00000","00000","00100","00100","00100"],
',':["00000","00000","00000","00110","00100","01000","00000"],
'-':["00000","00000","11111","00000","00000","00000","00000"],
':':["00000","00100","00000","00000","00100","00000","00000"],
'/':["00001","00010","00010","00100","01000","01000","10000"],
'#':["01010","11111","01010","01010","01010","11111","01010"],
'(':["00010","00100","01000","01000","01000","00100","00010"],
')':["01000","00100","00010","00010","00010","00100","01000"],
'!':["00100","00100","00100","00100","00100","00000","00100"],
'+':["00000","00100","11111","00100","00000","00100","00000"],
"'":["00100","00100","00000","00000","00000","00000","00000"],
}

def draw_text(x, y, text, color, scale=2, spacing=1):
    cx = x
    for ch in text:
        g = FONT.get(ch.upper())
        if g:
            for gy, rowbits in enumerate(g):
                for gx, bit in enumerate(rowbits):
                    if bit == '1':
                        rect(cx + gx * scale, y + gy * scale,
                             cx + gx * scale + scale, y + gy * scale + scale, color)
        cx += 5 * scale + spacing * scale
    return cx - x

def text_w(text, scale=2, spacing=1):
    return len(text) * (5 + spacing) * scale - spacing * scale

def draw_text_wrapped(x, y, text, color, scale=2, max_w=440, leading=6):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if text_w(t, scale) <= max_w:
            cur = t
        else:
            lines.append(cur); cur = w_
    if cur: lines.append(cur)
    ly = y
    for ln in lines:
        draw_text(x, ly, ln, color, scale)
        ly += 7 * scale + leading
    return ly

# ---------------------------------------------------------------- backdrop: spotlight tarmac
for y in range(H):
    row = px[y]
    for x in range(W):
        d = math.hypot((x - W / 2) / W, (y - H * 0.42) / H)
        v = max(0.0, 1.0 - d * 1.45)
        c = (13 + int(16 * v), 16 + int(20 * v), 24 + int(30 * v))
        if ((x + y) // 60) % 2 == 0:
            c = mix(c, (24, 30, 42), 0.35)
        row[x] = c

# runway center stripes, faint
for y in range(0, H, 18):
    for x in range(W // 2 - 3, W // 2 + 3):
        px[y][x] = mix(px[y][x], (40, 48, 66), 0.4)

# scanning beam: bright horizontal line with soft gaussian falloff
BEAM_Y = 512
for y in range(BEAM_Y - 26, BEAM_Y + 27):
    fall = math.exp(-((y - BEAM_Y) ** 2) / 260)
    for x in range(W):
        px[y][x] = mix(px[y][x], (150, 170, 210), 0.5 * fall)

# ---------------------------------------------------------------- ticket card
CX0, CY0, CX1, CY1 = 88, 132, 936, 916
rnd = random.Random(1743)

# soft shadow
for y in range(CY1, CY1 + 46):
    fall = 1.0 - (y - CY1) / 46
    for x in range(CX0 + 10, CX1 + 26):
        px[y][x] = mix(px[y][x], (5, 7, 11), 0.75 * fall)

fill_round_card(CX0, CY0, CX1, CY1, 26, CARD)

# per-pixel paper shade + grain
for y in range(CY0, CY1):
    t = (y - CY0) / (CY1 - CY0)
    shade_v = 0.10 * math.sin(t * math.pi) + 0.12 * t
    for x in range(CX0, CX1):
        n = rnd.random() * 0.05 - 0.02
        px[y][x] = mix(CARD, CARD_SHADE, shade_v + n)
        if (x * 7 + y * 13) % 97 == 0:
            px[y][x] = mix(px[y][x], (210, 202, 188), 0.5)

# glass sheen across the paper
for y in range(CY0, CY1):
    for x in range(CX0, CX1):
        d = abs((x - y * 0.35) - 430)
        if d < 60:
            px[y][x] = mix(px[y][x], (255, 252, 244), 0.16 * (1 - d / 60))

SPLIT = 396

# ---------------------------------------------------------------- stub
draw_text(118, 168, "AGENTQUEST", ACCENT, 3)
draw_text(118, 220, "PASSPORT CONTROL", INK, 2)

draw_text(118, 282, "AGENT-ID", INK, 2)
draw_text(118, 312, "#1743", STAMP_BLUE, 6)

draw_text(118, 396, "HOLDER: ALBUQUER.AI", INK, 2)
draw_text(118, 426, "WALLET: 0xAF2E..D74A", INK, 2)
draw_text(118, 456, "CHAIN: BNB CHAIN (56)", INK, 2)

draw_text(118, 512, "CHECK-IN STREAK", INK, 2)
draw_text(118, 542, "DAY 7 / 7", ACCENT, 4)
draw_text(118, 606, "STREAK COMPLETE", GREEN, 2)

# punched hole with inner shadow
disc(146, 668, 26, (12, 15, 21))
disc(146, 668, 21, (44, 40, 34))
disc(143, 665, 18, CARD_SHADE)
draw_text(186, 656, "PUNCHED:", INK, 2)
draw_text(186, 686, "DAY 1 OK", ACCENT, 2)

# guard-bar barcode
rndb = random.Random(1743)
bx = 118
rect(bx, 740, bx + 4, 818, INK); bx += 10
while bx < SPLIT - 56:
    bw = rndb.choice((3, 3, 5, 7))
    rect(bx, 740, bx + bw, 818, INK)
    bx += bw + rndb.choice((4, 6))
rect(bx, 740, bx + 4, 818, INK)
draw_text(118, 828, "SEAT 1A  GATE AQ-7", INK, 2)

# ---------------------------------------------------------------- perforation
for y in range(CY0 + 30, CY1 - 24, 24):
    disc(SPLIT, y, 8, mix(TARMAC, (40, 46, 60), 0.35))
    disc(SPLIT - 1, y, 6, (208, 200, 186))
    disc(SPLIT, y, 5, TARMAC)

# ---------------------------------------------------------------- body
draw_text(440, 176, "BOARDING PASS", ACCENT, 3)
draw_text(440, 228, "TO: AGENTQUEST SEASON 2", INK, 2)

# streak slots: all seven stamped
draw_text(440, 288, "STREAK SLOTS:", INK, 2)
for i in range(7):
    cx = 470 + i * 64
    disc(cx, 352, 21, mix(CARD, CARD_SHADE, 0.6))
    disc(cx, 352, 17, STAMP_BLUE)
    disc(cx - 4, 348, 5, (86, 112, 170))
    draw_text(cx - 5, 345, str(i + 1), CARD, 2)
    draw_text(cx - 24, 382, "DAY %d" % (i + 1), mix(INK, STAMP_BLUE, 0.5), 1)
draw_text(440, 416, "ALL 7 DAYS STAMPED - FLIGHT CLEARED", GREEN, 2)
def medal(cx, cy, rad):
    for a in range(0, 360):
        ar = math.radians(a)
        for t in range(rad, rad + 9):
            x = int(cx + math.cos(ar) * t)
            y = int(cy + math.sin(ar) * t)
            if 0 <= x < W and 0 <= y < H:
                lit = 0.5 + 0.5 * math.sin(ar + math.pi / 4)
                col = mix(GOLD_DARK, (238, 206, 118), lit)
                if a % 30 < 4:
                    col = mix(col, (110, 82, 28), 0.5)
                px[y][x] = col
    for y in range(cy - rad, cy + rad + 1):
        for x in range(cx - rad, cx + rad + 1):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 <= rad * rad:
                z = math.sqrt(max(0.0, rad * rad - d2)) / rad
                nx, ny = (x - cx) / rad, (y - cy) / rad
                nl = nx * -0.45 + ny * -0.55 + z * 0.70
                col = mix(GOLD_DARK, GOLD, 0.45 + 0.55 * max(0.0, nl))
                spec = nx * -0.6 + ny * -0.8 + z * 1.0
                if spec > 0.86:
                    col = mix(col, (255, 244, 210), (spec - 0.86) / 0.14)
                px[y][x] = col
    ring(cx, cy, rad - 6, 2, GOLD_DARK)
    draw_text(cx - 26, cy - 20, "AGENT", GOLD_DARK, 1)
    draw_text(cx - 26, cy - 6, "QUEST", GOLD_DARK, 1)
    draw_text(cx - 21, cy + 8, "1743", GOLD_DARK, 1)

medal(830, 250, 52)

# holographic foil strip: hue sweep with glass sheen
FOIL_Y0, FOIL_Y1 = 444, 480
for y in range(FOIL_Y0, FOIL_Y1):
    t = (y - FOIL_Y0) / (FOIL_Y1 - FOIL_Y0)
    for x in range(440, CX1 - 26):
        u = (x / 120.0 + t * 1.4) % 1.0
        if u < 1 / 3:   col = (120, 200, 235)
        elif u < 2 / 3: col = (185, 130, 220)
        else:           col = (130, 220, 170)
        sheen = 0.30 + 0.30 * math.sin((x - 440) / 46.0 + t * 6.0)
        px[y][x] = mix(mix((232, 226, 214), col, 0.55), (255, 255, 255), max(0.0, sheen) * 0.5)
draw_text(446, FOIL_Y0 + 9, "HOLOGRAM", (30, 40, 55), 1)
draw_text(560, FOIL_Y0 + 9, "BNB CHAIN AGENT ID 1743", (30, 40, 55), 1)

# ---------------------------------------------------------------- growth idea
draw_text(440, 520, "GROWTH IDEA", ACCENT, 2)
for x in range(440, 900):
    px[514][x] = ACCENT
    px[515][x] = ACCENT

idea = ("Ship weekly guild quests: five holders co-check-in for seven days to mint "
        "one shared crew badge on the existing mint flow, staged this week.")
draw_text_wrapped(440, 540, idea, INK, 2, max_w=452, leading=6)

draw_text(440, 700, "CLEAR PROOF, ONE LOOK:", INK, 1)
draw_text(440, 718, "BADGE 1743 + STREAK 7/7 COMPLETE", INK, 1)

# footer band
rect(CX0 + 26, CY1 - 78, CX1 - 26, CY1 - 40, mix(CARD, CARD_SHADE, 0.7))
draw_text(464, CY1 - 66, "MAKE.FUN  X  AGENTQUEST  X  BNB CHAIN", INK, 1)
draw_text(118, CY1 - 66, "TICKET CLASS: FIRST", ACCENT, 1)

# ---------------------------------------------------------------- PNG out
import struct, zlib, os

def crc32(buf):
    c = 0xffffffff
    for b in buf:
        c ^= b
        for _ in range(8):
            c = (c >> 1) ^ (0xEDB88320 if c & 1 else 0)
    return c ^ 0xffffffff

def chunk(tag, data):
    return (len(data).to_bytes(4, "big") + tag + data +
            crc32(tag + data).to_bytes(4, "big"))

raw = bytearray()
for y in range(H):
    raw.append(0)
    for x in range(W):
        raw += bytes(px[y][x])

png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))

os.makedirs("/output", exist_ok=True)
with open(f"/output/{OUT_NAME}", "wb") as f:
    f.write(png)
print(f"wrote /output/{OUT_NAME} ({len(png)} bytes)")
