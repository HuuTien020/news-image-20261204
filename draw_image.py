#!/usr/bin/env python3
"""Draw the front page for Friday 4 December 2026.

Original work drawn in this session with Pillow: flat vector-style panels,
no copied images. Stories verified from AP, Reuters, UN News and the US
Senate Banking Committee (reported 2-4 December 2026, as carried in the
4 December morning news cycle).

Output: entry.png, 800x1024, well under the 1 MiB / 1024x1024 gate.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 800, 1024
PAPER = (253, 246, 233)   # cream newsprint
INK = (26, 26, 26)
RED = (163, 22, 33)
NAVY = (31, 58, 95)
GREY = (90, 90, 90)
SKY = (178, 214, 235)
GOLD = (212, 160, 44)

FD = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = FD + "DejaVuSerif-Bold.ttf"
SERIF = FD + "DejaVuSerif.ttf"
SANS_B = FD + "DejaVuSans-Bold.ttf"
SANS = FD + "DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap to the given pixel width."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, width, fill=INK, leading=None):
    """Draw wrapped paragraph, return y after the last line."""
    leading = leading or int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def kicker(draw, x, y, text):
    f = font(SANS_B, 14)
    draw.text((x, y), text.upper(), font=f, fill=RED)
    return y + 20


def headline(draw, x, y, text, size, width):
    f = font(SERIF_B, size)
    return para(draw, x, y, text, f, width, leading=int(size * 1.12))


def rule(draw, y, weight=2):
    draw.line([(28, y), (W - 28, y)], fill=INK, width=weight)


# ---- small vector illustrations (all drawn with PIL primitives) ----

def draw_chip(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    d.rectangle([x + 8, y + 8, x + w - 8, y + h - 8], outline=(255, 255, 255), width=2)
    cx, cy = x + w // 2, y + h // 2
    d.rounded_rectangle([cx - 52, cy - 42, cx + 52, cy + 42], radius=8,
                        fill=(20, 20, 20), outline=GOLD, width=3)
    for i in range(5):  # pins top/bottom
        px = cx - 40 + i * 20
        d.rectangle([px - 3, y + h - 8, px + 3, y + h + 2], fill=GOLD)
        d.rectangle([px - 3, y - 2, px + 3, y + 8], fill=GOLD)
    for i in range(3):  # pins left/right
        py = cy - 24 + i * 24
        d.rectangle([x - 2, py - 3, x + 8, py + 3], fill=GOLD)
        d.rectangle([x + w - 8, py - 3, x + w + 2, py + 3], fill=GOLD)
    f = font(SANS_B, 34)
    d.text((cx, cy), "AI", font=f, fill=(255, 255, 255), anchor="mm")
    d.text((cx, cy + 34), "CHIPS", font=font(SANS_B, 11), fill=GOLD, anchor="mm")


def draw_mall(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    # smoke
    for sx, sy, r in [(x + 60, y + 22, 16), (x + 90, y + 12, 20), (x + 122, y + 24, 14)]:
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(120, 120, 120))
    # building with a cracked roof
    bx, by, bw, bh = x + 30, y + 52, w - 60, h - 72
    d.polygon([(bx, by + 26), (bx + bw * 0.3, by), (bx + bw * 0.55, by + 20),
               (bx + bw * 0.75, by + 4), (bx + bw, by + 26)],
              fill=(70, 70, 70))
    d.rectangle([bx, by + 26, bx + bw, by + bh], fill=(150, 148, 140))
    for i in range(6):  # shop windows
        wx = bx + 12 + i * ((bw - 24) // 6)
        d.rectangle([wx, by + 36, wx + (bw - 24) // 6 - 8, by + bh - 6],
                    fill=(40, 60, 90))
    d.rectangle([bx + bw // 2 - 16, by + bh - 16, bx + bw // 2 + 16, by + bh],
                fill=(40, 40, 40))


def draw_parliament(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 222, 200))
    bx, by, bw, bh = x + 26, y + 46, w - 52, h - 56
    d.rectangle([bx, by + 30, bx + bw, by + bh], fill=(196, 178, 140))
    # dome
    d.pieslice([bx + bw // 2 - 34, by - 6, bx + bw // 2 + 34, by + 62],
               180, 360, fill=(150, 60, 50))
    d.rectangle([bx + bw // 2 - 3, by - 22, bx + bw // 2 + 3, by - 4], fill=INK)
    d.polygon([(bx + bw // 2 - 3, by - 22), (bx + bw // 2 + 16, by - 16),
               (bx + bw // 2 - 3, by - 10)], fill=(255, 140, 0))
    # columns
    for i in range(5):
        cx = bx + 16 + i * ((bw - 32) // 5)
        d.rectangle([cx, by + 44, cx + 12, by + bh - 10], fill=(240, 232, 214))
    d.rectangle([bx, by + bh - 10, bx + bw, by + bh], fill=(120, 100, 70))


def draw_flood(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    # mountains
    d.polygon([(x, y + h), (x + 70, y + 18), (x + 150, y + h)], fill=(90, 110, 130))
    d.polygon([(x + 60, y + 34), (x + 70, y + 18), (x + 82, y + 36)], fill=(255, 255, 255))
    d.polygon([(x + 110, y + h), (x + 185, y + 30), (x + 250, y + h)],
              fill=(70, 90, 110))
    d.polygon([(x + 175, y + 44), (x + 185, y + 30), (x + 196, y + 46)],
              fill=(255, 255, 255))
    # flood water
    for i, wy in enumerate([y + h - 34, y + h - 22, y + h - 10]):
        d.arc([x - 10, wy - 8, x + w + 10, wy + 8], 0, 180,
              fill=(30, 90, 160), width=4)
    d.rectangle([x, y + h - 4, x + w, y + h], fill=(30, 90, 160))
    # rooftop poking out of the water
    d.polygon([(x + 150, y + h - 30), (x + 185, y + h - 52), (x + 220, y + h - 30)],
              fill=(150, 60, 50))


def draw_wheat(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 228, 190))
    for sx in (x + w // 2 - 46, x + w // 2, x + w // 2 + 46):
        d.line([(sx, y + h - 24), (sx, y + 26)], fill=(150, 110, 30), width=4)
        for i in range(5):
            gy = y + 28 + i * 12
            d.ellipse([sx - 12, gy - 5, sx - 2, gy + 5], fill=GOLD)
            d.ellipse([sx + 2, gy - 5, sx + 12, gy + 5], fill=(190, 140, 30))
        d.ellipse([sx - 5, y + 16, sx + 5, y + 30], fill=GOLD)
    d.text((x + w // 2, y + h - 10), "$2.8 BN NEEDED",
           font=font(SANS_B, 11), fill=INK, anchor="mm")


MAPLE = [(50, 2), (58, 18), (74, 8), (70, 26), (88, 20), (78, 38), (96, 38),
         (80, 52), (90, 66), (68, 62), (66, 82), (58, 68), (50, 84),
         (42, 68), (34, 82), (32, 62), (10, 66), (20, 52), (4, 38),
         (22, 38), (12, 20), (30, 26), (26, 8), (42, 18)]


def draw_canada(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 240, 245))
    s = min(w, h - 22) / 100.0
    ox, oy = x + (w - 100 * s) / 2, y + 4
    pts = [(ox + px * s, oy + py * s) for px, py in MAPLE]
    d.polygon(pts, fill=(210, 30, 40))
    d.line([(ox + 50 * s, oy + 84 * s), (ox + 50 * s, oy + 96 * s)],
           fill=(120, 60, 20), width=3)
    d.text((x + w // 2, y + h - 10), "TARGET MISSED",
           font=font(SANS_B, 11), fill=INK, anchor="mm")


# ---- page ----
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# masthead
d.rectangle([0, 0, W, 10], fill=INK)
f_mast = font(SERIF_B, 54)
d.text((W // 2, 62), "THE WORLD IN ONE DAY", font=f_mast, fill=INK, anchor="mm")
f_date = font(SANS_B, 21)
d.text((W // 2, 104), "FRIDAY, 4 DECEMBER 2026", font=f_date, fill=RED, anchor="mm")
f_tag = font(SANS, 13)
d.text((W // 2, 128), "One day  •  One page  •  The world's news",
       font=f_tag, fill=GREY, anchor="mm")
rule(d, 142, 4)

# ---- lead story: Nvidia / Senate ----
y = 158
y = kicker(d, 28, y, "Washington — Technology")
y = headline(d, 28, y, "NVIDIA CHIEF ADMITS CHIPS WERE SMUGGLED TO CHINA",
             33, W - 56)
y += 6
# summary left, illustration right
tx, tw = 28, 470
ty = para(d, tx, y, "Jensen Huang told the US Senate that computers carrying "
         "Nvidia's AI chips were smuggled into China — reversing his own "
         "denials. His own top lawyer's testimony contradicted him.",
         font(SANS, 16), tw)
para(d, tx, ty + 4, "Senators pressed him on his ties to a suspected Chinese "
     "spy at the centre of the smuggling case.",
     font(SANS, 14), tw, fill=GREY)
draw_chip(d, 520, y - 4, 252, 190)
rule(d, 452, 2)

# ---- row 2: Kyiv + India ----
y = 468
col_w = (W - 56 - 24) // 2
# Kyiv (left)
x = 28
yy = kicker(d, x, y, "Kyiv — War")
yy = headline(d, x, yy, "Russian strike hits Kyiv mall — four killed", 21, col_w)
draw_mall(d, x, yy + 4, col_w, 124)
yy2 = para(d, x, yy + 134, "A missile hit the roof of the Oasis mall in Obolon "
          "on a third day of deadly attacks; dozens were hurt.",
          font(SANS, 14), col_w)
# India (right)
x = 28 + col_w + 24
yy = kicker(d, x, y, "New Delhi — Politics")
yy = headline(d, x, yy, "India votes in women's quota and a bigger parliament",
              21, col_w)
draw_parliament(d, x, yy + 4, col_w, 124)
para(d, x, yy + 134, "Rajya Sabha passes the bills 177–65: 33% of seats for "
     "women, Lok Sabha to grow from 543 to 850.",
     font(SANS, 14), col_w)
rule(d, 714, 2)

# ---- row 3: Nepal, Horn of Africa, Canada ----
y = 730
col3 = (W - 56 - 48) // 3
# Nepal
x = 28
yy = kicker(d, x, y, "Nepal — Disaster")
yy = headline(d, x, yy, "Nepal declares 3,915 flood missing dead", 18, col3)
draw_flood(d, x, yy + 4, col3, 96)
para(d, x, yy + 108, "The August glacier-flood toll rises to 5,366, letting "
     "families claim death certificates.", font(SANS, 13), col3)
# Horn of Africa
x = 28 + col3 + 24
yy = kicker(d, x, y, "United Nations — Hunger")
yy = headline(d, x, yy, "UN: famine warning as $2.8bn aid gap grows", 18, col3)
draw_wheat(d, x, yy + 4, col3, 96)
para(d, x, yy + 108, "Guterres urges donors to act now for Sudan, South Sudan "
     "and Somalia: “Every delay is deadly.”", font(SANS, 13), col3)
# Canada
x = 28 + 2 * (col3 + 24)
yy = kicker(d, x, y, "Canada — Climate")
yy = headline(d, x, yy, "Canada admits it will miss its 2030 climate goal",
              18, col3)
draw_canada(d, x, yy + 4, col3, 96)
para(d, x, yy + 108, "Carney shifts to an investment-led plan; emissions are "
     "on track for a 25% cut, not 40–45%.", font(SANS, 13), col3)

# footer
rule(d, 982, 2)
d.text((W // 2, 998), "Sources: Associated Press • Reuters • UN News • US Senate",
       font=font(SANS, 12), fill=GREY, anchor="mm")

img.save("entry.png", optimize=True)
print("saved entry.png", img.size)
