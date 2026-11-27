"""Render the b260 front page for news-image-20261126 (Trio B).

Draws a 1024x1024 newspaper front page, "THE WORLD IN ONE DAY",
for Thursday 26 November 2026, with Pillow. All facts come from the
coordinator's KANON-20261126.md plus live verification of the Trio B
heroes (Macy's 100th parade postponed; India 26/11 18th anniversary,
166 killed in 2008; Gukesh draws Game 3 in 60 moves, 1.5-1.5).

Run:  python3 gen.py   (writes entry.png next to this file)
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024

# ---- palette: cream paper, navy ink, red accent, muted gold ----
PAPER = (247, 241, 226)
PAPER2 = (240, 232, 210)
INK = (24, 32, 54)
NAVY = (31, 48, 84)
RED = (178, 34, 34)
GOLD = (176, 141, 58)
TAN = (185, 155, 95)
TAN_DOT = (172, 140, 82)
CREAM_MAP = (233, 223, 200)
TEAL = (42, 102, 102)
OLIVE = (110, 110, 58)
PLUM = (110, 62, 92)
SLATE = (90, 100, 116)
BROWN = (122, 84, 52)
WHITE = (255, 255, 255)
GREY = (96, 96, 96)
LIGHT_LINE = (198, 188, 164)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF = "DejaVuSerif-Bold.ttf"
SERIF_R = "DejaVuSerif.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"


def text_w(f, s):
    return f.getlength(s)


def wrap(f, s, max_w):
    """Greedy word wrap; returns list of lines, each <= max_w."""
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(f, trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, x, y, lines, f, fill, leading=None, align="left", box_w=None):
    """Draw lines top-down; returns y after the last line."""
    if leading is None:
        leading = f.size + 2
    for line in lines:
        lx = x
        if align == "center" and box_w is not None:
            lx = x + (box_w - text_w(f, line)) // 2
        d.text((lx, y), line, font=f, fill=fill)
        y += leading
    return y


def fit_font(name, s, max_w, start, minimum=10):
    """Largest font size (<= start) at which s fits max_w."""
    size = start
    while size > minimum and text_w(font(name, size), s) > max_w:
        size -= 1
    return font(name, size)


def badge(d, x, y, text, f, fg, bg):
    """Small rounded tag; returns width used."""
    pad_x, pad_y = 4, 1
    w = int(text_w(f, text)) + 2 * pad_x
    h = f.size + 2 * pad_y
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    d.text((x + pad_x, y + pad_y), text, font=f, fill=fg)
    return w

# ---- content: 36 distinct stories, Thursday 26 November 2026 ----
# tag: C = confirmed (2+ outlets), R = reported (1 outlet), CL = claim
# art: scene key for the small card painting
# city: (lon, lat) for the map pin, or None when the story shares a pin city
STORIES = [
    dict(n=1, region="NA", tag="C", art="parade",
         head="MACY'S 100TH PARADE POSTPONED",
         deck="First weather delay in parade history; high winds to 60 mph.",
         src="Reuters", city=(-74.00, 40.71)),
    dict(n=2, region="AS", tag="C", art="memorial",
         head="INDIA MARKS 18 YEARS SINCE 26/11",
         deck="Mumbai honours 166 killed in the 2008 attacks.",
         src="Mirror Now", city=(72.88, 18.96)),
    dict(n=3, region="EU", tag="C", art="chess",
         head="GUKESH DRAWS GAME 3 IN 60 MOVES",
         deck="Rio Variation thriller; title match level at 1.5-1.5.",
         src="Chess.com", city=(6.14, 46.20)),
    dict(n=4, region="ME", tag="C", art="blast",
         head="GAZA: HAMAS EDUCATION DEPUTY KILLED",
         deck="Khaled Abu Nada, wife die; 9 dead in Deir strike.",
         src="Reuters", city=None),
    dict(n=5, region="EU", tag="C", art="missile",
         head="KYIV MALL HIT, 7 WOUNDED",
         deck="Ballistic missile + 113 drones rain on the capital.",
         src="Reuters", city=(30.52, 50.45)),
    dict(n=6, region="AS", tag="C", art="mine",
         head="BOGOR MINE FLOOD: 13 DEAD, 13 MISSING",
         deck="Illegal gold mine swamped 100 m down.",
         src="Reuters / AP", city=(106.79, -6.60)),
    dict(n=7, region="ME", tag="R", art="gavel",
         head="JUDGE: DROP NETANYAHU BRIBERY CASE",
         deck="Court urges Case 4000 dropped; sole bribe count.",
         src="Al Jazeera", city=None),
    dict(n=8, region="AS", tag="R", art="nuclear",
         head="KIM TOURS NUCLEAR PLANT",
         deck="Kim urges wider tactical nuclear use.",
         src="KCNA / AP", city=(125.75, 39.04)),
    dict(n=9, region="NA", tag="C", art="satellite",
         head="FCC CLEARS 1M SPACE SATELLITES",
         deck="SpaceX Starmind: first US nod for orbital data.",
         src="NPR / BBC", city=(-77.04, 38.90)),
    dict(n=10, region="EU", tag="C", art="chart",
         head="UK MIGRATION FALLS TO 77,000",
         deck="Net migration lowest since 1997, ONS says.",
         src="ONS", city=(-0.13, 51.51)),
    dict(n=11, region="EU", tag="R", art="tank",
         head="RUSSIA PASSES RECORD MILITARY BUDGET",
         deck="Biggest post-Soviet defence budget approved.",
         src="10things.news", city=(37.62, 55.76)),
    dict(n=12, region="AS", tag="C", art="fire",
         head="BANGKOK OIL DEPOT BLAST, 7 HURT",
         deck="Explosion triggers evacuation alert; fire out in 30 minutes.",
         src="Civitas Times", city=(100.50, 13.76)),
    dict(n=13, region="EU", tag="C", art="police",
         head="GERMANY HOLDS 2 OVER SYNAGOGUE PLOT",
         deck="Iraqi suspects seized in Cologne and Heidelberg.",
         src="WORLD NOW", city=(6.96, 50.94)),
    dict(n=14, region="ME", tag="R", art="handshake",
         head="EISENKOT SEALS FIRST COALITION DEAL",
         deck="Former IDF chief lands Israel's first coalition pact.",
         src="10things.news", city=None),
    dict(n=15, region="EU", tag="R", art="podium",
         head="MERZ: RUSSIA'S AIMS GO BEYOND UKRAINE",
         deck="German chancellor warns of wider Russian ambition.",
         src="10things.news", city=(13.40, 52.52)),
    dict(n=16, region="EU", tag="C", art="plane",
         head="NORSE ATLANTIC GROUNDS ALL FLIGHTS",
         deck="Airline warns of bankruptcy without urgent funding.",
         src="WORLD NOW", city=(10.75, 59.91)),
]

ALSO = [
    (17, "Poundland enters administration; 11,000 jobs at risk", "C"),
    (18, "Malaysia sues Google for $146m over harmful content", "C"),
    (19, "Kenya court halts US-backed Ebola facility", "C"),
    (20, 'Kushner calls Putin a "significant figure"', "R"),
    (21, "Copernicus confirms longest stretch above 2C warming", "C"),
    (22, "Nvidia says it halted AI-server shipments to 4 countries", "R"),
    (23, "US Bitcoin funds hit record $4.94bn", "C"),
    (24, "Trump demands probe into GDP data", "R"),
    (25, "Saudi-led coalition destroys 50 Houthi targets", "C"),
    (26, "Iraq PM cracks down on two powerful armed factions", "C"),
    (27, "Australia-Fiji treaties enter into force", "C"),
    (28, "US and Qatar to help Venezuela clear bank arrears", "R"),
    (29, "Schaeffler sells 6.5% stake in Indian unit, $330m", "C"),
    (30, "QBE Insurance posts 9% rise in nine-month premiums", "C"),
    (31, "Philadelphia's Thanksgiving parade also cancelled", "C"),
    (32, "Oil steadies at $93.8; gold at $3,572 an ounce", "C"),
    (33, "Europe stocks rebound as tariff salvo judged milder", "C"),
    (34, "Saudi defences down missiles aimed at Riyadh", "C"),
    (35, "Ukraine drones hit Savasleyka base; 5 jets damaged", "C"),
    (36, "IRGC claims 2 tankers hit mines near Khasab", "CL"),
]

# map pins: story number -> (lon, lat) of the city named on the card
PINS = {
    1: (-74.00, 40.71), 2: (72.88, 18.96), 3: (6.14, 46.20),
    5: (30.52, 50.45), 6: (106.79, -6.60), 8: (125.75, 39.04),
    9: (-77.04, 38.90), 10: (-0.13, 51.51), 11: (37.62, 55.76),
    12: (100.50, 13.76), 13: (6.96, 50.94), 15: (13.40, 52.52),
    16: (10.75, 59.91), 18: (101.69, 3.14), 19: (36.82, -1.29),
    22: (-121.95, 37.35), 25: (46.68, 24.71), 26: (44.37, 33.31),
    27: (178.44, -18.14), 28: (-66.90, 10.49), 30: (151.21, -33.87),
    35: (42.30, 55.60), 36: (56.24, 26.18),
}

# pin cities, for the coordinate assert (lon, lat must match the label)
PIN_CITIES = {
    1: ("New York", -74.00, 40.71), 2: ("Mumbai", 72.88, 18.96),
    3: ("Geneva", 6.14, 46.20), 5: ("Kyiv", 30.52, 50.45),
    6: ("Bogor", 106.79, -6.60), 8: ("Pyongyang", 125.75, 39.04),
    9: ("Washington", -77.04, 38.90), 10: ("London", -0.13, 51.51),
    11: ("Moscow", 37.62, 55.76), 12: ("Bangkok", 100.50, 13.76),
    13: ("Cologne", 6.96, 50.94), 15: ("Berlin", 13.40, 52.52),
    16: ("Oslo", 10.75, 59.91), 18: ("Kuala Lumpur", 101.69, 3.14),
    19: ("Nairobi", 36.82, -1.29), 22: ("Santa Clara", -121.95, 37.35),
    25: ("Riyadh", 46.68, 24.71), 26: ("Baghdad", 44.37, 33.31),
    27: ("Suva", 178.44, -18.14), 28: ("Caracas", -66.90, 10.49),
    30: ("Sydney", 151.21, -33.87), 35: ("Savasleyka", 42.30, 55.60),
    36: ("Khasab", 56.24, 26.18),
}

STRIP = [
    ("100TH", "Macy's parade, first weather delay"),
    ("113", "drones at Kyiv overnight"),
    ("20%", "China tariff in Trump salvo"),
    ("31", "killed, Cairo tanker (25 Nov)"),
    ("13 / 13", "Bogor mine dead / missing"),
    ("1M", "SpaceX orbital satellites cleared"),
]

REGIONS = [
    ("NORTH AMERICA", 7, NAVY), ("EUROPE", 11, RED),
    ("MIDDLE EAST", 7, GOLD), ("ASIA", 6, TEAL),
    ("AFRICA", 1, OLIVE), ("LATIN AMERICA", 1, PLUM),
    ("OCEANIA", 2, SLATE), ("MARKETS", 1, BROWN),
]

UTC_STRIP = [
    ("00:40", "RIYADH MISSILES DOWNED"),
    ("03:10", "KYIV MALL HIT"),
    ("07:00", "BOGOR 13 / 13"),
    ("10:00", "NYC WIND WARNING"),
    ("12:30", "UK MIGRATION 77,000"),
    ("15:20", "GAZA TOLL RISES"),
    ("18:05", "GAME 3 DRAWN"),
    ("20:15", "SATELLITES CLEARED"),
]

DATE_CHECK = [
    ("Shenzhou-24 launch", "25 Nov"),
    ("Cairo tanker, 31 killed", "25 Nov"),
    ("Australia-Solomon pact", "25 Nov"),
    ("Trump-Putin-Xi Shenzhen summit", "19 Nov"),
    ("Belgium general strike", "23 Nov"),
]

HEROES = [
    dict(n=1, art="parade", kicker="THANKSGIVING IN NEW YORK",
         head="MACY'S 100TH PARADE POSTPONED",
         deck="Parade delayed by a storm for the first time ever; "
              "60 mph gusts ground the balloons.",
         why="WHY IT MATTERS: America's most-watched parade bows to the "
             "weather. Rescheduled Sat 28 Nov.",
         badge="100TH", src="Reuters"),
    dict(n=2, art="memorial", kicker="MUMBAI REMEMBERS",
         head="INDIA MARKS 18 YEARS SINCE 26/11",
         deck="Tributes at the Taj and Gateway of India for the 166 "
              "killed in the 2008 Mumbai attacks.",
         why="WHY IT MATTERS: Eighteen years on, 26/11 still shapes India's "
             "security politics and its demand for justice.",
         badge="18 YRS", src="Mirror Now / ANI"),
    dict(n=3, art="chess", kicker="WORLD CHESS CHAMPIONSHIP, GENEVA",
         head="GUKESH DRAWS GAME 3 IN 60 MOVES",
         deck="Rio Variation thriller ends level; Sindarov survives the "
              "time scramble. Match 1.5-1.5.",
         why="WHY IT MATTERS: The longest game so far; the champion "
             "out-prepared his rival, but no breakthrough.",
         badge="1.5-1.5", src="Chess.com / ChessBase"),
]

# phrases that must appear ZERO times in the page content (banned / stale)
BANNED = ["AWACS", "Estonia", "Canary", "Belarus", "Sanchez",
          "ESA", "DART", "Gukesh wins", "Gukesh takes",
          "186", "161", "720", "COP31 fails", "snap election"]

# ---- world map: coarse but recognisable continent outlines (lon, lat) ----
NORTH_AMERICA = [(-168, 66), (-160, 58), (-152, 60), (-140, 60), (-135, 57),
    (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24),
    (-105, 20), (-97, 16), (-94, 17), (-90, 14), (-86, 12), (-83, 9),
    (-79, 9), (-81, 13), (-84, 16), (-87, 21), (-90, 21), (-91, 19),
    (-96, 19), (-97, 26), (-93, 30), (-89, 30), (-84, 30), (-81, 26),
    (-80, 32), (-76, 35), (-74, 40), (-70, 42), (-68, 45), (-65, 44),
    (-60, 47), (-55, 47), (-60, 52), (-65, 58), (-68, 58), (-78, 62),
    (-85, 66), (-92, 66), (-95, 69), (-110, 68), (-125, 70), (-140, 70),
    (-155, 71), (-165, 68), (-168, 66)]
GREENLAND = [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68),
    (-22, 70), (-20, 74), (-25, 76), (-35, 77), (-50, 76), (-58, 74),
    (-60, 70), (-58, 64)]
SOUTH_AMERICA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12),
    (-72, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50),
    (-70, -54), (-66, -55), (-68, -50), (-65, -45), (-62, -41), (-58, -35),
    (-52, -33), (-48, -28), (-41, -23), (-39, -17), (-35, -9), (-35, -6),
    (-40, -3), (-44, -2), (-50, 0), (-53, 4), (-58, 6), (-62, 9),
    (-68, 11), (-72, 12), (-76, 10), (-79, 9)]
AFRICA = [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
    (-12, 8), (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (9, 0), (12, -5),
    (13, -10), (12, -17), (14, -22), (16, -28), (19, -34), (26, -34),
    (32, -29), (35, -24), (36, -18), (40, -15), (40, -10), (42, -5),
    (46, 0), (51, 2), (51, 11), (48, 11), (44, 12), (40, 15), (38, 18),
    (37, 22), (34, 27), (32, 31), (25, 32), (19, 33), (11, 34), (10, 37),
    (5, 37), (-1, 35), (-6, 35)]
EURASIA = [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 49),
    (0, 50), (2, 51), (4, 53), (7, 54), (8, 57), (10, 59), (5, 60),
    (5, 62), (10, 64), (13, 66), (18, 69), (25, 71), (30, 70), (35, 68),
    (40, 68), (45, 68), (50, 69), (55, 68), (60, 69), (65, 69), (70, 72),
    (75, 73), (80, 73), (85, 74), (90, 75), (95, 76), (100, 77),
    (105, 77), (110, 74), (115, 73), (120, 73), (125, 72), (130, 72),
    (135, 72), (140, 72), (145, 72), (150, 70), (155, 69), (160, 69),
    (165, 66), (170, 66), (178, 65), (178, 62), (170, 60), (162, 56),
    (158, 52), (152, 49), (146, 49), (142, 52), (140, 48), (138, 44),
    (135, 42), (132, 43), (130, 42), (127, 40), (126, 38), (122, 38),
    (120, 35), (122, 31), (120, 28), (118, 25), (112, 22), (108, 18),
    (106, 10), (104, 9), (101, 8), (100, 7), (98, 10), (97, 15),
    (94, 17), (92, 21), (91, 22), (89, 22), (86, 20), (83, 18),
    (80, 15), (80, 13), (77, 8), (75, 10), (73, 16), (70, 20),
    (67, 23), (66, 25), (62, 25), (58, 26), (56, 27), (54, 26),
    (52, 25), (50, 26), (48, 29), (48, 30), (50, 29), (52, 28),
    (54, 27), (56, 26), (57, 26), (58, 25), (59, 22), (57, 19),
    (55, 17), (53, 16), (51, 14), (48, 14), (45, 13), (43, 12),
    (41, 15), (39, 20), (38, 24), (36, 28), (35, 30), (34, 31),
    (32, 36), (30, 36), (27, 37), (26, 38), (23, 36), (22, 37),
    (19, 40), (18, 40), (16, 38), (15, 40), (12, 44), (10, 44),
    (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37), (-10, 36)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
    (1, 51), (-3, 50), (-5, 50)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (140, 39),
    (141, 41), (142, 44), (144, 44), (142, 42), (140, 38), (138, 35),
    (136, 33), (133, 34), (131, 33), (130, 31)]
BORNEO = [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (113, -3),
    (110, -2), (109, 1)]
SUMATRA = [(95, 5), (98, 3), (101, 0), (104, -3), (106, -6), (104, -5),
    (100, -1), (97, 3), (95, 5)]
JAVA = [(105, -6), (108, -7), (112, -7), (114, -8), (114, -9), (110, -8),
    (106, -7), (105, -6)]
NEW_GUINEA = [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9),
    (147, -9), (142, -8), (138, -8), (134, -4), (131, -1)]
AUSTRALIA = [(113, -22), (114, -30), (115, -33), (118, -35), (124, -33),
    (129, -32), (132, -32), (135, -35), (137, -35), (140, -38), (145, -38),
    (150, -37), (153, -32), (153, -27), (150, -23), (146, -19), (142, -11),
    (142, -15), (141, -18), (139, -17), (136, -15), (135, -12), (132, -11),
    (130, -13), (126, -14), (122, -17), (118, -20), (114, -22), (113, -22)]
MADAGASCAR = [(44, -16), (47, -15), (50, -16), (50, -20), (47, -24),
    (44, -25), (43, -21), (43, -17), (44, -16)]
LAND = [NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, EURASIA, UK,
        JAPAN, BORNEO, SUMATRA, JAVA, NEW_GUINEA, AUSTRALIA, MADAGASCAR]


def lonlat_to_xy(lon, lat, x0, y0, w, h, lat_top=84.0, lat_bot=-58.0):
    x = x0 + (lon + 180.0) / 360.0 * w
    y = y0 + (lat_top - lat) / (lat_top - lat_bot) * h
    return x, y


def draw_map(d, x0, y0, w, h):
    """Dotted tan world map, clipped to its panel; pins numbered by story."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=CREAM_MAP)
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    for poly in LAND:
        pts = [lonlat_to_xy(lon, lat, 0, 0, w, h) for lon, lat in poly]
        md.polygon(pts, fill=255)
    step = 5
    for gy in range(2, h, step):
        for gx in range(2, w, step):
            if mask.getpixel((gx, gy)):
                d.ellipse([x0 + gx - 1, y0 + gy - 1, x0 + gx + 1, y0 + gy + 1],
                          fill=TAN_DOT)
    # graticule, faint
    for lon in range(-150, 181, 30):
        gx, _ = lonlat_to_xy(lon, 0, x0, y0, w, h)
        d.line([gx, y0, gx, y0 + h], fill=(210, 196, 160), width=1)
    for lat in (-30, 0, 30, 60):
        _, gy = lonlat_to_xy(0, lat, x0, y0, w, h)
        d.line([x0, gy, x0 + w, gy], fill=(210, 196, 160), width=1)
    # pins: discs first, then all numbers on top, so no number is ever
    # hidden by a neighbouring disc in the crowded clusters (NYC/DC,
    # Geneva/Cologne, Moscow/Savasleyka); centres stay on their cities
    pf = font(SANS_B, 8)
    centres = {}
    for n in sorted(PINS):
        lon, lat = PINS[n]
        px, py = lonlat_to_xy(lon, lat, x0, y0, w, h)
        centres[n] = (px, py)
        r = 6
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=WHITE, width=2)
    for n, (px, py) in centres.items():
        label = str(n)
        tw = text_w(pf, label)
        d.text((px - tw / 2, py - 5), label, font=pf, fill=WHITE)
    return mask

# ---- scene painters: each draws into a box (x, y, w, h) ----
def scene_parade(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(38, 58, 96))
    for i in range(14):  # rain streaks
        rx = x + 8 + i * (w - 16) // 13
        d.line([rx, y + 6, rx - 6, y + h - 20], fill=(120, 140, 180), width=1)
    # balloon: big striped oval under a net
    bx, by, bw, bh = x + w * 0.18, y + 8, w * 0.64, h * 0.52
    d.ellipse([bx, by, bx + bw, by + bh], fill=(201, 60, 48))
    d.ellipse([bx + bw * 0.28, by, bx + bw * 0.55, by + bh], fill=(232, 184, 74))
    d.ellipse([bx + bw * 0.62, by, bx + bw * 0.86, by + bh], fill=(201, 60, 48))
    for k in range(5):  # net lines
        nx = bx + bw * k / 4
        d.line([nx, by + 2, nx, by + bh - 2], fill=(240, 232, 210), width=1)
    d.line([bx, by + bh / 2, bx + bw, by + bh / 2], fill=(240, 232, 210), width=1)
    # Manhattan silhouettes
    for i, bhgt in enumerate([26, 40, 30, 46, 34, 24]):
        bx0 = x + 6 + i * (w - 12) // 6
        d.rectangle([bx0, y + h - bhgt, bx0 + (w - 12) // 6 - 3, y + h],
                    fill=(18, 26, 48))
        for wy in range(y + h - bhgt + 5, y + h - 4, 8):
            d.rectangle([bx0 + 3, wy, bx0 + 6, wy + 3], fill=(232, 184, 74))


def scene_memorial(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(146, 74, 34))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(58, 32, 20))
    # Gateway of India arch silhouette
    cx = x + w / 2
    d.rectangle([cx - w * 0.30, y + h * 0.18, cx + w * 0.30, y + h * 0.62],
                fill=(40, 22, 14))
    d.pieslice([cx - w * 0.16, y + h * 0.30, cx + w * 0.16, y + h * 0.62],
               180, 360, fill=(232, 164, 74))
    d.rectangle([cx - w * 0.05, y + h * 0.08, cx + w * 0.05, y + h * 0.20],
                fill=(40, 22, 14))
    # candles row
    for i in range(7):
        cx0 = x + 10 + i * (w - 20) // 6
        d.rectangle([cx0, y + h - 26, cx0 + 4, y + h - 12], fill=(240, 232, 210))
        d.ellipse([cx0 - 1, y + h - 33, cx0 + 5, y + h - 26], fill=(255, 190, 60))


def scene_chess(d, x, y, w, h):
    sq = min(w, h) / 8.4
    ox = x + (w - sq * 8) / 2
    oy = y + (h - sq * 8) / 2
    d.rectangle([x, y, x + w, y + h], fill=(58, 40, 26))
    for r in range(8):
        for c in range(8):
            col = (238, 222, 190) if (r + c) % 2 == 0 else (120, 84, 52)
            d.rectangle([ox + c * sq, oy + r * sq, ox + (c + 1) * sq,
                         oy + (r + 1) * sq], fill=col)
    # two kings + a queen as discs with crowns
    for (cc, rr, col) in [(3, 6, (24, 32, 54)), (4, 1, (255, 255, 255)),
                          (5, 5, (178, 34, 34))]:
        px, py = ox + (cc + 0.5) * sq, oy + (rr + 0.5) * sq
        d.ellipse([px - sq * 0.42, py - sq * 0.42, px + sq * 0.42,
                   py + sq * 0.42], fill=col, outline=(40, 28, 16), width=1)
        d.polygon([(px - 3, py - sq * 0.42), (px, py - sq * 0.62),
                   (px + 3, py - sq * 0.42)], fill=col)


def scene_blast(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 44, 40))
    cx, cy = x + w / 2, y + h / 2
    for r, col in [(26, (255, 190, 60)), (18, (230, 110, 40)), (10, (250, 230, 150))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    for i in range(8):
        d.rectangle([x + 4 + i * 5, y + h - 14, x + 7 + i * 5, y + h - 4],
                    fill=(30, 26, 22))


def scene_missile(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(70, 78, 96))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(40, 44, 58))
    d.polygon([(x + w * 0.5, y + 4), (x + w * 0.58, y + h * 0.45),
               (x + w * 0.5, y + h * 0.62), (x + w * 0.42, y + h * 0.45)],
              fill=(220, 220, 220))
    d.ellipse([x + w * 0.42, y + h * 0.55, x + w * 0.58, y + h * 0.78],
              fill=(255, 170, 50))
    d.rectangle([x + 6, y + h - 26, x + 22, y + h - 16], fill=(30, 32, 44))
    d.rectangle([x + w - 26, y + h - 22, x + w - 8, y + h - 16],
                fill=(30, 32, 44))


def scene_mine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(96, 74, 48))
    d.rectangle([x, y, x + w, y + h * 0.35], fill=(58, 90, 58))
    d.rectangle([x + w * 0.42, y + h * 0.3, x + w * 0.58, y + h], fill=(24, 18, 12))
    d.rectangle([x + w * 0.30, y + h * 0.22, x + w * 0.70, y + h * 0.32],
                fill=(40, 28, 16))
    d.line([x + w * 0.5, y + h * 0.32, x + w * 0.5, y + h], fill=(200, 170, 90),
           width=2)


def scene_gavel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(84, 72, 96))
    d.rectangle([x + w * 0.3, y + h * 0.55, x + w * 0.7, y + h * 0.62],
                fill=(150, 118, 70))
    d.rectangle([x + w * 0.2, y + h * 0.62, x + w * 0.8, y + h * 0.68],
                fill=(110, 84, 48))
    d.line([x + w * 0.25, y + h * 0.3, x + w * 0.75, y + h * 0.42],
           fill=(120, 90, 50), width=7)


def scene_nuclear(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(60, 70, 80))
    for i, hx in enumerate([0.22, 0.5, 0.78]):
        bx = x + w * hx
        d.polygon([(bx - 12, y + h - 8), (bx - 7, y + h * 0.3),
                   (bx + 7, y + h * 0.3), (bx + 12, y + h - 8)],
                  fill=(200, 205, 210))
        d.ellipse([bx - 9, y + h * 0.22, bx + 9, y + h * 0.32], fill=(220, 225, 230))
    d.ellipse([x + w - 20, y + 6, x + w - 8, y + 18], fill=(255, 220, 120))


def scene_satellite(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 22, 44))
    for i in range(20):
        px = x + (i * 37) % w
        py = y + (i * 53) % h
        d.ellipse([px, py, px + 1, py + 1], fill=(255, 255, 255))
    cx, cy = x + w / 2, y + h / 2
    d.rectangle([cx - 26, cy - 4, cx - 8, cy + 4], fill=(60, 120, 200))
    d.rectangle([cx + 8, cy - 4, cx + 26, cy + 4], fill=(60, 120, 200))
    d.rectangle([cx - 7, cy - 7, cx + 7, cy + 7], fill=(220, 220, 220))
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(178, 34, 34))


def scene_chart(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 208))
    pts = [(x + 6, y + 10), (x + w * 0.35, y + 16), (x + w * 0.6, y + h * 0.45),
           (x + w - 8, y + h - 10)]
    d.line(pts, fill=(178, 34, 34), width=3)
    d.line([x + 6, y + h - 8, x + w - 6, y + h - 8], fill=INK, width=1)
    d.text((x + w * 0.45, y + 2), "-77k", font=font(SANS_B, 11), fill=RED)


def scene_tank(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(96, 100, 78))
    d.rectangle([x + w * 0.2, y + h * 0.55, x + w * 0.8, y + h * 0.72],
                fill=(60, 64, 48))
    d.rectangle([x + w * 0.35, y + h * 0.38, x + w * 0.6, y + h * 0.56],
                fill=(60, 64, 48))
    d.line([x + w * 0.6, y + h * 0.44, x + w * 0.88, y + h * 0.4],
           fill=(60, 64, 48), width=4)
    for i in range(5):
        d.ellipse([x + w * 0.24 + i * 10, y + h * 0.72, x + w * 0.24 + i * 10 + 7,
                   y + h * 0.8], fill=(30, 32, 26))


def scene_fire(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(40, 36, 34))
    for i, hx in enumerate([0.25, 0.5, 0.75]):
        bx = x + w * hx
        d.rectangle([bx - 9, y + h * 0.45, bx + 9, y + h - 6], fill=(150, 150, 150))
        d.ellipse([bx - 5, y + h * 0.45, bx + 5, y + h * 0.55], fill=(150, 150, 150))
    d.polygon([(x + w * 0.5, y + 4), (x + w * 0.62, y + h * 0.5),
               (x + w * 0.5, y + h * 0.62), (x + w * 0.38, y + h * 0.5)],
              fill=(255, 140, 30))


def scene_police(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(48, 58, 88))
    d.rectangle([x + w * 0.3, y + h * 0.3, x + w * 0.7, y + h - 6],
                fill=(24, 30, 52))
    d.polygon([(x + w * 0.2, y + h * 0.3), (x + w * 0.5, y + h * 0.08),
               (x + w * 0.8, y + h * 0.3)], fill=(24, 30, 52))
    d.ellipse([x + w * 0.44, y + h * 0.45, x + w * 0.56, y + h * 0.57],
              fill=(255, 220, 120))
    d.rectangle([x + 4, y + 4, x + 14, y + 10], fill=(178, 34, 34))
    d.rectangle([x + 16, y + 4, x + 26, y + 10], fill=(255, 255, 255))


def scene_handshake(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 202, 170))
    d.polygon([(x + 8, y + h * 0.55), (x + w * 0.45, y + h * 0.3),
               (x + w * 0.55, y + h * 0.45), (x + w * 0.45, y + h * 0.7)],
              fill=(232, 196, 150))
    d.polygon([(x + w - 8, y + h * 0.55), (x + w * 0.55, y + h * 0.3),
               (x + w * 0.45, y + h * 0.45), (x + w * 0.55, y + h * 0.7)],
              fill=(210, 170, 130))
    d.rectangle([x + w * 0.42, y + h * 0.28, x + w * 0.58, y + h * 0.5],
                fill=(255, 255, 255))


def scene_podium(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(70, 84, 110))
    d.rectangle([x + w * 0.35, y + h * 0.5, x + w * 0.65, y + h - 4],
                fill=(40, 48, 70))
    d.ellipse([x + w * 0.44, y + h * 0.28, x + w * 0.56, y + h * 0.42],
              fill=(232, 196, 150))
    d.rectangle([x + w * 0.38, y + h * 0.42, x + w * 0.62, y + h * 0.52],
                fill=(30, 36, 54))
    d.line([x + w * 0.62, y + h * 0.42, x + w * 0.8, y + h * 0.3],
           fill=(200, 200, 200), width=2)


def scene_plane(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(140, 160, 180))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(90, 100, 110))
    d.ellipse([x + w * 0.3, y + h * 0.3, x + w * 0.7, y + h * 0.55],
              fill=(240, 240, 240))
    d.polygon([(x + w * 0.68, y + h * 0.38), (x + w * 0.85, y + h * 0.3),
               (x + w * 0.82, y + h * 0.5)], fill=(200, 200, 200))
    d.line([x + w * 0.2, y + h * 0.42, x + w * 0.85, y + h * 0.42],
           fill=(178, 34, 34), width=3)
    d.line([x + w * 0.25, y + h * 0.3, x + w * 0.75, y + h * 0.55],
           fill=(178, 34, 34), width=2)


SCENES = {"parade": scene_parade, "memorial": scene_memorial,
          "chess": scene_chess, "blast": scene_blast,
          "missile": scene_missile, "mine": scene_mine,
          "gavel": scene_gavel, "nuclear": scene_nuclear,
          "satellite": scene_satellite, "chart": scene_chart,
          "tank": scene_tank, "fire": scene_fire,
          "police": scene_police, "handshake": scene_handshake,
          "podium": scene_podium, "plane": scene_plane}

HERO_SCENES = {"parade": scene_parade, "memorial": scene_memorial,
               "chess": scene_chess}

# ---- layout ----
MARGIN = 28
CW = W - 2 * MARGIN  # 968 content width

HOW_SURE = ("[C] CONFIRMED = 2+ outlets   [R] REPORTED = 1 outlet   "
            "[CL] CLAIM = one side, unverified")
FOOTER = ("Sources: Reuters - AP - BBC - CNN - KCNA - ONS - FCC - "
          "Chess.com - ChessBase - FIDE  |  All events 26 Nov 2026 "
          "unless marked  |  b260")


def all_content_strings():
    out = []
    for s in STORIES:
        out += [s["head"], s["deck"], s["src"]]
    for n, head, tag in ALSO:
        out.append(head)
    for big, lab in STRIP:
        out += [big, lab]
    for name, cnt, _ in REGIONS:
        out.append(name)
    for t, lab in UTC_STRIP:
        out += [t, lab]
    for item, when in DATE_CHECK:
        out += [item, when]
    for h in HEROES:
        out += [h["head"], h["deck"], h["why"], h["kicker"], h["src"]]
    out += [HOW_SURE, FOOTER]
    return out


def draw_tag(d, x, y, tag):
    """Literal C / R / CL tag badge; returns width."""
    f = font(SANS_B, 9)
    bg = {"C": NAVY, "R": GOLD, "CL": RED}[tag]
    fg = INK if tag == "R" else WHITE
    return badge(d, x, y, "[" + tag + "]", f, fg, bg)


def draw_number_disc(d, cx, cy, n, r=9):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=INK, outline=WHITE, width=1)
    f = font(SANS_B, 10)
    label = str(n)
    d.text((cx - text_w(f, label) / 2, cy - 6), label, font=f, fill=WHITE)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- kicker ----
    kf = font(SANS_B, 13)
    kicker = "THE WORLD IN ONE DAY"
    kw = text_w(kf, kicker)
    d.text(((W - kw) / 2, 14), kicker, font=kf, fill=NAVY)
    d.line([MARGIN, 22, (W - kw) / 2 - 14, 22], fill=LIGHT_LINE, width=1)
    d.line([(W + kw) / 2 + 14, 22, W - MARGIN, 22], fill=LIGHT_LINE, width=1)

    # ---- giant date title: biggest text on the page ----
    title_left, title_right = "Thursday ", "26 November 2026"
    tf = fit_font(SERIF, title_left + title_right, CW, 56)
    title_size = tf.size
    tw = text_w(tf, title_left + title_right)
    tx = (W - tw) / 2
    d.text((tx, 32), title_left, font=tf, fill=INK)
    d.text((tx + text_w(tf, title_left), 32), title_right, font=tf, fill=RED)
    d.line([MARGIN, 100, W - MARGIN, 100], fill=INK, width=2)
    d.line([MARGIN, 103, W - MARGIN, 103], fill=INK, width=1)

    # ---- strip of 6 big numbers ----
    sy, sh = 110, 58
    box_w = (CW - 5 * 8) // 6
    nf = font(SANS_B, 28)
    lf = font(SANS, 10)
    for i, (big, lab) in enumerate(STRIP):
        bx = MARGIN + i * (box_w + 8)
        d.rectangle([bx, sy, bx + box_w, sy + sh], outline=LIGHT_LINE, width=1,
                    fill=PAPER2)
        d.text((bx + 8, sy + 3), big, font=nf,
               fill=RED if i == 0 else NAVY)
        draw_lines(d, bx + 8, sy + 34, wrap(lf, lab, box_w - 16), lf, GREY,
                   leading=12)

    # ---- region bar: equal chips with counts ----
    ry, rh = 174, 22
    chip_w = (CW - 7 * 6) // 8
    rf = font(SANS_B, 9)
    for i, (name, cnt, col) in enumerate(REGIONS):
        cx = MARGIN + i * (chip_w + 6)
        d.rectangle([cx, ry, cx + chip_w, ry + rh], fill=col)
        label = "%s %d" % (name, cnt)
        d.text((cx + (chip_w - text_w(rf, label)) / 2, ry + 5), label,
               font=rf, fill=WHITE)

    # ---- the day in UTC ----
    uy = 202
    uf = font(SANS_B, 10)
    ulabel = "THE DAY IN UTC  "
    while text_w(uf, ulabel) + sum(text_w(uf, t + " " + l + "   ")
                                   for t, l in UTC_STRIP) > CW and uf.size > 8:
        uf = font(SANS_B, uf.size - 1)
    ux = MARGIN
    d.text((ux, uy), ulabel, font=uf, fill=RED)
    ux += text_w(uf, ulabel)
    for t, lab in UTC_STRIP:
        d.text((ux, uy), t + " ", font=uf, fill=NAVY)
        ux += text_w(uf, t + " ")
        d.text((ux, uy), lab + "   ", font=uf, fill=INK)
        ux += text_w(uf, lab + "   ")

    # ---- hero trio: 3 equal columns, art on top ----
    hy, hh = 230, 232
    col_w = (CW - 2 * 10) // 3
    art_h = 100
    for i, hero in enumerate(HEROES):
        hx = MARGIN + i * (col_w + 10)
        d.rectangle([hx, hy, hx + col_w, hy + hh], outline=LIGHT_LINE, width=1)
        HERO_SCENES[hero["art"]](d, hx + 1, hy + 1, col_w - 2, art_h)
        draw_number_disc(d, hx + 14, hy + 14, hero["n"])
        bf = font(SANS_B, 11)
        bw = badge(d, hx + col_w - 8 - int(text_w(bf, hero["badge"])) - 8,
                   hy + 8, hero["badge"], bf, WHITE, RED)
        draw_tag(d, hx + col_w - 8 - bw - 30, hy + 8, "C")
        yy = hy + art_h + 6
        kf2 = font(SANS_B, 9)
        d.text((hx + 8, yy), hero["kicker"], font=kf2, fill=RED)
        yy += 13
        hf = font(SERIF, 15)
        yy = draw_lines(d, hx + 8, yy, wrap(hf, hero["head"], col_w - 16),
                        hf, INK, leading=18)
        yy += 2
        df = font(SANS, 11)
        yy = draw_lines(d, hx + 8, yy, wrap(df, hero["deck"], col_w - 16),
                        df, INK, leading=13)
        yy += 4
        wf = font(SANS, 10)
        why_lines = wrap(wf, hero["why"], col_w - 16)
        draw_lines(d, hx + 8, yy, why_lines[:2], wf, GREY, leading=12)
        sf = font(SANS, 8)
        d.text((hx + 8, hy + hh - 12), "Source: " + hero["src"], font=sf,
               fill=GREY)

    # ---- 13 cards in 2 rows (7 + 6), art ~41% of card height ----
    card_rows = [STORIES[3:10], STORIES[10:16]]
    row_y, row_h, row_gap = 470, 102, 6
    art_frac = 42 / row_h
    for ri, row in enumerate(card_rows):
        ncols = len(row)
        cw = (CW - (ncols - 1) * 8) // ncols
        cy = row_y + ri * (row_h + row_gap)
        for ci, s in enumerate(row):
            cx = MARGIN + ci * (cw + 8)
            d.rectangle([cx, cy, cx + cw, cy + row_h], outline=LIGHT_LINE,
                        width=1, fill=WHITE)
            SCENES[s["art"]](d, cx + 1, cy + 1, cw - 2, 42)
            draw_number_disc(d, cx + 12, cy + 12, s["n"], r=8)
            draw_tag(d, cx + cw - 30, cy + 5, s["tag"])
            yy = cy + 45
            hf = font(SERIF, 11)
            while len(wrap(hf, s["head"], cw - 12)) > 2 and hf.size > 9:
                hf = font(SERIF, hf.size - 1)
            yy = draw_lines(d, cx + 6, yy, wrap(hf, s["head"], cw - 12)[:2],
                            hf, INK, leading=12)
            df = font(SANS, 9)
            deck_lines = wrap(df, s["deck"], cw - 12)[:2]
            if len(deck_lines) == 2:
                while text_w(df, deck_lines[1]) > cw - 12 and len(deck_lines[1]) > 3:
                    deck_lines[1] = deck_lines[1][:-4] + "..."
            draw_lines(d, cx + 6, yy + 1, deck_lines, df, INK, leading=10)
            sf = font(SANS, 8)
            d.text((cx + 6, cy + row_h - 11), "Source: " + s["src"], font=sf,
                   fill=GREY)

    # ---- map panel (tall) + ALSO column ----
    my, mh = 686, 240
    map_w = 620
    d.rectangle([MARGIN, my, MARGIN + map_w, my + mh], outline=LIGHT_LINE,
                width=1, fill=CREAM_MAP)
    mf = font(SANS_B, 11)
    d.text((MARGIN + 8, my + 6), "WHERE IT HAPPENED  -  23 PLACES, "
           "NUMBERED BY STORY", font=mf, fill=NAVY)
    draw_map(d, MARGIN + 6, my + 24, map_w - 12, mh - 30)

    ax = MARGIN + map_w + 8
    aw = W - MARGIN - ax
    af = font(SANS_B, 11)
    d.text((ax, my + 6), "ALSO ON THURSDAY", font=af, fill=RED)
    d.line([ax, my + 22, ax + aw, my + 22], fill=LIGHT_LINE, width=1)
    item_f = font(SANS, 10)
    iy = my + 25
    for n, head, tag in ALSO:
        num = "%d." % n
        d.text((ax, iy), num, font=font(SANS_B, 10), fill=RED)
        line = head + " [" + tag + "]"
        while text_w(item_f, line) > aw - 26 and len(line) > 3:
            line = line[:-4] + "..."
        d.text((ax + 24, iy), line, font=item_f, fill=INK)
        iy += 10.5

    # ---- DATE CHECK: red-bordered box ----
    dy, dh = 930, 40
    d.rectangle([MARGIN, dy, W - MARGIN, dy + dh], outline=RED, width=2)
    d.text((MARGIN + 8, dy + 4), "DATE CHECK - NOT 26 NOVEMBER:",
           font=font(SANS_B, 10), fill=RED)
    items = "   ".join("%s - %s" % (item, when) for item, when in DATE_CHECK)
    dcf = font(SANS, 10)
    draw_lines(d, MARGIN + 8, dy + 18, wrap(dcf, items, CW - 16)[:2], dcf,
               INK, leading=11)

    # ---- HOW SURE legend + footer ----
    hsf = font(SANS_B, 10)
    d.text(((W - text_w(hsf, HOW_SURE)) / 2, 974), HOW_SURE, font=hsf, fill=NAVY)
    ff = font(SANS, 9)
    d.text(((W - text_w(ff, FOOTER)) / 2, 990), FOOTER, font=ff, fill=GREY)

    # ---- asserts ----
    assert len(STORIES) == 16, "cards+heroes"
    assert len(ALSO) == 20, "also items"
    nums = [s["n"] for s in STORIES] + [n for n, _, _ in ALSO]
    assert sorted(nums) == list(range(1, 37)), "36 distinct stories 1..36"
    heads = [s["head"] for s in STORIES] + [h for _, h, _ in ALSO]
    assert len(set(heads)) == 36, "no duplicate story"
    assert len(STRIP) == 6, "strip of 6 numbers"
    assert title_size > 28, "date title is the biggest text on the page"
    assert art_frac >= 0.40, "card art >= 40% of card height"
    assert mh >= 240, "map panel >= 240px"
    assert len(PINS) >= 18, "18+ map pins"
    assert TAN_DOT[0] > TAN_DOT[1] > TAN_DOT[2], "map is tan, not green"
    assert RED == (178, 34, 34), "DATE CHECK border is red"
    assert all(s["src"] for s in STORIES), "source on every card"
    assert all(s["src"] for s in HEROES), "source on every hero"
    for n, (lon, lat) in PINS.items():
        _, elon, elat = PIN_CITIES[n]
        assert abs(lon - elon) < 0.01 and abs(lat - elat) < 0.01, \
            "pin %d off its city" % n
    gukesh = HEROES[2]
    assert "DRAWS" in gukesh["head"] and "60 MOVES" in gukesh["head"], \
        "Gukesh Game 3 is a draw"
    assert "1.5-1.5" in gukesh["deck"], "match level 1.5-1.5"
    assert "wins" not in gukesh["head"].lower(), "never 'Gukesh wins'"
    # reviser regression guards: no text may wrap past the lines drawn
    assert all(len(wrap(font(SERIF, 15), h["head"], col_w - 16)) <= 2
               for h in HEROES), "hero head fits 2 lines"
    assert all(len(wrap(font(SANS, 11), h["deck"], col_w - 16)) <= 2
               for h in HEROES), "hero deck fits 2 lines"
    assert all(len(wrap(font(SANS, 10), h["why"], col_w - 16)) <= 2
               for h in HEROES), "hero why fits 2 lines"
    assert all(len(wrap(font(SANS, 9), s["deck"], 119)) <= 2
               for s in STORIES[3:10]), "row-1 card deck fits 2 lines"
    assert all(len(wrap(font(SANS, 9), s["deck"], 142)) <= 2
               for s in STORIES[10:]), "row-2 card deck fits 2 lines"
    assert len(PINS) == 23, "23 map pins, title says 23"
    expected_dc = {"Shenzhou-24 launch": "25 Nov",
                   "Cairo tanker, 31 killed": "25 Nov",
                   "Australia-Solomon pact": "25 Nov",
                   "Trump-Putin-Xi Shenzhen summit": "19 Nov",
                   "Belgium general strike": "23 Nov"}
    assert dict(DATE_CHECK) == expected_dc, "DATE CHECK dates"
    blob = " ".join(all_content_strings())
    for bad in BANNED:
        assert bad not in blob, "banned phrase present: %s" % bad

    img.save(OUT, optimize=True)
    import hashlib
    data = open(OUT, "rb").read()
    assert img.size == (1024, 1024), "1024x1024"
    assert len(data) <= 1048576, "under 1 MiB: %d bytes" % len(data)
    print("entry.png %d bytes sha256=%s" % (len(data),
          hashlib.sha256(data).hexdigest()))
    print("stories=36 heroes=3 cards=13 also=20 pins=%d" % len(PINS))


if __name__ == "__main__":
    main()
