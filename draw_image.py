#!/usr/bin/env python3
"""Draw the front page for Friday 4 December 2026 — quality pass (v2).

Original work drawn in this session with Pillow: flat vector-style panels
and icons, no copied images. 30 stories, every one verified from the
reporting named beside it (AP, Reuters, Yonhap, CoinGlass, BLS, WMO,
UN News, FIBA, PTI and the institutions named), all from the 4 December
2026 news cycle (events of 3-4 December as carried that morning).
All six continents are covered; no story is invented.

v2 changes (text and layout positions UNCHANGED — only the rendering):
- 2x supersampling: the page is drawn at 2048x2048 and downscaled to
  1024x1024 with LANCZOS, so text and shapes are smooth.
- Richer lead illustrations (mall scene, chip) with gradients, shading
  and more elements; brief icons redrawn with more detail and cleaner
  shapes; stronger seeded paper grain + a subtle vignette.
- Deterministic: fixed RNG seed, no clock, no network. Two runs produce
  byte-identical output.

Output: entry.png, 1024x1024, under the 1 MiB / 1024x1024 gate.
"""
from PIL import Image, ImageDraw, ImageFont
import math
import random
import os

SS = 2                      # supersampling factor
W, H = 1024, 1024
W2, H2 = W * SS, H * SS
PAPER = (253, 246, 233)     # cream newsprint
INK = (26, 26, 26)
RED = (163, 22, 33)
NAVY = (31, 58, 95)
GREY = (90, 90, 90)
SKY = (178, 214, 235)
GOLD = (212, 160, 44)
PANEL = (240, 232, 210)

FD = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = FD + "DejaVuSerif-Bold.ttf"
SERIF = FD + "DejaVuSerif.ttf"
SANS_B = FD + "DejaVuSans-Bold.ttf"
SANS = FD + "DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size * SS)


def wrap(draw, text, fnt, width):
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
    leading = leading or int(fnt.size * 1.28)
    lines = wrap(draw, text, fnt, width)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y, len(lines)


def kicker(draw, x, y, text, size=13):
    f = font(SANS_B, size)
    draw.text((x, y), text.upper(), font=f, fill=RED)
    return y + (size + 6) * SS


def rule(draw, y, weight=2, x0=28, x1=None):
    draw.line([(x0 * SS, y * SS), ((x1 or (W - 28)) * SS, y * SS)],
              fill=INK, width=weight * SS)


def vgrad(d, x, y, w, h, top, bottom, steps=24):
    """Vertical gradient banded into `steps` horizontal strips."""
    for i in range(steps):
        t = i / (steps - 1)
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        y0 = y + i * h // steps
        y1 = y + (i + 1) * h // steps
        d.rectangle([x, y0, x + w, y1], fill=col)


# ---------------------------------------------------------------- stories
# (kicker, headline, summary, source, icon, continent)
# TEXT IS FINAL — do not change any headline, summary, source or order.
LEADS = [
    ("KYIV — WAR",
     "Russian strike hits Kyiv mall — five killed",
     "The Oasis mall in Obolon was hit before 9am, with no air-raid warning "
     "sounded. It was the third day of strikes; Wednesday's attacks killed 24 "
     "and damaged the German embassy.",
     "AP", "mall", "Europe"),
    ("WASHINGTON — TECHNOLOGY",
     "Nvidia chief admits chips were smuggled to China",
     "Jensen Huang told the Senate under oath, reversing his own denials. "
     "Senators pressed him on his affair with alleged spy Alice Huang and "
     "Trump's role in his return as chief executive.",
     "Reuters", "chip", "N. America"),
]

BRIEFS = [
    ("HORMUZ — SECURITY",
     "Iran claims tanker hit a mine — no ship named",
     "Fifth claim in a week; US calls it false, CENTCOM says routes clear.",
     "Reuters", "ship", "Asia"),
    ("BEIJING — DIPLOMACY",
     "Kim ends first state visit to China in 44 years",
     "Summit with Xi, tea at Zhongnanhai, Tianjin tour; home by train.",
     "Yonhap", "flags", "Asia"),
    ("MARKETS — CRYPTO",
     "Bitcoin crashes to $52,000",
     "$2.8bn liquidated, 327,000 traders out; NSA warning blamed.",
     "CoinGlass", "coin", "N. America"),
    ("ROME — LABOUR",
     "Italy stops for a general strike",
     "Rail out 21:00 Thu–21:00 Fri; flights in protected windows.",
     "Italy Ministry", "train", "Europe"),
    ("WASHINGTON — ECONOMY",
     "US jobs report lands today",
     "Economists expect ~90,000 jobs, jobless 4.1%; ADP counted +76,000.",
     "BLS", "chart", "N. America"),
    ("NEW DELHI — POLITICS",
     "India backs women's quota, bigger House",
     "177–65: 33% of seats for women; Lok Sabha 543–850.",
     "Rajya Sabha", "ballot", "Asia"),
    ("KATHMANDU — DISASTER",
     "Nepal declares 3,915 flood missing dead",
     "August glacier-flood toll hits 5,366; families can claim certificates.",
     "NDRRMA", "flood", "Asia"),
    ("GENEVA — CLIMATE",
     "Strongest El Nino on record to last into 2027",
     "WMO: near-100% chance to March 2027; heat, flood, drought risk.",
     "WMO", "sun", "Global"),
    ("UNITED NATIONS — HUNGER",
     "Famine signs flashing red in the Horn",
     "$2.8bn gap; donors urged for Sudan, S. Sudan, Somalia.",
     "UN News", "wheat", "Africa"),
    ("OTTAWA — CLIMATE",
     "Canada admits it will miss 2030 climate goal",
     "On track for 25% cut, not 40–45%; Carney shifts to investment plan.",
     "SCMP", "maple", "N. America"),
    ("WASHINGTON — DIPLOMACY",
     "Witkoff, Kushner push Ukraine peace talks",
     "Rubio warns war may spread; Moscow 'not serious'.",
     "Reuters", "bubble", "N. America"),
    ("MOSCOW — DIPLOMACY",
     "Russia warns US after reporter detained",
     "Akinchenko held; Moscow demands release, apology.",
     "Reuters", "mic", "Europe"),
    ("GENEVA — SPORT",
     "Gukesh draws Game 8; Sindarov leads 5–3",
     "World chess title race, six games left: 'I shouldn't be wasting games.'",
     "PTI", "chess", "Europe"),
    ("CARACAS — POLITICS",
     "Gonzalez returns from exile after two years",
     "Due to appear with Machado in Guanare on 5 December.",
     "SCMP", "plane", "S. America"),
    ("BRASILIA — DIPLOMACY",
     "Brazil and Venezuela open talks on $2bn debt",
     "BNDES loans, energy and oil on the table; trade deal restarted.",
     "Rio Times", "doc", "S. America"),
    ("BRASILIA — POLITICS",
     "Lula bars organised crime from contracts",
     "Public Security Ministry created; Senate passed the bill.",
     "Brazil Senate", "gavel", "S. America"),
    ("AUCKLAND — SPORT",
     "Oceania Cup semis set for Friday",
     "Australia v Fiji, New Zealand v Samoa; Samoa beat Guam 128–91.",
     "FIBA", "ball", "Oceania"),
    ("SYDNEY — MARKETS",
     "Australian shares eye best week in months",
     "ASX 200 at 9,147; RBA expected to hold its rate at 4.85%.",
     "Straits Times", "chartup", "Oceania"),
    ("WELLINGTON — POLITICS",
     "New Zealand coalition talks stall",
     "Luxon 'gone to ground'; 48% of voters would back a second election.",
     "Stuff", "parliament", "Oceania"),
    ("OSLO — POLITICS",
     "Norway ousts Nobel chief — first in 125 years",
     "Parliament rejects Frydnes's new term; Trump calls prize 'political'.",
     "SCMP", "medal", "Europe"),
    ("BRUSSELS — TECH",
     "EU accuses Meta over scam ads",
     "Says the platform failed to protect users from fraudulent adverts.",
     "EU", "shield", "Europe"),
    ("VATICAN — SOCIETY",
     "Vatican panel: Church 'gaslighted' victims",
     "Report criticises how abuse cases were handled.",
     "SCMP", "cross", "Europe"),
    ("ABU DHABI — DIPLOMACY",
     "UAE quits the Sudan Quad",
     "Wants immediate unconditional ceasefire; role now humanitarian only.",
     "UAE", "flag", "Africa"),
    ("RIYADH — CONFLICT",
     "Four Syrian officers killed at Saudi naval base",
     "Incl. navy chief al-Saud; Houthis claim a strike on a Saudi camp.",
     "Gulf News", "anchor", "Asia"),
    ("ADDIS ABABA — POLITICS",
     "Ethiopia votes in a presidential system",
     "Abiy to be sworn in as president on 9 April 2027.",
     "Ethiopia Parliament", "ballot", "Africa"),
    ("ABUJA — ECONOMY",
     "Nigeria passes budget with election funds",
     "66.46 trillion naira; 150.9bn set aside for the 2027 vote.",
     "Nigeria Senate", "notes", "Africa"),
    ("MEXICO CITY — CRIME",
     "Mexico arrests 13 officials in cartel sweep",
     "Four mayors, two police chiefs held in Operation Enjambre.",
     "Mexico AG", "badge", "N. America"),
    ("GREENBELT — JUSTICE",
     "Prosecutors seek 5 years for Bolton",
     "Ex-Trump adviser, classified documents; sentencing is today.",
     "US Justice", "scales", "N. America"),
]

CONTINENTS = ["Europe", "Asia", "Africa", "N. America", "S. America", "Oceania"]

# ---------------------------------------------------------------- icons
# Every icon draws inside [x, y, x+s, y+s]. Offsets are written in 1x
# units and multiplied by u = s/28, so the same code renders at any
# supersampling factor. Line widths scale the same way.
def _panel(d, x, y, s, fill):
    u = s / 28.0
    d.rectangle([x, y, x + s, y + s], fill=fill,
                outline=(200, 190, 160), width=max(1, round(u)))


def icon_ship(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (200, 220, 235))
    # hull, two-tone with a waterline stripe
    d.polygon([(x + 3 * u, y + 18 * u), (x + 25 * u, y + 18 * u),
               (x + 21 * u, y + 24 * u), (x + 7 * u, y + 24 * u)],
              fill=(52, 52, 52))
    d.polygon([(x + 3 * u, y + 18 * u), (x + 25 * u, y + 18 * u),
               (x + 24 * u, y + 20 * u), (x + 4 * u, y + 20 * u)],
              fill=(163, 22, 33))
    # deck containers
    d.rectangle([x + 7 * u, y + 12 * u, x + 12 * u, y + 18 * u], fill=(31, 58, 95))
    d.rectangle([x + 13 * u, y + 14 * u, x + 18 * u, y + 18 * u], fill=(212, 160, 44))
    # funnel + mast + flag
    d.rectangle([x + 19 * u, y + 8 * u, x + 22 * u, y + 14 * u], fill=(120, 60, 50))
    d.line([(x + 14 * u, y + 4 * u), (x + 14 * u, y + 14 * u)], fill=INK,
           width=max(1, round(u)))
    d.polygon([(x + 14 * u, y + 4 * u), (x + 20 * u, y + 6 * u),
               (x + 14 * u, y + 8 * u)], fill=(163, 22, 33))
    # waves
    for wy in (y + 25 * u,):
        d.arc([x + 2 * u, wy - 2 * u, x + 10 * u, wy + 2 * u], 0, 180,
              fill=(30, 90, 160), width=max(1, round(u)))
        d.arc([x + 12 * u, wy - 2 * u, x + 20 * u, wy + 2 * u], 0, 180,
              fill=(30, 90, 160), width=max(1, round(u)))


def icon_flags(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (235, 240, 245))
    for px, col in ((6, (210, 30, 40)), (20, (31, 58, 95))):
        d.line([(x + px * u, y + 3 * u), (x + px * u, y + 25 * u)], fill=INK,
               width=max(1, round(u)))
        d.ellipse([x + (px - 1) * u, y + 2 * u, x + (px + 1) * u, y + 4 * u],
                  fill=GOLD)
        # wavy flag: three segments
        d.polygon([(x + px * u, y + 4 * u), (x + (px + 9) * u, y + 5 * u),
                   (x + (px + 9) * u, y + 10 * u), (x + px * u, y + 9 * u)],
                  fill=col)
        d.line([(x + px * u, y + 7 * u), (x + (px + 9) * u, y + 8 * u)],
               fill=(255, 255, 255), width=max(1, round(0.5 * u)))


def icon_coin(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (250, 235, 200))
    # beveled edge: outer ring, inner face
    d.ellipse([x + 3 * u, y + 3 * u, x + 25 * u, y + 25 * u], fill=(150, 110, 30))
    d.ellipse([x + 4 * u, y + 4 * u, x + 24 * u, y + 24 * u], fill=GOLD)
    d.ellipse([x + 6 * u, y + 6 * u, x + 22 * u, y + 22 * u],
              outline=(190, 140, 40), width=max(1, round(u)))
    d.text((x + 14 * u, y + 13 * u), "B", font=font(SANS_B, 15),
           fill=(120, 80, 10), anchor="mm")
    # red down arrow (crash) bottom-right
    d.line([(x + 19 * u, y + 20 * u), (x + 25 * u, y + 25 * u)], fill=(163, 22, 33),
           width=max(1, round(2 * u)))
    d.polygon([(x + 25 * u, y + 25 * u), (x + 20 * u, y + 25 * u),
               (x + 25 * u, y + 20 * u)], fill=(163, 22, 33))


def icon_train(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (225, 232, 240))
    # body with rounded top, three windows, headlight, tracks
    d.rounded_rectangle([x + 4 * u, y + 4 * u, x + 24 * u, y + 22 * u], radius=3 * u,
                        fill=(31, 58, 95))
    for i in range(3):
        wx = x + (7 + i * 6) * u
        d.rectangle([wx, y + 8 * u, wx + 4 * u, y + 13 * u], fill=SKY)
    d.ellipse([x + 12 * u, y + 17 * u, x + 16 * u, y + 21 * u], fill=(255, 220, 80))
    d.line([(x + 5 * u, y + 24 * u), (x + 23 * u, y + 24 * u)], fill=INK,
           width=max(1, round(u)))
    d.line([(x + 8 * u, y + 26 * u), (x + 20 * u, y + 26 * u)], fill=INK,
           width=max(1, round(u)))


def icon_chart(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (232, 240, 228))
    for i, h in enumerate([6, 11, 8, 14, 17]):
        bx = x + (4 + i * 4.6) * u
        d.rectangle([bx, y + (24 - h) * u, bx + 3.4 * u, y + 24 * u],
                    fill=NAVY if i % 2 == 0 else (70, 110, 160))
    # trend line over the bars
    pts = [(x + 5 * u, y + 17 * u), (x + 10 * u, y + 12 * u),
           (x + 14 * u, y + 15 * u), (x + 19 * u, y + 9 * u),
           (x + 24 * u, y + 6 * u)]
    d.line(pts, fill=(163, 22, 33), width=max(1, round(u)))
    d.line([(x + 4 * u, y + 25 * u), (x + 24 * u, y + 25 * u)], fill=INK,
           width=max(1, round(u)))


def icon_chartup(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (232, 240, 228))
    for gx in (9, 14, 19, 24):
        for gy in (8, 13, 18, 23):
            d.point((x + gx * u, y + gy * u), fill=(190, 200, 190))
    pts = [(x + 4 * u, y + 20 * u), (x + 10 * u, y + 15 * u),
           (x + 16 * u, y + 18 * u), (x + 21 * u, y + 10 * u),
           (x + 24 * u, y + 6 * u)]
    d.line(pts, fill=(20, 120, 60), width=max(1, round(2 * u)))
    d.polygon([(x + 24 * u, y + 6 * u), (x + 19 * u, y + 6 * u),
               (x + 24 * u, y + 11 * u)], fill=(20, 120, 60))


def icon_ballot(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (238, 232, 220))
    # ballot box with lid and slot
    d.rectangle([x + 5 * u, y + 11 * u, x + 23 * u, y + 24 * u],
                fill=(196, 178, 140))
    d.rectangle([x + 4 * u, y + 8 * u, x + 24 * u, y + 12 * u],
                fill=(160, 140, 100))
    d.rectangle([x + 11 * u, y + 9 * u, x + 17 * u, y + 11 * u], fill=(60, 50, 40))
    # folded ballot paper sticking out of the slot
    d.polygon([(x + 12 * u, y + 9 * u), (x + 16 * u, y + 9 * u),
               (x + 15 * u, y + 4 * u), (x + 13 * u, y + 4 * u)],
              fill=(255, 255, 255), outline=INK)
    # green check on the box front
    d.line([(x + 9 * u, y + 18 * u), (x + 12 * u, y + 21 * u),
            (x + 19 * u, y + 14 * u)], fill=(20, 120, 60),
           width=max(1, round(2 * u)))


def icon_flood(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, SKY)
    # two snow-capped peaks
    d.polygon([(x + 1 * u, y + 18 * u), (x + 10 * u, y + 6 * u),
               (x + 19 * u, y + 18 * u)], fill=(90, 110, 130))
    d.polygon([(x + 7 * u, y + 10 * u), (x + 10 * u, y + 6 * u),
               (x + 13 * u, y + 10 * u)], fill=(255, 255, 255))
    d.polygon([(x + 12 * u, y + 18 * u), (x + 21 * u, y + 9 * u),
               (x + 27 * u, y + 18 * u)], fill=(70, 90, 110))
    d.polygon([(x + 18 * u, y + 12 * u), (x + 21 * u, y + 9 * u),
               (x + 24 * u, y + 12 * u)], fill=(255, 255, 255))
    # rain drops + two wave arcs
    for rx in (6, 14, 22):
        d.line([(x + rx * u, y + 3 * u), (x + (rx - 1) * u, y + 6 * u)],
               fill=(30, 90, 160), width=max(1, round(u)))
    for wy in (y + 22 * u, y + 25 * u):
        d.arc([x + 1 * u, wy - 3 * u, x + 13 * u, wy + 3 * u], 0, 180,
              fill=(30, 90, 160), width=max(1, round(u)))
        d.arc([x + 14 * u, wy - 3 * u, x + 26 * u, wy + 3 * u], 0, 180,
              fill=(30, 90, 160), width=max(1, round(u)))


def icon_sun(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (255, 244, 200))
    cx, cy = x + 14 * u, y + 14 * u
    for i in range(12):
        a = math.radians(i * 30)
        r1, r2 = (9, 13) if i % 2 == 0 else (10, 12)
        x1, y1 = cx + r1 * u * math.cos(a), cy + r1 * u * math.sin(a)
        x2, y2 = cx + r2 * u * math.cos(a), cy + r2 * u * math.sin(a)
        d.line([(x1, y1), (x2, y2)], fill=GOLD, width=max(1, round(u)))
    d.ellipse([cx - 7 * u, cy - 7 * u, cx + 7 * u, cy + 7 * u],
              fill=(255, 180, 40), outline=(220, 140, 20),
              width=max(1, round(u)))
    d.ellipse([cx - 4 * u, cy - 4 * u, cx + 4 * u, cy + 4 * u],
              fill=(255, 210, 90))


def icon_wheat(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (240, 228, 190))
    sx = x + 14 * u
    # stalk with two leaves
    d.line([(sx, y + 25 * u), (sx, y + 5 * u)], fill=(150, 110, 30),
           width=max(1, round(u)))
    d.arc([sx - 8 * u, y + 18 * u, sx, y + 24 * u], 90, 180,
          fill=(120, 140, 40), width=max(1, round(u)))
    d.arc([sx, y + 18 * u, sx + 8 * u, y + 24 * u], 0, 90,
          fill=(120, 140, 40), width=max(1, round(u)))
    # five grain pairs, alternating gold tones
    for i in range(5):
        gy = y + (6 + i * 3.6) * u
        d.ellipse([sx - 5.5 * u, gy - 1.8 * u, sx - 1 * u, gy + 1.8 * u],
                  fill=GOLD)
        d.ellipse([sx + 1 * u, gy - 1.8 * u, sx + 5.5 * u, gy + 1.8 * u],
                  fill=(190, 140, 30))


def icon_maple(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (235, 240, 245))
    # smoother maple leaf: rounded lobes approximated with more points,
    # plus a centre vein and a curved stem.
    pts = [(0.50, 0.06), (0.55, 0.14), (0.60, 0.13), (0.62, 0.20),
           (0.70, 0.16), (0.70, 0.24), (0.78, 0.24), (0.72, 0.32),
           (0.80, 0.34), (0.70, 0.42), (0.74, 0.50), (0.62, 0.48),
           (0.60, 0.58), (0.55, 0.54), (0.53, 0.66), (0.50, 0.60),
           (0.47, 0.66), (0.45, 0.54), (0.40, 0.58), (0.38, 0.48),
           (0.26, 0.50), (0.30, 0.42), (0.20, 0.34), (0.28, 0.32),
           (0.22, 0.24), (0.30, 0.24), (0.30, 0.16), (0.38, 0.20),
           (0.40, 0.13), (0.45, 0.14)]
    d.polygon([(x + px * s, y + py * s) for px, py in pts], fill=(210, 30, 40))
    d.line([(x + 0.50 * s, y + 0.60 * s), (x + 0.50 * s, y + 0.72 * s)],
           fill=(170, 40, 40), width=max(1, round(u)))
    d.arc([x + 0.38 * s, y + 0.66 * s, x + 0.62 * s, y + 0.92 * s], 0, 180,
          fill=(120, 60, 20), width=max(1, round(u)))


def icon_bubble(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (232, 236, 242))
    # main bubble + small echo bubble
    d.rounded_rectangle([x + 4 * u, y + 4 * u, x + 24 * u, y + 18 * u],
                        radius=4 * u, fill=(255, 255, 255), outline=NAVY,
                        width=max(1, round(u)))
    d.polygon([(x + 8 * u, y + 18 * u), (x + 11 * u, y + 23 * u),
               (x + 14 * u, y + 18 * u)], fill=(255, 255, 255), outline=NAVY)
    for cx in (x + 9 * u, x + 14 * u, x + 19 * u):
        d.ellipse([cx - 1.2 * u, y + 10 * u, cx + 1.2 * u, y + 12 * u], fill=NAVY)
    d.ellipse([x + 20 * u, y + 21 * u, x + 24 * u, y + 25 * u],
              outline=NAVY, width=max(1, round(u)))


def icon_mic(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (238, 232, 228))
    # mic head with grille lines, cradle, stand + base
    d.rounded_rectangle([x + 9 * u, y + 3 * u, x + 19 * u, y + 15 * u],
                        radius=4 * u, fill=(70, 70, 70))
    for gy in (7, 10, 13):
        d.line([(x + 10 * u, y + gy * u), (x + 18 * u, y + gy * u)],
               fill=(160, 160, 160), width=max(1, round(u)))
    d.arc([x + 6 * u, y + 10 * u, x + 22 * u, y + 24 * u], 0, 180, fill=INK,
          width=max(1, round(u)))
    d.line([(x + 14 * u, y + 22 * u), (x + 14 * u, y + 25 * u)], fill=INK,
           width=max(1, round(u)))
    d.line([(x + 9 * u, y + 25 * u), (x + 19 * u, y + 25 * u)], fill=INK,
           width=max(1, round(u)))


def icon_chess(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (240, 235, 220))
    cell = (s - 8 * u) / 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                d.rectangle([x + 4 * u + c * cell, y + 4 * u + r * cell,
                             x + 4 * u + (c + 1) * cell,
                             y + 4 * u + (r + 1) * cell], fill=INK)
    # white king on a dark square, black pawn on a light one
    kx, ky = x + 4 * u + 1.5 * cell, y + 4 * u + 1.5 * cell
    d.ellipse([kx - 2.6 * u, ky - 2.6 * u, kx + 2.6 * u, ky + 2.6 * u],
              fill=(255, 255, 255), outline=(120, 100, 60),
              width=max(1, round(u)))
    d.line([(kx, ky - 4 * u), (kx, ky - 1 * u)], fill=(120, 100, 60),
           width=max(1, round(u)))
    px, py = x + 4 * u + 2.5 * cell, y + 4 * u + 2.5 * cell
    d.ellipse([px - 2.2 * u, py - 2.2 * u, px + 2.2 * u, py + 2.2 * u],
              fill=(30, 30, 30))


def icon_plane(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, SKY)
    # contrail
    d.line([(x + 3 * u, y + 20 * u), (x + 12 * u, y + 16 * u)],
           fill=(255, 255, 255), width=max(1, round(u)))
    # fuselage, nose right, tail fin, wing, windows
    d.polygon([(x + 4 * u, y + 13 * u), (x + 22 * u, y + 9 * u),
               (x + 25 * u, y + 12 * u), (x + 22 * u, y + 15 * u),
               (x + 4 * u, y + 15 * u)], fill=(255, 255, 255))
    d.polygon([(x + 6 * u, y + 13 * u), (x + 8 * u, y + 6 * u),
               (x + 11 * u, y + 13 * u)], fill=(200, 200, 200))
    d.polygon([(x + 12 * u, y + 13 * u), (x + 17 * u, y + 19 * u),
               (x + 19 * u, y + 14 * u)], fill=(220, 220, 220))
    for wx in (13, 16, 19):
        d.ellipse([x + wx * u, y + 11 * u, x + (wx + 1.4) * u, y + 12.4 * u],
                  fill=NAVY)


def icon_doc(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (240, 240, 235))
    # page with folded corner, text lines, red seal
    d.polygon([(x + 7 * u, y + 4 * u), (x + 19 * u, y + 4 * u),
               (x + 22 * u, y + 7 * u), (x + 22 * u, y + 24 * u),
               (x + 7 * u, y + 24 * u)], fill=(255, 255, 255), outline=INK)
    d.polygon([(x + 19 * u, y + 4 * u), (x + 22 * u, y + 7 * u),
               (x + 19 * u, y + 7 * u)], fill=(210, 210, 200))
    for ly in (10, 14, 18):
        d.line([(x + 10 * u, y + ly * u), (x + 19 * u, y + ly * u)],
               fill=GREY, width=max(1, round(u)))
    d.ellipse([x + 15 * u, y + 19 * u, x + 20 * u, y + 24 * u],
              outline=(163, 22, 33), width=max(1, round(u)))
    d.text((x + 17.5 * u, y + 21.5 * u), "$", font=font(SANS_B, 8),
           fill=(20, 120, 60), anchor="mm")


def icon_gavel(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (238, 232, 220))
    # sound block + gavel head with bands + handle with grip
    d.ellipse([x + 5 * u, y + 20 * u, x + 23 * u, y + 24 * u],
              fill=(100, 65, 35))
    d.ellipse([x + 7 * u, y + 19 * u, x + 21 * u, y + 22 * u],
              fill=(140, 95, 50))
    d.rounded_rectangle([x + 4 * u, y + 5 * u, x + 15 * u, y + 11 * u],
                        radius=2 * u, fill=(120, 80, 40))
    d.line([(x + 7 * u, y + 5 * u), (x + 7 * u, y + 11 * u)],
           fill=(90, 55, 25), width=max(1, round(u)))
    d.line([(x + 12 * u, y + 5 * u), (x + 12 * u, y + 11 * u)],
           fill=(90, 55, 25), width=max(1, round(u)))
    d.polygon([(x + 13 * u, y + 10 * u), (x + 22 * u, y + 20 * u),
               (x + 20 * u, y + 22 * u), (x + 11 * u, y + 12 * u)],
              fill=(150, 110, 60))


def icon_ball(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (250, 235, 210))
    cx, cy, r = x + 14 * u, y + 14 * u, 10 * u
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(230, 120, 40))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(150, 70, 20),
              width=max(1, round(u)))
    d.line([(cx - r, cy), (cx + r, cy)], fill=(150, 70, 20),
           width=max(1, round(u)))
    d.line([(cx, cy - r), (cx, cy + r)], fill=(150, 70, 20),
           width=max(1, round(u)))
    d.arc([cx - r, cy - r, cx + r, cy + r], 200, 340,
          fill=(150, 70, 20), width=max(1, round(u)))
    d.arc([cx - r, cy - r, cx + r, cy + r], 20, 160,
          fill=(150, 70, 20), width=max(1, round(u)))
    d.ellipse([cx - 6 * u, cy - 7 * u, cx - 1 * u, cy - 2 * u],
              fill=(245, 170, 100))


def icon_parliament(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (232, 222, 200))
    # steps, colonnade, pediment, dome, flag
    for i, wy in enumerate((22, 24)):
        d.rectangle([x + (5 + i) * u, y + wy * u, x + (23 - i) * u,
                     y + (wy + 2) * u], fill=(180, 160, 120))
    d.rectangle([x + 5 * u, y + 13 * u, x + 23 * u, y + 22 * u],
                fill=(196, 178, 140))
    for i in range(4):
        cx = x + (8 + i * 4) * u
        d.rectangle([cx, y + 14 * u, cx + 2 * u, y + 21 * u],
                    fill=(240, 232, 214))
    d.polygon([(x + 4 * u, y + 13 * u), (x + 14 * u, y + 7 * u),
               (x + 24 * u, y + 13 * u)], fill=(170, 60, 50))
    d.pieslice([x + 10 * u, y + 1 * u, x + 18 * u, y + 8 * u], 180, 360,
               fill=(150, 60, 50))
    d.line([(x + 14 * u, y + 1 * u), (x + 14 * u, y - 1 * u)], fill=INK,
           width=max(1, round(u)))


def icon_medal(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (245, 240, 220))
    # V ribbon, two tones + medal with star and "1"
    d.polygon([(x + 7 * u, y + 3 * u), (x + 11 * u, y + 3 * u),
               (x + 14 * u, y + 11 * u), (x + 12 * u, y + 13 * u)],
              fill=(163, 22, 33))
    d.polygon([(x + 17 * u, y + 3 * u), (x + 21 * u, y + 3 * u),
               (x + 16 * u, y + 13 * u), (x + 14 * u, y + 11 * u)],
              fill=(120, 20, 30))
    d.ellipse([x + 7 * u, y + 11 * u, x + 21 * u, y + 25 * u], fill=GOLD,
              outline=(150, 110, 30), width=max(1, round(u)))
    d.ellipse([x + 9.5 * u, y + 13.5 * u, x + 18.5 * u, y + 22.5 * u],
              outline=(190, 140, 40), width=max(1, round(u)))
    d.text((x + 14 * u, y + 18 * u), "1", font=font(SANS_B, 9), fill=INK,
           anchor="mm")


def icon_shield(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (232, 236, 242))
    pts = [(14, 3), (23, 7), (23, 15), (14, 25), (5, 15), (5, 7)]
    d.polygon([(x + px * u, y + py * u) for px, py in pts], fill=NAVY)
    pts2 = [(14, 5), (21, 8), (21, 14.5), (14, 23), (7, 14.5), (7, 8)]
    d.polygon([(x + px * u, y + py * u) for px, py in pts2],
              outline=(255, 255, 255), width=max(1, round(u)))
    d.line([(x + 10 * u, y + 14 * u), (x + 13 * u, y + 17 * u),
            (x + 19 * u, y + 10 * u)], fill=(255, 255, 255),
           width=max(1, round(2 * u)))


def icon_cross(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (240, 236, 228))
    # halo, cross with shading, stepped base
    d.ellipse([x + 10 * u, y + 2 * u, x + 18 * u, y + 7 * u],
              outline=GOLD, width=max(1, round(u)))
    d.rectangle([x + 12 * u, y + 5 * u, x + 16 * u, y + 20 * u],
                fill=(150, 60, 50))
    d.rectangle([x + 12 * u, y + 5 * u, x + 14 * u, y + 20 * u],
                fill=(180, 90, 80))
    d.rectangle([x + 6 * u, y + 9 * u, x + 22 * u, y + 13 * u],
                fill=(150, 60, 50))
    d.rectangle([x + 6 * u, y + 9 * u, x + 22 * u, y + 11 * u],
                fill=(180, 90, 80))
    d.rectangle([x + 5 * u, y + 21 * u, x + 23 * u, y + 24 * u],
                fill=(120, 100, 70))
    d.rectangle([x + 8 * u, y + 20 * u, x + 20 * u, y + 21 * u],
                fill=(140, 120, 85))


def icon_flag(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (235, 240, 245))
    # UAE flag on a pole with finial; slight wave shading on the bands
    d.line([(x + 5 * u, y + 3 * u), (x + 5 * u, y + 25 * u)], fill=INK,
           width=max(1, round(u)))
    d.ellipse([x + 4 * u, y + 2 * u, x + 6 * u, y + 4 * u], fill=GOLD)
    d.rectangle([x + 5 * u, y + 5 * u, x + 24 * u, y + 10 * u], fill=(0, 122, 61))
    d.rectangle([x + 5 * u, y + 10 * u, x + 24 * u, y + 15 * u],
                fill=(255, 255, 255))
    d.rectangle([x + 5 * u, y + 15 * u, x + 24 * u, y + 20 * u], fill=INK)
    d.rectangle([x + 5 * u, y + 5 * u, x + 10 * u, y + 20 * u],
                fill=(200, 16, 46))
    d.rectangle([x + 10 * u, y + 10 * u, x + 24 * u, y + 12 * u],
                fill=(235, 235, 235))


def icon_anchor(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (225, 232, 240))
    # ring, stock, shank, arms, flukes, rope curve
    d.ellipse([x + 11 * u, y + 3 * u, x + 17 * u, y + 9 * u], outline=NAVY,
              width=max(1, round(u)))
    d.line([(x + 14 * u, y + 8 * u), (x + 14 * u, y + 23 * u)], fill=NAVY,
           width=max(1, round(2 * u)))
    d.line([(x + 7 * u, y + 11 * u), (x + 21 * u, y + 11 * u)], fill=NAVY,
           width=max(1, round(2 * u)))
    d.arc([x + 4 * u, y + 14 * u, x + 24 * u, y + 26 * u], 0, 180, fill=NAVY,
          width=max(1, round(2 * u)))
    d.polygon([(x + 4 * u, y + 18 * u), (x + 9 * u, y + 20 * u),
               (x + 4 * u, y + 23 * u)], fill=NAVY)
    d.polygon([(x + 24 * u, y + 18 * u), (x + 19 * u, y + 20 * u),
               (x + 24 * u, y + 23 * u)], fill=NAVY)
    d.arc([x + 17 * u, y + 3 * u, x + 25 * u, y + 11 * u], 300, 60,
          fill=(120, 100, 60), width=max(1, round(u)))


def icon_notes(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (240, 240, 235))
    # stacked banknotes with a band and a coin on top
    for i, dy in enumerate((8, 12, 16)):
        col = (20, 120, 60) if i % 2 == 0 else (140, 180, 140)
        d.rectangle([x + 5 * u, y + dy * u, x + 23 * u, y + (dy + 3.4) * u],
                    fill=col)
        d.ellipse([x + 12 * u, y + (dy + 0.6) * u, x + 16 * u,
                   y + (dy + 2.8) * u], fill=(255, 255, 255))
    d.rectangle([x + 12 * u, y + 8 * u, x + 16 * u, y + 20 * u],
                fill=(212, 160, 44))
    d.ellipse([x + 18 * u, y + 4 * u, x + 24 * u, y + 10 * u], fill=GOLD,
              outline=(150, 110, 30), width=max(1, round(u)))


def icon_badge(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (238, 236, 240))
    cx, cy = x + 14 * u, y + 12 * u
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        r = (10 if i % 2 == 0 else 5) * u
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=GOLD, outline=(150, 110, 30))
    d.ellipse([cx - 3 * u, cy - 3 * u, cx + 3 * u, cy + 3 * u],
              fill=(163, 22, 33))
    # ribbon tails
    d.polygon([(cx - 5 * u, cy + 8 * u), (cx - 1 * u, cy + 8 * u),
               (cx - 3 * u, cy + 15 * u), (cx - 6 * u, cy + 14 * u)],
              fill=(163, 22, 33))
    d.polygon([(cx + 1 * u, cy + 8 * u), (cx + 5 * u, cy + 8 * u),
               (cx + 6 * u, cy + 14 * u), (cx + 3 * u, cy + 15 * u)],
              fill=(120, 20, 30))


def icon_scales(d, x, y, s):
    u = s / 28.0
    _panel(d, x, y, s, (240, 238, 232))
    # finial, post, beam, chains, two pans, base
    d.ellipse([x + 12.5 * u, y + 2 * u, x + 15.5 * u, y + 5 * u], fill=GOLD)
    d.line([(x + 14 * u, y + 4 * u), (x + 14 * u, y + 22 * u)], fill=INK,
           width=max(1, round(u)))
    d.line([(x + 5 * u, y + 7 * u), (x + 23 * u, y + 7 * u)], fill=INK,
           width=max(1, round(2 * u)))
    for px in (7, 21):
        d.line([(x + px * u, y + 7 * u), (x + (px - 3) * u, y + 14 * u)],
               fill=GREY, width=max(1, round(u)))
        d.line([(x + px * u, y + 7 * u), (x + (px + 3) * u, y + 14 * u)],
               fill=GREY, width=max(1, round(u)))
        d.polygon([(x + (px - 4) * u, y + 14 * u), (x + (px + 4) * u, y + 14 * u),
                   (x + px * u, y + 18 * u)], fill=NAVY)
    d.rectangle([x + 6 * u, y + 23 * u, x + 22 * u, y + 25 * u], fill=INK)
    d.rectangle([x + 9 * u, y + 21 * u, x + 19 * u, y + 23 * u], fill=(120, 100, 70))


ICONS = {"ship": icon_ship, "flags": icon_flags, "coin": icon_coin,
         "train": icon_train, "chart": icon_chart, "chartup": icon_chartup,
         "ballot": icon_ballot, "flood": icon_flood, "sun": icon_sun,
         "wheat": icon_wheat, "maple": icon_maple, "bubble": icon_bubble,
         "mic": icon_mic, "chess": icon_chess, "plane": icon_plane,
         "doc": icon_doc, "gavel": icon_gavel, "ball": icon_ball,
         "parliament": icon_parliament, "medal": icon_medal,
         "shield": icon_shield, "cross": icon_cross, "flag": icon_flag,
         "anchor": icon_anchor, "notes": icon_notes, "badge": icon_badge,
         "scales": icon_scales}

# ------------------------------------------------------- lead illustrations
# (x, y, w, h) are in 2x pixels. All internal geometry uses fractions
# of w/h, so the art scales cleanly at any supersampling factor.
def draw_chip(d, x, y, w, h):
    vgrad(d, x, y, w, h, (36, 66, 105), (22, 42, 72), steps=16)
    d.rectangle([x, y, x + w, y + h], outline=(255, 255, 255),
                width=max(1, round(2 * SS)))
    # circuit traces running out from the chip to the panel edges
    trace = (90, 110, 140)
    trace_gold = (180, 150, 80)
    cx, cy = x + w / 2, y + h / 2
    cw, ch = w * 0.22, h * 0.90
    # horizontal traces left/right, vertical traces top/bottom
    for ty in (0.18, 0.82):
        d.line([(x + 0.03 * w, y + ty * h), (cx - cw / 2, y + ty * h)],
               fill=trace, width=max(1, round(1 * SS)))
        d.line([(cx + cw / 2, y + ty * h), (x + 0.97 * w, y + ty * h)],
               fill=trace, width=max(1, round(1 * SS)))
        d.ellipse([x + 0.03 * w - 3 * SS, y + ty * h - 3 * SS,
                   x + 0.03 * w + 3 * SS, y + ty * h + 3 * SS], fill=trace_gold)
        d.ellipse([x + 0.97 * w - 3 * SS, y + ty * h - 3 * SS,
                   x + 0.97 * w + 3 * SS, y + ty * h + 3 * SS], fill=trace_gold)
    for tx in (0.30, 0.70):
        d.line([(x + tx * w, y + 0.03 * h), (x + tx * w, cy - ch / 2)],
               fill=trace, width=max(1, round(1 * SS)))
        d.line([(x + tx * w, cy + ch / 2), (x + tx * w, y + 0.97 * h)],
               fill=trace, width=max(1, round(1 * SS)))
        d.ellipse([x + tx * w - 3 * SS, y + 0.03 * h - 3 * SS,
                   x + tx * w + 3 * SS, y + 0.03 * h + 3 * SS], fill=trace_gold)
        d.ellipse([x + tx * w - 3 * SS, y + 0.97 * h - 3 * SS,
                   x + tx * w + 3 * SS, y + 0.97 * h + 3 * SS], fill=trace_gold)
    # chip body: dark face, top highlight, gold outline, inner border
    d.rounded_rectangle([cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2],
                        radius=8 * SS, fill=(22, 22, 22), outline=GOLD,
                        width=max(1, round(3 * SS)))
    d.rounded_rectangle([cx - cw / 2 + 6 * SS, cy - ch / 2 + 6 * SS,
                         cx + cw / 2 - 6 * SS, cy + ch / 2 - 6 * SS],
                        radius=5 * SS, outline=(55, 55, 55),
                        width=max(1, round(1 * SS)))
    d.rectangle([cx - cw / 2 + 10 * SS, cy - ch / 2 + 4 * SS,
                 cx + cw / 2 - 10 * SS, cy - ch / 2 + 7 * SS],
                fill=(70, 70, 70))
    # pins on all four sides
    for i in range(7):
        px = cx - cw * 0.36 + i * (cw * 0.72 / 6)
        d.rectangle([px - 3 * SS, y + h - 8 * SS, px + 3 * SS, y + h + 2 * SS],
                    fill=GOLD)
        d.rectangle([px - 3 * SS, y - 2 * SS, px + 3 * SS, y + 8 * SS],
                    fill=GOLD)
    for i in range(4):
        py = cy - ch * 0.36 + i * (ch * 0.72 / 3)
        d.rectangle([x - 2 * SS, py - 3 * SS, x + 8 * SS, py + 3 * SS],
                    fill=GOLD)
        d.rectangle([x + w - 8 * SS, py - 3 * SS, x + w + 2 * SS, py + 3 * SS],
                    fill=GOLD)
    d.text((cx, cy - 2 * SS), "AI", font=font(SANS_B, 34),
           fill=(255, 255, 255), anchor="mm")
    d.text((cx, cy + 32 * SS), "CHIPS", font=font(SANS_B, 11), fill=GOLD,
           anchor="mm")


def draw_mall(d, x, y, w, h):
    # sky gradient + smoke
    vgrad(d, x, y, w, h * 0.34, (186, 220, 238), (208, 231, 240), steps=10)
    d.rectangle([x, y + h * 0.34, x + w, y + h], fill=(205, 200, 190))
    for sx, sy, r, col in [(0.16, 0.10, 0.030, (115, 115, 115)),
                           (0.22, 0.07, 0.038, (135, 135, 135)),
                           (0.28, 0.11, 0.026, (95, 95, 95)),
                           (0.33, 0.06, 0.022, (150, 150, 150))]:
        d.ellipse([x + (sx - r) * w, y + (sy - r) * h,
                   x + (sx + r) * w, y + (sy + r) * h], fill=col)
    # mall building: parapet roof, AC units, two-tone facade
    bx, by, bw, bh = x + 0.06 * w, y + 0.32 * h, w * 0.88, h * 0.52
    d.polygon([(bx, by + 0.22 * bh), (bx + bw * 0.30, by),
               (bx + bw * 0.55, by + 0.14 * bh), (bx + bw * 0.75, by + 0.04 * bh),
               (bx + bw, by + 0.22 * bh)], fill=(70, 70, 70))
    for ax in (0.18, 0.45, 0.68):
        d.rectangle([bx + ax * bw, by + 0.02 * bh, bx + (ax + 0.08) * bw,
                     by + 0.12 * bh], fill=(50, 50, 50))
    d.rectangle([bx, by + 0.22 * bh, bx + bw, by + bh], fill=(150, 148, 140))
    d.rectangle([bx, by + 0.22 * bh, bx + bw, by + 0.30 * bh],
                fill=(168, 166, 158))
    # windows: two rows, glass with a lighter top reflection strip
    for row, (wy0, wy1) in enumerate(((0.34, 0.52), (0.56, 0.86))):
        for i in range(8):
            wx0 = bx + (0.02 + i * 0.12) * bw
            wx1 = bx + (0.11 + i * 0.12) * bw
            d.rectangle([wx0, by + wy0 * bh, wx1, by + wy1 * bh],
                        fill=(40, 60, 90))
            d.rectangle([wx0, by + wy0 * bh, wx1,
                         by + (wy0 + 0.06) * bh], fill=(100, 130, 160))
    # entrance canopy + OASIS sign band
    d.rectangle([bx + bw * 0.44, by + 0.60 * bh, bx + bw * 0.56,
                 by + bh], fill=(40, 40, 40))
    d.rectangle([bx + bw * 0.40, by + 0.52 * bh, bx + bw * 0.60,
                 by + 0.60 * bh], fill=(30, 30, 30))
    d.text((bx + bw * 0.50, by + 0.40 * bh), "OASIS", font=font(SANS_B, 9),
           fill=(255, 255, 255), anchor="mm")
    # pavement strip with curb
    d.rectangle([x, y + 0.84 * h, x + w, y + h], fill=(205, 200, 190))
    d.line([(x, y + 0.84 * h), (x + w, y + 0.84 * h)], fill=(120, 115, 105),
           width=max(1, round(1 * SS)))
    # ambulance (left) with cross, windows, hubbed wheels
    ax, ay = x + 0.015 * w, y + 0.70 * h
    aw, ah = w * 0.115, h * 0.15
    d.rectangle([ax, ay, ax + aw, ay + ah], fill=(255, 255, 255),
                outline=(180, 30, 30), width=max(1, round(1 * SS)))
    d.rectangle([ax + aw * 0.42, ay + ah * 0.18, ax + aw * 0.58,
                 ay + ah * 0.82], fill=(180, 30, 30))
    d.rectangle([ax + aw * 0.30, ay + ah * 0.38, ax + aw * 0.70,
                 ay + ah * 0.58], fill=(180, 30, 30))
    d.rectangle([ax + aw * 0.62, ay + ah * 0.15, ax + aw * 0.95,
                 ay + ah * 0.55], fill=SKY)
    for wx in (0.12, 0.78):
        d.ellipse([ax + aw * wx, ay + ah * 0.82, ax + aw * (wx + 0.14),
                   ay + ah * 1.02], fill=(30, 30, 30))
        d.ellipse([ax + aw * (wx + 0.04), ay + ah * 0.88,
                   ax + aw * (wx + 0.10), ay + ah * 0.96], fill=(160, 160, 160))
    # fire engine (right) with cab, ladder, wheels
    fx, fy = x + 0.80 * w, y + 0.68 * h
    fw, fh = w * 0.19, h * 0.17
    d.rectangle([fx, fy, fx + fw, fy + fh], fill=(190, 30, 30))
    d.rectangle([fx + fw * 0.68, fy + fh * 0.10, fx + fw * 0.95,
                 fy + fh * 0.55], fill=SKY)
    d.line([(fx + fw * 0.08, fy + fh * 0.28), (fx + fw * 0.60, fy + fh * 0.05)],
           fill=(220, 220, 220), width=max(1, round(2 * SS)))
    d.line([(fx + fw * 0.08, fy + fh * 0.42), (fx + fw * 0.60, fy + fh * 0.19)],
           fill=(220, 220, 220), width=max(1, round(2 * SS)))
    for wx in (0.14, 0.72):
        d.ellipse([fx + fw * wx, fy + fh * 0.82, fx + fw * (wx + 0.14),
                   fy + fh * 1.02], fill=(30, 30, 30))
        d.ellipse([fx + fw * (wx + 0.04), fy + fh * 0.88,
                   fx + fw * (wx + 0.10), fy + fh * 0.96], fill=(160, 160, 160))
    d.text((x + w // 2, y + h - 7 * SS), "OASIS MALL, OBOLON",
           font=font(SANS_B, 10), fill=INK, anchor="mm")


# ------------------------------------------------------------------- page
img2 = Image.new("RGB", (W2, H2), PAPER)
d = ImageDraw.Draw(img2)

# paper: vertical tint bands + strong seeded grain + subtle vignette.
# Deterministic (fixed seed / pure math), drawn before any text.
for band in range(0, H2, 16 * SS):
    shade = 247 - int(7 * band / H2)
    d.rectangle([0, band, W2, band + 16 * SS - 1],
                fill=(shade, shade - 4, shade - 13))
rng = random.Random(42)
GRAIN_N = 9000
for _ in range(GRAIN_N):
    gx = rng.randrange(W2)
    gy = rng.randrange(H2)
    d.rectangle([gx, gy, gx + SS - 1, gy + SS - 1],
                fill=rng.choice([(205, 195, 175), (255, 252, 245)]))
# vignette: radial darkening at the corners, ~10% max
_vig = Image.radial_gradient("L").resize((W2, H2), Image.BICUBIC)
_vig = _vig.point(lambda v: int((255 - v) * 0.10))
img2 = Image.composite(Image.new("RGB", (W2, H2), (40, 30, 20)), img2, _vig)
d = ImageDraw.Draw(img2)

# masthead
d.rectangle([0, 0, W2, 8 * SS], fill=INK)
d.text((W2 // 2, 54 * SS), "THE WORLD IN ONE DAY", font=font(SERIF_B, 54),
       fill=INK, anchor="mm")
d.text((W2 // 2, 92 * SS), "FRIDAY, 4 DECEMBER 2026", font=font(SANS_B, 21),
       fill=RED, anchor="mm")
d.text((W2 // 2, 118 * SS),
       "30 sourced stories  •  All six continents  •  One day's world news",
       font=font(SANS, 13), fill=GREY, anchor="mm")
rule(d, 130, 4)

# ---- lead row: two stories ----
lead_y = 142
col_w = (W - 56 - 24) // 2
col_w2 = col_w * SS
lead_lines = []
for i, (kick, head, summ, src, icon, cont) in enumerate(LEADS):
    x = (28 + i * (col_w + 24)) * SS
    y = lead_y * SS
    y = kicker(d, x, y, kick, size=14)
    d.text((x + col_w2, lead_y * SS + 2 * SS), src, font=font(SANS_B, 11),
           fill=GREY, anchor="ra")
    f = font(SERIF_B, 25)
    y, n1 = para(d, x, y, head, f, col_w2, leading=28 * SS)
    lead_lines.append(("headline", i, n1))
    y += 4 * SS
    y, n2 = para(d, x, y, summ, font(SANS, 14), col_w2, leading=18 * SS)
    lead_lines.append(("summary", i, n2))
    y += 6 * SS
    if icon == "mall":
        draw_mall(d, x, y, col_w2, 88 * SS)
    else:
        draw_chip(d, x, y, col_w2, 88 * SS)
rule(d, 378, 2)

# ---- briefs: two columns, 14 each ----
brief_y0 = 390 * SS
slot = 43 * SS
overflow = []
for col in range(2):
    x0 = (28 + col * (col_w + 24)) * SS
    y = brief_y0
    for j in range(14):
        s = BRIEFS[col * 14 + j]
        kick, head, summ, src, icon, cont = s
        ICONS[icon](d, x0, y + 2 * SS, 28 * SS)
        tx = x0 + 36 * SS
        tw = col_w2 - 36 * SS
        hf = font(SANS_B, 13)
        kick_txt = kick.split(" — ")[0] + " — "
        kw = d.textlength(kick_txt, font=hf)
        hw = d.textlength(head, font=hf)
        if kw + hw > tw:
            overflow.append(("headline", col, j, kw + hw - tw))
        d.text((tx, y), kick_txt, font=hf, fill=RED)
        d.text((tx + kw, y), head, font=hf, fill=INK)
        sf = font(SANS, 11)
        sw = d.textlength(summ, font=sf)
        src_txt = "— " + src
        srw = d.textlength(src_txt, font=font(SANS, 10))
        if sw + 5 * SS + srw > tw:
            overflow.append(("summary", col, j, sw + 5 * SS + srw - tw))
        d.text((tx, y + 18 * SS), summ, font=sf, fill=INK)
        d.text((tx + sw + 5 * SS, y + 18 * SS), src_txt,
               font=font(SANS, 10), fill=GREY)
        y += slot
    if col == 0:
        left_end = y
    else:
        right_end = y

# footer
rule(d, 1000, 2)
d.text((W2 // 2, 1012 * SS),
       "Sources: AP • Reuters • Yonhap • CoinGlass • BLS • WMO • UN News • FIBA • PTI",
       font=font(SANS, 12), fill=GREY, anchor="mm")

# downscale to the competition size and save
img = img2.resize((W, H), Image.LANCZOS)
img.save("entry.png", optimize=True, compress_level=9)
n = len(LEADS) + len(BRIEFS)
cons = set(c for *_, c in LEADS + BRIEFS)
print("saved entry.png", img.size, os.path.getsize("entry.png"), "bytes;",
      n, "stories; continents:", sorted(cons))
print("lead lines:", lead_lines)
print("brief columns end at y =", left_end // SS, right_end // SS,
      "(1x units; footer rule at 1000)")
print("text overflow:", len(overflow), overflow[:5])
print("size cap: 1048576 bytes; over cap:", os.path.getsize("entry.png") > 1048576)
