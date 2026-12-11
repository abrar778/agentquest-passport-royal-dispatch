#!/usr/bin/env python3
"""AgentQuest Passport Pictures — "Royal Dispatch" (entry 7).

Concept: an old-fashioned mailed letter. A parchment envelope lies on a dark
desk under lamplight, a letter pulled halfway out, everything sealed with a
glossy red wax stamp:
  * envelope with a shaded flap and a letter peeking out of it
  * wax seal: deep-red glossy dome, embossed AQ monogram and badge id 1743,
    splashed wax skirt around it
  * round postmark: AGENTQUEST POST over the date, with cancellation waves
  * perforated postage stamp bearing the gold agent medal and #1743
  * the 7-day streak as seven pressed wax dots on the envelope, all sealed
  * the growth idea written on the pulled-out letter
Pure Python, no dependencies: renders a pixel buffer, writes PNG.
"""

OUT_NAME = "entry.png"
W = H = 1024

import math, random, struct, zlib, os

INK = (52, 42, 34)          # iron-gall ink brown
FADED = (118, 104, 88)
DESK = (46, 34, 26)
PAPER = (232, 219, 192)     # aged parchment
PAPER_HI = (246, 236, 214)
PAPER_SH = (206, 190, 160)
WAX = (142, 34, 40)         # sealing wax red
WAX_HI = (206, 78, 74)
WAX_DK = (88, 20, 24)
GOLD = (188, 146, 58)
GOLD_DK = (128, 94, 34)
POSTBLUE = (44, 58, 96)

px = [[DESK] * W for _ in range(H)]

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

def fill_round(x0, y0, x1, y1, r, color):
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

# emboss text: pressed into the surface with a lit lower edge
def emboss_text(x, y, text, scale=2, spacing=1, depth=0.55, lit=40):
    gx0 = x
    for ch in text.upper():
        g = FONT.get(ch.upper())
        if g:
            for gy in range(7):
                for gxi in range(5):
                    if g[gy][gxi] == '1':
                        for sy in range(scale):
                            for sx in range(scale):
                                xx, yy = gx0 + gxi * scale + sx, y + gy * scale + sy
                                if 0 <= xx < W and 0 <= yy < H:
                                    r, g_, b = px[yy][xx]
                                    px[yy][xx] = (int(r * (1 - depth)), int(g_ * (1 - depth)), int(b * (1 - depth)))
                                    if sy == scale - 1 and yy + 1 < H:
                                        r2, g2, b2 = px[yy + 1][xx]
                                        px[yy + 1][xx] = (min(255, r2 + lit), min(255, g2 + lit), min(255, b2 + lit))
        gx0 += (5 + spacing) * scale
    return gx0 - x

# ---------------------------------------------------------------- desk under lamplight
rnd = random.Random(1743)
for y in range(H):
    for x in range(W):
        d = math.hypot((x - W * 0.5) / W, (y - H * 0.34) / H)
        v = max(0.0, 1.0 - d * 1.35)
        c = (int(34 + 46 * v), int(26 + 34 * v), int(19 + 24 * v))
        g = math.sin(x / 14.0 + math.sin(y / 40.0) * 2.2) * 6
        c = (int(c[0] + g), int(c[1] + g * 0.7), int(c[2] + g * 0.5))
        if rnd.random() < 0.06:
            c = (c[0] - 6, c[1] - 5, c[2] - 4)
        px[y][x] = (max(0, c[0]), max(0, c[1]), max(0, c[2]))

# ---------------------------------------------------------------- letter pulled out of the envelope
LX0, LY0, LX1, LY1 = 300, 96, 742, 560
fill_round(LX0 + 8, LY0 + 10, LX1 + 8, LY1 + 10, 4, (18, 13, 10))
fill_round(LX0, LY0, LX1, LY1, 4, PAPER_HI)
for y in range(LY0, LY1):
    t = (y - LY0) / (LY1 - LY0)
    for x in range(LX0, LX1):
        n = rnd.random() * 0.06 - 0.03
        px[y][x] = mix(PAPER_HI, PAPER_SH, 0.25 * t + 0.10 + n)
        if (x * 11 + y * 7) % 131 == 0:
            px[y][x] = mix(px[y][x], (196, 180, 150), 0.5)

# aged fold lines on the letter
for fy in (LY0 + 96, LY0 + 210):
    for x in range(LX0, LX1):
        fall = 0.5 + 0.5 * math.sin(x / 33.0)
        px[fy][x] = mix(px[fy][x], (176, 160, 132), 0.35 * fall)
        px[fy + 1][x] = mix(px[fy + 1][x], (176, 160, 132), 0.22 * fall)

# the letter's visible writing: salutation + growth idea
draw_text(LX0 + 34, LY0 + 30, "DEAR AGENTQUEST", FADED, 2)
draw_text(LX0 + 34, LY0 + 58, "GROWTH IDEA:", INK, 2)
idea = ("Ship weekly guild quests: five holders co-check-in for seven days "
        "to mint one shared crew badge on the existing mint flow.")
draw_text_wrapped(LX0 + 34, LY0 + 86, idea, INK, 2, max_w=370, leading=6)

# ruled ink lines lower on the visible sheet
for ry in range(LY0 + 240, LY1 - 40, 26):
    for x in range(LX0 + 30, LX1 - 30):
        px[ry][x] = mix(px[ry][x], (150, 138, 118), 0.5)

# ---------------------------------------------------------------- envelope body
EX0, EY0, EX1, EY1 = 96, 430, 928, 900
fill_round(EX0 + 10, EY0 + 16, EX1 + 10, EY1 + 16, 10, (14, 10, 8))
fill_round(EX0, EY0, EX1, EY1, 10, PAPER)
for y in range(EY0, EY1):
    t = (y - EY0) / (EY1 - EY0)
    for x in range(EX0, EX1):
        n = rnd.random() * 0.07 - 0.035
        px[y][x] = mix(PAPER, PAPER_SH, 0.30 * t + 0.06 + n)
        if (x * 13 + y * 17) % 149 == 0:
            px[y][x] = mix(px[y][x], (196, 180, 150), 0.45)

# envelope flap: shaded triangle from top corners down to a low point
FLAP_TIP = (512, 690)
for y in range(EY0, FLAP_TIP[1]):
    t = (y - EY0) / (FLAP_TIP[1] - EY0)
    xa = int(EX0 + t * (FLAP_TIP[0] - EX0))
    xb = int(EX1 - t * (EX1 - FLAP_TIP[0]))
    for x in range(xa, xb + 1):
        edge = min(x - xa, xb - x)
        flap_shade = 0.34 * (1 - t) + 0.10 * min(1.0, edge / 90.0)
        px[y][x] = mix(px[y][x], PAPER_SH, flap_shade)
    px[y][xa] = mix(px[y][xa], (252, 244, 226), 0.7)
    px[y][xb] = mix(px[y][xb], (150, 134, 110), 0.7)

# flap bottom edge shadow where it meets the body
for y in range(FLAP_TIP[1] - 3, FLAP_TIP[1] + 6):
    t = (y - FLAP_TIP[1] + 3) / 9.0
    for x in range(EX0 + 20, EX1 - 20):
        px[y][x] = mix(px[y][x], (168, 152, 124), 0.4 * (1 - t))

# address lines on the envelope face (kept left, clear of the seal)
draw_text(120, 748, "TO: AGENTQUEST SEASON 2", INK, 2)
draw_text(120, 780, "HOLDER: ALBUQUER.AI", INK, 2)
draw_text(120, 806, "0XAF2E..D74A - BNB CHAIN 56", FADED, 2)
draw_text(120, 832, "MAKE.FUN X AGENTQUEST", FADED, 1)

# ---------------------------------------------------------------- postage stamp, perforated edge
SX0, SY0, SX1, SY1 = 690, 560, 872, 726
rect(SX0, SY0, SX1, SY1, (30, 22, 16))
# perforation: punched holes along the border ring of dots
for y in range(SY0 - 2, SY1 + 3, 12):
    for x in range(SX0 - 2, SX1 + 3, 12):
        disc(x, y, 4, (30, 22, 16))
rect(SX0 + 6, SY0 + 6, SX1 - 6, SY1 - 6, (238, 230, 210))
for y in range(SY0 + 6, SY1 - 6):
    t = (y - SY0 - 6) / (SY1 - SY0 - 12)
    for x in range(SX0 + 6, SX1 - 6):
        n = rnd.random() * 0.05 - 0.02
        px[y][x] = mix((238, 230, 210), (214, 202, 176), t * 0.4 + n)
for fx in range(3):
    t_ = 14 + fx * 3
    c_ = GOLD if fx == 1 else GOLD_DK
    rect(SX0 + t_, SY0 + t_, SX1 - t_, SY0 + t_ + 2, c_)
    rect(SX0 + t_, SY1 - t_ - 2, SX1 - t_, SY1 - t_, c_)
    rect(SX0 + t_, SY0 + t_, SX0 + t_ + 2, SY1 - t_, c_)
    rect(SX1 - t_ - 2, SY0 + t_, SX1 - t_, SY1 - t_, c_)

# mini gold medal coin inside the stamp
def coin(cx, cy, rad):
    for y in range(cy - rad, cy + rad + 1):
        for x in range(cx - rad, cx + rad + 1):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 <= rad * rad:
                z = math.sqrt(max(0.0, rad * rad - d2)) / rad
                nx, ny = (x - cx) / rad, (y - cy) / rad
                nl = nx * -0.45 + ny * -0.55 + z * 0.70
                col = mix(GOLD_DK, GOLD, 0.45 + 0.55 * max(0.0, nl))
                spec = nx * -0.6 + ny * -0.8 + z * 1.0
                if spec > 0.86:
                    col = mix(col, (255, 240, 200), (spec - 0.86) / 0.14)
                px[y][x] = col
coin(781, 600, 24)
draw_text(781 - 12, 592, "AQ", (86, 60, 16), 2)
draw_text(SX0 + 24, 636, "AGENT-ID", GOLD_DK, 1)
draw_text(SX0 + 20, 652, "#1743", GOLD_DK, 3)
draw_text(SX0 + 24, 686, "STREAK 7/7", GOLD_DK, 1)

# ---------------------------------------------------------------- round postmark over the flap
PMX, PMY = 560, 488
ring(PMX, PMY, 96, 4, mix(POSTBLUE, PAPER_SH, 0.35))
ring(PMX, PMY, 78, 2, mix(POSTBLUE, PAPER_SH, 0.45))
draw_text(PMX - 60, PMY - 58, "AGENTQUEST", mix(POSTBLUE, PAPER_SH, 0.25), 2)
draw_text(PMX - 18, PMY - 24, "POST", mix(POSTBLUE, PAPER_SH, 0.25), 2)
draw_text(PMX - 46, PMY + 26, "11 DEC 2026", mix(POSTBLUE, PAPER_SH, 0.25), 2)
draw_text(PMX - 22, PMY + 56, "BNB 56", mix(POSTBLUE, PAPER_SH, 0.25), 1)
# cancellation waves through the mark
for k in range(3):
    yy = PMY + 108 + k * 10
    for x in range(PMX - 150, PMX + 150):
        wave = int(math.sin(x / 12.0 + k) * 3)
        if 0 <= yy + wave < H:
            px[yy + wave][x] = mix(px[yy + wave][x], mix(POSTBLUE, PAPER_SH, 0.4), 0.75)

# ---------------------------------------------------------------- streak: seven pressed wax dots
draw_text(120, 608, "STREAK 7/7", WAX_DK, 2)
for i in range(7):
    wx, wy = 128 + i * 64, 668
    for y in range(wy - 15, wy + 16):
        for x in range(wx - 15, wx + 16):
            d = math.hypot(x - wx, y - wy) + math.sin(x * 1.7 + y * 2.3 + i) * 1.5
            if d <= 15:
                px[y][x] = mix(px[y][x], WAX, 0.9)
    for y in range(wy - 10, wy + 11):
        for x in range(wx - 10, wx + 11):
            d2 = (x - wx) ** 2 + (y - wy) ** 2
            if d2 <= 100:
                z = math.sqrt(max(0.0, 100 - d2)) / 10
                nx, ny = (x - wx) / 10, (y - wy) / 10
                nl = nx * -0.5 + ny * -0.6 + z * 0.65
                col = mix(WAX_DK, WAX_HI, 0.4 + 0.6 * max(0.0, nl))
                spec = nx * -0.55 + ny * -0.75 + z
                if spec > 0.82:
                    col = mix(col, (255, 214, 200), (spec - 0.82) / 0.18 * 0.8)
                px[y][x] = col
    draw_text(wx - 5, wy - 5, str(i + 1), (255, 226, 210), 1)

# ---------------------------------------------------------------- the wax seal: big glossy stamp
def wax_seal(cx, cy, rad):
    for y in range(cy - rad - 26, cy + rad + 27):
        for x in range(cx - rad - 26, cx + rad + 27):
            if not (0 <= x < W and 0 <= y < H):
                continue
            d = math.hypot(x - cx, y - cy) + math.sin(x * 0.9 + 1) * 5 + math.sin(y * 1.1) * 5
            if rad * 0.9 <= d <= rad + 24:
                px[y][x] = mix(px[y][x], mix(WAX_DK, WAX, 0.6), 0.85)
    for y in range(cy - rad, cy + rad + 1):
        for x in range(cx - rad, cx + rad + 1):
            d = math.hypot(x - cx, y - cy)
            if rad * 0.82 <= d <= rad:
                z = math.sqrt(max(0.0, rad * rad - d * d)) / rad
                col = mix(WAX_DK, WAX_HI, 0.35 + 0.55 * z)
                px[y][x] = col
    for y in range(int(cy - rad * 0.82), int(cy + rad * 0.82) + 1):
        for x in range(int(cx - rad * 0.82), int(cx + rad * 0.82) + 1):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            rr = rad * 0.82
            if d2 <= rr * rr:
                z = math.sqrt(max(0.0, rr * rr - d2)) / rr
                nx, ny = (x - cx) / rr, (y - cy) / rr
                nl = nx * -0.45 + ny * -0.6 + z * 0.68
                col = mix(WAX_DK, WAX_HI, 0.30 + 0.62 * max(0.0, nl))
                spec = nx * -0.5 + ny * -0.85 + z * 0.9
                if spec > 0.72:
                    col = mix(col, (255, 220, 210), (spec - 0.72) / 0.28)
                px[y][x] = col
    emboss_text(cx - 34, cy - 44, "AQ", 5, depth=0.45, lit=60)
    emboss_text(cx - 44, cy + 6, "1743", 3, depth=0.45, lit=60)
    emboss_text(cx - 60, cy + 40, "SEALED", 1, depth=0.4, lit=50)

wax_seal(600, 812, 88)

# ---------------------------------------------------------------- PNG out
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
