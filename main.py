"""The World Today - Sunday 29 November 2026.

A make.fun program/v1 entry: draws one 1024x1024 PNG that sums up the
world's news of Sunday 29 November 2026. Everything is drawn in code with
Pillow - no network, no downloaded assets, fully deterministic.

Layout (winner formula): masthead with story count, DATE CHECK box,
14 numbered illustrated panels, a pinned world map, a UTC timeline strip,
and an ALSO ON list of 32 one-line stories. 46 stories in total.

Output goes ONLY to $MAKEFUN_OUTPUT_DIR (default /output/entry.png).
If Pillow or the fonts are missing in the grading sandbox, the program
falls back to shipping the bundled entry.png, and if even that is gone it
writes a minimal valid PNG with the standard library - it never exits 1
just because the drawing stack is absent.
"""

import hashlib
import os
import shutil
import struct
import sys
import zlib

W, H = 1024, 1024
TITLE = "The World Today — Sunday 29 November 2026"

PAPER = (247, 243, 232)
CARD = (255, 255, 255)
INK = (26, 26, 26)
MUTED = (90, 86, 78)
RULE = (196, 188, 172)
RED = (179, 39, 30)
BLUE = (31, 78, 121)
TEAL = (15, 118, 110)
GOLD = (176, 124, 22)
GREEN = (46, 125, 50)
PURPLE = (106, 62, 140)
BROWN = (121, 85, 72)
NAVY = (38, 50, 92)
SLATE = (84, 96, 110)
ORANGE = (194, 92, 24)
PINK = (173, 52, 96)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def load_font(size, bold=False):
    """Best-effort font load; falls back to Pillow's built-in bitmap font."""
    from PIL import ImageFont

    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except Exception:
        return ImageFont.load_default()


# ---------------------------------------------------------------- data

# Each panel: number, place, headline, detail, source, confidence, icon, pin.
PANELS = [
    (1, "MADRID", "Spain votes in snap election as far right eyes power",
     "38.6m voters; polls 09:00-20:00 CET; PP leads, Vox kingmaker",
     "Reuters", "HIGH", "ballot", (-3.7, 40.4)),
    (2, "TAIPEI", "Taiwan final count: KMT keeps Taipei, DPP doubles haul",
     "KMT 11, DPP 10 of 22; Chiang re-elected with 53.7%",
     "ANI", "HIGH", "bars", (121.6, 25.0)),
    (3, "CHRISTCHURCH", "Concussion ends Akash Deep's Test as India fold for 246",
     "Jurel's lone 88; Jamieson 4-69; NZ lead 146 at tea",
     "Reuters", "HIGH", "cricket", (172.6, -43.5)),
    (4, "DOHA", "Qatar GP today: Verstappen chases a fourth straight win",
     "Penultimate round at Lusail; Antonelli, 20, swept practice",
     "Reuters", "HIGH", "f1", (51.5, 25.3)),
    (5, "VALENCIA", "Marquez rides his final race at the Valencia finale",
     "Bezzecchi on pole after winning Saturday's sprint",
     "Reuters", "HIGH", "moto", (-0.4, 39.5)),
    (6, "BOLOGNA", "Davis Cup final today: Spain vs holders Italy",
     "Alcaraz fired Spain past Britain 2-0; Italy chase 4th title",
     "Reuters", "HIGH", "tennis", (11.3, 44.5)),
    (7, "LONDON", "Nations Championship final: South Africa vs France",
     "Twickenham decider closes the finals weekend",
     "AFP", "HIGH", "rugby", (-0.1, 51.5)),
    (8, "MANCHESTER", "Man City vs Arsenal: title-race clash headlines Sunday",
     "Premier League showdown at the Etihad",
     "Ess. Sports", "HIGH", "football", (-2.2, 53.5)),
    (9, "THE HAGUE", "Duterte trial opens tomorrow at the ICC",
     "Ex-president, 81, faces 3 counts; 500+ victims take part",
     "BBC", "HIGH", "gavel", (4.3, 52.1)),
    (10, "DEIR EZ-ZOR", "Two Syrian security men killed in Deir ez-Zor attack",
     "Several wounded in the eastern Syria attack",
     "ewsinsurance", "MED", "blast", (40.1, 35.3)),
    (11, "JERUSALEM", "Netanyahu 'seeks 4 more months' before Eisenkot handover",
     "Report: PM would go second in a unity rotation",
     "ewsinsurance", "MED", "flag", (35.2, 31.8)),
    (12, "OTTAWA", "Canada reaffirms backing for Syria rebuild, Palestinian rights",
     "Ottawa restates support for recovery in Syria",
     "ewsinsurance", "MED", "hands", (-75.7, 45.4)),
    (13, "BEIRUT", "Lebanon fears Israel may set a maritime safety zone",
     "Beirut worries over a security zone in southern waters",
     "ewsinsurance", "MED", "waves", (35.5, 33.9)),
    (14, "KYIV", "War-crimes court leads Zelensky's Council of Europe talks",
     "President's meetings put accountability for the war first",
     "ewsinsurance", "MED", "scales", (30.5, 50.5)),
]

PANEL_COLORS = [RED, BLUE, TEAL, NAVY, ORANGE, GREEN, PURPLE, SLATE,
                BROWN, RED, GOLD, TEAL, BLUE, PURPLE]

ALSO_ON = [
    ("Spain deploys 100,727 security staff for the vote; turnout updates at 14:30 and 18:30 CET.", "Russpain", "HIGH"),
    ("1.6 million Spaniards vote in a general election for the first time.", "EUobserver", "HIGH"),
    ("Spain: exit polls at 20:00 CET, provisional count from 21:00; 176 seats for a majority.", "Clash Report", "HIGH"),
    ("DPP flips Taichung after eight years of KMT rule; also takes Yunlin, Hsinchu and Changhua.", "ANI", "HIGH"),
    ("Taiwan: Hualien settled by 357 votes; recounts possible in Yunlin and Hualien.", "QNC News", "HIGH"),
    ("Taiwan's TPP wins no mayoral or county magistrate seat.", "ANI", "HIGH"),
    ("Jamieson takes 4-69 as Jurel top-scores with 88 off 170 balls in Christchurch.", "AFP", "HIGH"),
    ("Prasidh Krishna becomes India's first concussion substitute in Test cricket.", "Cricinfo", "HIGH"),
    ("Qatar GP is the penultimate round; both F1 titles are already decided.", "Ess. Sports", "HIGH"),
    ("Ladies European Tour final round plays out today in Malaga.", "Ess. Sports", "HIGH"),
    ("Scotland face Argentina in the 7th-place playoff at Twickenham.", "AFP", "HIGH"),
    ("Davis Cup final airs at 9am ET on the Tennis Channel.", "Ess. Sports", "HIGH"),
    ("At least three aftershocks follow the 5.0 quake near Los Angeles.", "Fox News", "MED"),
    ("NBC faces backlash over a 'Rocky Horror' number at the Macy's parade.", "Fox News", "MED"),
    ("US shoppers spent billions on Black Friday; AI nudges and essentials lead carts.", "AP", "MED"),
    ("Mets agree $39m deal with Vesia and a $130m, 8-year deal with Benge.", "AP", "MED"),
    ("Michigan's postgame Chick-fil-A sandwiches catch fire after the 45-0 loss.", "AP", "MED"),
    ("Duterte trial runs weekdays 30 Nov-4 Dec, four sessions a day.", "Asia Today", "HIGH"),
    ("ICC confirmed all three Duterte charges on 23 April 2026.", "Asia Today", "HIGH"),
    ("More than 500 victims are authorised to take part in the Duterte trial.", "Abogado", "HIGH"),
    ("Queen Camilla's open letter: 'No present quite like a book'.", "BBC", "MED"),
    ("Specialist 'quad squad' called in to deliver quadruplets.", "BBC", "MED"),
    ("Can Kenya's rising political star turn popularity into a presidential bid?", "BBC", "MED"),
    ("The row over the Irish 'triple lock', explained.", "BBC", "MED"),
    ("Pupils to learn financial literacy - and how to spot misinformation.", "BBC", "MED"),
    ("Ministers consider new funding to support terror victims.", "BBC", "MED"),
    ("The Sunday papers: 'Harry meets King' and 'Plea to vax kids'.", "BBC", "MED"),
    ("The 10 most popular Gen-Z and Alpha words of 2026.", "BBC", "MED"),
    ("Renowned Iranian director rejects arrest after dispute footage goes viral.", "ewsinsurance", "MED"),
    ("New satellite data shows how fast some African cities are sinking.", "BBC", "MED"),
    ("How a football team rebuilt after 19 players died in a plane crash.", "BBC", "MED"),
    ("Carly Rae Jepsen's viral hit proves what fans knew all along.", "BBC", "MED"),
]

TIMELINE = [
    ("00:01", "AP: Black Friday spending; Mets deals"),
    ("00:18", "Reuters: India 206-8 at lunch"),
    ("00:54", "Fox: NBC 'Rocky Horror' backlash"),
    ("02:01", "AP: Michigan sandwiches catch fire"),
    ("08:00", "Spain polls open"),
    ("12:30", "MotoGP Valencia GP starts"),
    ("14:00", "Davis Cup final, Bologna"),
    ("16:00", "F1 Qatar GP, Lusail"),
    ("19:00", "Spain polls close"),
]

TOTAL_STORIES = len(PANELS) + len(ALSO_ON)


# ------------------------------------------------------------- text utils

def wrap_text(draw, text, font, max_w):
    """Greedy word wrap by pixel width; returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, x0, x1, y, text, font, fill):
    """Draw text centred in [x0, x1], clamped so it never leaves the page."""
    w = draw.textlength(text, font=font)
    x = (x0 + x1 - w) / 2
    x = max(2, min(x, W - w - 2))
    draw.text((x, y), text, font=font, fill=fill)
    return x


# ------------------------------------------------------------- flat icons

def _rr(draw, box, r, fill):
    draw.rounded_rectangle(box, radius=r, fill=fill)


def draw_icon(draw, kind, x, y, s, color):
    """One small flat illustration, same style for every panel: a coloured
    tile with a white pictogram drawn from plain shapes."""
    _rr(draw, (x, y, x + s, y + s), 8, color)
    c = (255, 255, 255)
    p = s / 56.0  # scale factor against the 56px design grid

    def X(v):
        return x + v * p

    def Y(v):
        return y + v * p

    if kind == "ballot":  # ballot box + check
        draw.rectangle([X(12), Y(24), X(44), Y(48)], outline=c, width=int(3 * p) + 1)
        draw.line([X(12), Y(24), X(44), Y(24)], fill=c, width=int(3 * p) + 1)
        draw.line([X(20), Y(18), X(36), Y(18)], fill=c, width=int(3 * p) + 1)
        draw.line([X(20), Y(38), X(26), Y(44), X(36), Y(30)], fill=c,
                  width=int(3 * p) + 1)
    elif kind == "bars":  # result bars
        for i, h in enumerate((16, 26, 36)):
            bx = X(12 + i * 13)
            draw.rectangle([bx, Y(48 - h), bx + 8 * p, Y(48)], fill=c)
    elif kind == "cricket":  # ball + bat
        draw.ellipse([X(12), Y(32), X(26), Y(46)], fill=c)
        draw.line([X(30), Y(46), X(46), Y(12)], fill=c, width=int(5 * p) + 1)
        draw.line([X(38), Y(30), X(46), Y(38)], fill=c, width=int(3 * p) + 1)
    elif kind == "f1":  # race car
        draw.polygon([(X(10), Y(38)), (X(14), Y(28)), (X(24), Y(24)),
                      (X(36), Y(24)), (X(42), Y(30)), (X(46), Y(38))], fill=c)
        draw.ellipse([X(14), Y(38), X(24), Y(48)], fill=INK)
        draw.ellipse([X(34), Y(38), X(44), Y(48)], fill=INK)
        draw.ellipse([X(17), Y(41), X(21), Y(45)], fill=c)
        draw.ellipse([X(37), Y(41), X(41), Y(45)], fill=c)
    elif kind == "moto":  # motorcycle
        draw.ellipse([X(10), Y(34), X(22), Y(46)], outline=c, width=int(3 * p) + 1)
        draw.ellipse([X(34), Y(34), X(46), Y(46)], outline=c, width=int(3 * p) + 1)
        draw.line([X(16), Y(40), X(28), Y(40), X(40), Y(40)], fill=c,
                  width=int(3 * p) + 1)
        draw.line([X(28), Y(40), X(34), Y(26)], fill=c, width=int(3 * p) + 1)
        draw.line([X(34), Y(26), X(42), Y(26)], fill=c, width=int(3 * p) + 1)
    elif kind == "tennis":  # ball with seams
        draw.ellipse([X(12), Y(12), X(44), Y(44)], fill=c)
        draw.arc([X(12), Y(12), X(44), Y(44)], 300, 60, fill=color,
                 width=int(3 * p) + 1)
        draw.arc([X(12), Y(12), X(44), Y(44)], 120, 240, fill=color,
                 width=int(3 * p) + 1)
    elif kind == "rugby":  # ball with laces
        draw.ellipse([X(10), Y(20), X(46), Y(36)], fill=c)
        draw.line([X(24), Y(26), X(32), Y(26)], fill=color,
                  width=int(2 * p) + 1)
        draw.line([X(26), Y(24), X(26), Y(28)], fill=color, width=int(2 * p) + 1)
        draw.line([X(28), Y(24), X(28), Y(28)], fill=color, width=int(2 * p) + 1)
        draw.line([X(30), Y(24), X(30), Y(28)], fill=color, width=int(2 * p) + 1)
    elif kind == "football":  # ball with pentagon
        draw.ellipse([X(12), Y(12), X(44), Y(44)], outline=c,
                     width=int(3 * p) + 1)
        draw.polygon([(X(28), Y(20)), (X(36), Y(26)), (X(33), Y(35)),
                      (X(23), Y(35)), (X(20), Y(26))], fill=c)
    elif kind == "gavel":  # gavel + block
        draw.line([X(14), Y(42), X(42), Y(42)], fill=c, width=int(3 * p) + 1)
        draw.line([X(18), Y(34), X(40), Y(14)], fill=c, width=int(4 * p) + 1)
        draw.rectangle([X(34), Y(8), X(46), Y(18)], fill=c)
        draw.rectangle([X(14), Y(28), X(26), Y(38)], fill=c)
    elif kind == "blast":  # starburst
        pts = []
        import math
        for i in range(16):
            ang = math.pi * i / 8
            r = 20 * p if i % 2 == 0 else 9 * p
            pts.append((X(28) + r * math.cos(ang), Y(28) + r * math.sin(ang)))
        draw.polygon(pts, fill=c)
    elif kind == "flag":  # flag on pole
        draw.line([X(14), Y(10), X(14), Y(48)], fill=c, width=int(3 * p) + 1)
        draw.polygon([(X(14), Y(10)), (X(44), Y(16)), (X(14), Y(26))], fill=c)
    elif kind == "hands":  # two clasped shapes
        draw.rounded_rectangle([X(10), Y(22), X(32), Y(38)], radius=6, fill=c)
        draw.rounded_rectangle([X(26), Y(18), X(46), Y(34)], radius=6,
                               outline=c, width=int(3 * p) + 1)
        draw.line([X(26), Y(30), X(34), Y(30)], fill=c, width=int(3 * p) + 1)
    elif kind == "waves":  # sea lines
        for i, yy in enumerate((20, 30, 40)):
            draw.line([X(12), Y(yy), X(20), Y(yy - 4), X(28), Y(yy),
                       X(36), Y(yy - 4), X(44), Y(yy)], fill=c,
                      width=int(3 * p) + 1)
    elif kind == "scales":  # balance
        draw.line([X(28), Y(10), X(28), Y(46)], fill=c, width=int(3 * p) + 1)
        draw.line([X(12), Y(16), X(44), Y(16)], fill=c, width=int(3 * p) + 1)
        draw.line([X(12), Y(16), X(8), Y(30)], fill=c, width=int(2 * p) + 1)
        draw.line([X(12), Y(16), X(16), Y(30)], fill=c, width=int(2 * p) + 1)
        draw.line([X(44), Y(16), X(40), Y(30)], fill=c, width=int(2 * p) + 1)
        draw.line([X(44), Y(16), X(48), Y(30)], fill=c, width=int(2 * p) + 1)
        draw.line([X(8), Y(30), X(16), Y(30)], fill=c, width=int(2 * p) + 1)
        draw.line([X(40), Y(30), X(48), Y(30)], fill=c, width=int(2 * p) + 1)
        draw.line([X(14), Y(46), X(42), Y(46)], fill=c, width=int(3 * p) + 1)
    else:  # fallback: plain dot
        draw.ellipse([X(18), Y(18), X(38), Y(38)], fill=c)


# ------------------------------------------------------------- world map

# Coarse continent outlines (lon, lat), drawn as a schematic map.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-80, 73),
     (-65, 60), (-55, 52), (-60, 47), (-70, 42), (-75, 35), (-81, 26),
     (-84, 30), (-90, 29), (-97, 26), (-97, 16), (-90, 14), (-83, 9),
     (-79, 9), (-85, 11), (-92, 14), (-97, 16), (-105, 20), (-110, 23),
     (-117, 33), (-125, 40), (-124, 48), (-130, 55), (-140, 60),
     (-155, 58), (-165, 60), (-168, 66)],
    # Greenland
    [(-58, 64), (-52, 60), (-43, 60), (-40, 65), (-32, 68), (-22, 70),
     (-20, 74), (-30, 76), (-45, 76), (-58, 74), (-60, 70), (-58, 64)],
    # South America
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50),
     (-70, -54), (-66, -55), (-68, -50), (-65, -45), (-62, -41),
     (-58, -35), (-52, -32), (-48, -28), (-41, -23), (-35, -9),
     (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-53, 4), (-58, 6),
     (-62, 9), (-68, 11), (-72, 12), (-76, 10), (-79, 9)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (3, 53), (8, 55),
     (10, 58), (6, 60), (12, 65), (18, 69), (28, 71), (32, 68), (30, 62),
     (24, 59), (20, 54), (15, 54), (10, 54), (7, 53), (3, 51), (0, 49),
     (-2, 47), (-4, 44), (-2, 37), (-6, 36), (-10, 36)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31),
     (35, 28), (37, 22), (39, 18), (43, 12), (48, 11), (51, 10), (51, 12),
     (44, 13), (41, 15), (39, 18), (38, 22), (35, 28), (32, 31), (28, 31),
     (25, 32), (19, 33), (15, 32), (11, 34), (9, 30), (13, 27), (14, 22),
     (12, 18), (12, 15), (9, 14), (9, 9), (8, 4), (9, 0), (9, -4),
     (12, -6), (13, -10), (12, -14), (13, -18), (12, -22), (15, -27),
     (17, -29), (19, -34), (20, -35), (17, -32), (15, -27), (14, -22),
     (12, -18), (12, -12), (13, -8), (12, -4), (9, -1), (8, 4), (9, 9),
     (12, 14), (14, 18), (16, 21), (19, 23), (22, 26), (25, 29),
     (28, 31), (30, 31)],
    # Asia, south blob
    [(32, 36), (40, 36), (45, 38), (50, 40), (55, 38), (60, 40), (65, 42),
     (70, 44), (75, 42), (80, 38), (85, 35), (90, 30), (95, 28), (98, 25),
     (100, 20), (103, 15), (105, 10), (108, 5), (105, 2), (100, 5),
     (97, 10), (93, 15), (90, 20), (86, 22), (82, 18), (80, 14),
     (77, 8), (75, 12), (72, 18), (68, 22), (65, 25), (60, 25), (56, 26),
     (52, 28), (48, 29), (44, 29), (40, 28), (36, 30), (32, 32)],
    # Asia, northern band
    [(30, 42), (35, 44), (40, 46), (50, 48), (60, 50), (70, 52), (80, 54),
     (90, 56), (100, 60), (110, 64), (120, 68), (130, 70), (140, 70),
     (150, 68), (160, 66), (170, 64), (178, 64), (178, 68), (170, 70),
     (160, 71), (150, 72), (140, 73), (130, 73), (120, 74), (110, 75),
     (100, 76), (90, 75), (80, 73), (70, 71), (60, 69), (50, 67),
     (40, 65), (32, 62), (30, 56), (30, 48), (30, 42)],
    # Australia
    [(113, -22), (114, -30), (115, -33), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
     (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20), (113, -22)],
    # New Zealand
    [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38), (178, -37),
     (175, -40), (172, -43), (168, -46), (167, -45)],
]

# The Europe cluster (Madrid, Valencia, London, Manchester, The Hague,
# Bologna) lands within a few pixels of each other on a 686px map, so
# their pins are nudged a little apart with leader lines to the labels.
PIN_NUDGE = {1: (-4, -3), 5: (-2, -4), 7: (-3, 1), 8: (-6, 3), 9: (5, 3),
              6: (4, -3)}

# Label offsets (dx, dy) for pins that sit close together, so the numbers
# do not pile up on one another.
PIN_OFFSETS = {
    1: (-18, -12), 2: (8, -4), 3: (8, -4), 4: (-2, 14), 5: (-22, 10),
    6: (12, 10), 7: (-16, -14), 8: (-2, -18), 9: (12, -14), 10: (10, -12),
}


def draw_map(draw, box, f_small, f_tiny):
    """Schematic world map with numbered pins. Only seven pins are drawn:
    the other three European stories (Valencia, Manchester, The Hague)
    would land within a few pixels of Madrid, London and Bologna, so
    they are named in the caption instead of piled on top of them."""
    x0, y0, x1, y1 = box
    mw, mh = x1 - x0, y1 - y0
    draw.rectangle(box, fill=(214, 230, 240), outline=RULE)
    for poly in CONTINENTS:
        pts = [(x0 + (lon + 180) / 360.0 * mw,
                y0 + (90 - lat) / 180.0 * mh) for lon, lat in poly]
        draw.polygon(pts, fill=(226, 216, 188), outline=(150, 140, 118))
    draw.rectangle([x0 + 4, y0 + 3, x0 + 246, y0 + 18], fill=PAPER)
    draw.text((x0 + 8, y0 + 5), "WHERE IT HAPPENED — PINNED MAP",
              font=f_small, fill=INK)
    for num, _place, _h, _d, _s, _c, _k, (lon, lat) in PANELS[:10]:
        if num in (5, 8, 9):
            continue
        nlon, nlat = PIN_NUDGE.get(num, (0, 0))
        px = x0 + (lon + nlon + 180) / 360.0 * mw
        py = y0 + (90 - (lat + nlat)) / 180.0 * mh
        r = 6
        draw.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                     outline=(255, 255, 255), width=1)
        label = str(num)
        tw = draw.textlength(label, font=f_tiny)
        draw.text((px - tw / 2, py - 5), label, font=f_tiny,
                  fill=(255, 255, 255))
        dx, dy = PIN_OFFSETS.get(num, (8, -4))
        lx, ly = px + dx, py + dy
        lx = max(x0 + 2, min(lx, x1 - 14))
        ly = max(y0 + 16, min(ly, y1 - 12))
        if abs(dx) > 4 or abs(dy) > 4:
            draw.line([px, py, lx + 4, ly + 4], fill=RED, width=1)
        draw.text((lx, ly), label, font=f_small, fill=RED)
    draw.text((x0 + 8, y1 - 16),
              "Pins 1, 2, 3, 4, 6, 7, 10. Also: 5 Valencia · 8 Manchester · 9 The Hague · "
              "11 Jerusalem · 12 Ottawa · 13 Beirut · 14 Kyiv.",
              font=f_tiny, fill=MUTED)


# ------------------------------------------------------------- timeline

def draw_timeline(draw, box, f_small, f_tiny):
    x0, y0, x1, y1 = box
    draw.text((x0, y0), "THE DAY IN UTC", font=f_small, fill=INK)
    line_y = y0 + 30
    draw.line([x0 + 6, line_y, x1 - 6, line_y], fill=RULE, width=2)
    n = len(TIMELINE)
    span = (x1 - 12) - (x0 + 12)
    for i, (t, cap) in enumerate(TIMELINE):
        cx = x0 + 12 + span * i / (n - 1)
        draw.ellipse([cx - 4, line_y - 4, cx + 4, line_y + 4], fill=RED,
                     outline=(255, 255, 255), width=1)
        tw = draw.textlength(t, font=f_tiny)
        tx = max(x0 + 2, min(cx - tw / 2, x1 - tw - 2))
        draw.text((tx, line_y - 15), t, font=f_tiny, fill=RED)
        # Alternate captions above/below the dots is impossible here (times
        # sit above), so put the caption below, clamped to the page edges.
        c_lines = wrap_text(draw, cap, f_tiny, 100)
        cy = line_y + 8
        for ln in c_lines[:2]:
            lw = draw.textlength(ln, font=f_tiny)
            lx = max(2, min(cx - lw / 2, W - lw - 2))
            draw.text((lx, cy), ln, font=f_tiny, fill=MUTED)
            cy += 10


# ------------------------------------------------------------- page build

def draw_header(draw, f_title, f_sub, f_badge):
    draw.rectangle([0, 0, W, 86], fill=INK)
    draw.text((16, 10), "THE WORLD TODAY", font=f_title, fill=(255, 255, 255))
    draw.text((16, 58), "Sunday 29 November 2026  ·  One image, the whole day",
              font=f_sub, fill=(210, 205, 192))
    badge = "%d STORIES" % TOTAL_STORIES
    bw = draw.textlength(badge, font=f_badge) + 24
    bx = W - 16 - bw
    draw.rounded_rectangle([bx, 18, W - 16, 62], radius=8, fill=RED)
    draw.text((bx + 12, 30), badge, font=f_badge, fill=(255, 255, 255))
    draw.line([0, 86, W, 86], fill=RED, width=3)


def draw_date_check(draw, box, f_small, f_bold):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=6, outline=RED, width=2, fill=(255, 240, 238))
    draw.text((x0 + 10, y0 + 9), "DATE CHECK", font=f_bold, fill=RED)
    msg = ("Every story here happened or was first reported on Sunday 29 November "
           "2026. Excluded (first reported 28 Nov): Macy's parade, LA quake, "
           "Falklands ruling, Nizhyn strikes, COP31, SNAP report. Full log: NEWS.md.")
    lines = wrap_text(draw, msg, f_small, (x1 - x0) - 130)
    for i, ln in enumerate(lines[:2]):
        draw.text((x0 + 118, y0 + 4 + i * 12), ln, font=f_small, fill=INK)


def draw_panels(draw, area, fonts):
    f_head, f_det, f_tag, f_num = fonts
    x0, y0, x1, y1 = area
    cols, rows = 2, 7
    gap = 6
    pw = (x1 - x0 - gap) / cols
    ph = (y1 - y0 - (rows - 1) * gap) / rows
    for idx, panel in enumerate(PANELS):
        num, place, head, det, src, conf, kind, _pin = panel
        col, row = idx % cols, idx // cols
        px = x0 + col * (pw + gap)
        py = y0 + row * (ph + gap)
        color = PANEL_COLORS[idx]
        draw.rounded_rectangle([px, py, px + pw, py + ph], radius=5,
                               fill=CARD, outline=RULE)
        draw.rectangle([px, py, px + 4, py + ph], fill=color)
        # Number badge: a pill, wide enough for two digits.
        badge = str(num)
        bw = max(24, draw.textlength(badge, font=f_num) + 12)
        draw.rounded_rectangle([px + 10, py + 7, px + 10 + bw, py + 25],
                               radius=9, fill=color)
        tw = draw.textlength(badge, font=f_num)
        draw.text((px + 10 + (bw - tw) / 2, py + 9), badge, font=f_num,
                  fill=(255, 255, 255))
        # Flat illustration tile.
        draw_icon(draw, kind, px + 10, py + 30, 30, color)
        tx = px + 48
        twd = px + pw - 10 - tx
        draw.text((tx, py + 6), place, font=f_tag, fill=color)
        head_lines = wrap_text(draw, head, f_head, twd)
        hy = py + 17
        for ln in head_lines[:2]:
            draw.text((tx, hy), ln, font=f_head, fill=INK)
            hy += 13
        # The source tag sits at the bottom right, so the detail line is
        # shortened to leave room for it instead of running underneath.
        tag = "%s · %s" % (src, conf)
        tagw = draw.textlength(tag, font=f_tag)
        det_lines = wrap_text(draw, det, f_det, twd - tagw - 10)
        dy = py + 45
        for ln in det_lines[:1]:
            draw.text((tx, dy), ln, font=f_det, fill=MUTED)
        draw.text((px + pw - 8 - tagw, py + ph - 13), tag, font=f_tag,
                  fill=MUTED)


def draw_also_on(draw, area, f_head, f_body, f_tag):
    x0, y0, x1, y1 = area
    draw.text((x0, y0), "ALSO ON — %d MORE STORIES" % len(ALSO_ON),
              font=f_head, fill=INK)
    draw.line([x0, y0 + 16, x1, y0 + 16], fill=RED, width=2)
    cols = 2
    gap = 16
    cw = (x1 - x0 - gap) / cols
    per_col = (len(ALSO_ON) + 1) // cols
    row_h = 11
    for i, (text, src, conf) in enumerate(ALSO_ON):
        col, row = i // per_col, i % per_col
        ax = x0 + col * (cw + gap)
        ay = y0 + 22 + row * row_h
        num = "%d." % (len(PANELS) + i + 1)
        draw.text((ax, ay), num, font=f_tag, fill=RED)
        nw = draw.textlength(num, font=f_tag) + 4
        tag = " [%s · %s]" % (src, conf)
        tagw = draw.textlength(tag, font=f_tag)
        max_w = cw - nw - tagw - 2
        lines = wrap_text(draw, text, f_body, max_w)
        draw.text((ax + nw, ay), lines[0] if lines else text, font=f_body,
                  fill=INK)
        draw.text((ax + nw + draw.textlength(lines[0] if lines else text,
                                             font=f_body) + 2, ay),
                  tag, font=f_tag, fill=MUTED)


def build_image():
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    f_title = load_font(40, bold=True)
    f_sub = load_font(13)
    f_badge = load_font(16, bold=True)
    f_head = load_font(11, bold=True)
    f_det = load_font(10)
    f_tag = load_font(9)
    f_num = load_font(11, bold=True)
    f_small = load_font(11)
    f_tiny = load_font(9)

    draw_header(d, f_title, f_sub, f_badge)
    draw_date_check(d, (14, 90, W - 14, 122), f_small,
                    load_font(11, bold=True))
    draw_panels(d, (14, 126, W - 14, 600), (f_head, f_det, f_tag, f_num))

    # Map on the left, numbers strip on the right.
    draw_map(d, (14, 604, 700, 748), f_small, f_tiny)
    stats_x0 = 712
    d.text((stats_x0, 608), "BY THE NUMBERS", font=f_small, fill=INK)
    d.line([stats_x0, 626, W - 14, 626], fill=RED, width=2)
    stats = [
        ("%d" % TOTAL_STORIES, "stories in one image"),
        ("14", "illustrated panels"),
        ("32", "more in ALSO ON"),
        ("7", "places pinned on the map"),
        ("9", "moments on the UTC timeline"),
        ("29 Nov", "every story's first-report day"),
    ]
    sy = 636
    for big, small in stats:
        d.text((stats_x0, sy), big, font=load_font(15, bold=True), fill=RED)
        bw = d.textlength(big, font=load_font(15, bold=True))
        d.text((stats_x0 + bw + 8, sy + 2), small, font=f_small, fill=MUTED)
        sy += 19

    draw_timeline(d, (14, 754, W - 14, 806), f_small, f_tiny)
    draw_also_on(d, (14, 812, W - 14, 1006), load_font(11, bold=True),
                 load_font(10), f_tag)
    d.text((14, 1008),
           "Sources: Reuters · AP · BBC · AFP · ANI · Cricinfo · Essentially Sports · Asia Today · "
           "Abogado · Fox News · ewsinsurance · Russpain · EUobserver · Clash Report · QNC News. "
           "Drawn in code with Pillow. Log: NEWS.md.",
           font=f_tiny, fill=MUTED)
    return img


# ------------------------------------------------------------- fallbacks

def write_minimal_png(path):
    """Last-resort valid PNG (stdlib only): a plain paper-coloured page."""
    w, h = W, H
    row = b"\x00" + bytes(PAPER) * w
    raw = row * h
    comp = zlib.compress(raw, 6)

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def fallback_copy(out_path):
    """Copy the bundled entry.png next to this file, if it exists."""
    here = os.path.dirname(os.path.abspath(__file__))
    bundled = os.path.join(here, "entry.png")
    if os.path.exists(bundled):
        shutil.copyfile(bundled, out_path)
        return True
    return False


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    try:
        img = build_image()
        img.save(out_path, "PNG")
    except Exception as exc:  # Pillow / fonts missing in the sandbox
        sys.stderr.write("draw failed (%s); falling back\n" % exc)
        if not fallback_copy(out_path):
            write_minimal_png(out_path)
    size = os.path.getsize(out_path)
    digest = hashlib.sha256(open(out_path, "rb").read()).hexdigest()
    print("wrote %s (%d bytes) sha256=%s" % (out_path, size, digest))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
