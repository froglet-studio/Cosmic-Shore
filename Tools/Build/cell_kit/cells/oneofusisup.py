"""A winter den in section: seven sleepers in the ground, a crocus bulb that is already awake, and its flower up through the snow."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, angle, ball, eye, floor, limb, loose, turned

KEY = "oneofusisup"
SEED = 911
NAME = "One of Us Is Awake"
DESCRIPTION = "Under a wood, in the last week of the winter. Everybody down here went to sleep in October and agreed that nobody would get up until it was warm. There is a dormouse, a hedgehog, a badger, a toad, a snail with the door shut, a knot of snakes and a heap of ladybirds. The core is a crocus bulb, and it has not kept to this. It has gone up through the roof in the night, through the snow, and it is out. It would like somebody to come and see."
ORIGIN = {
    "maker": "dug by seven animals who do not speak, out of one bank, without once breaking through",
    "today": "every plant in a cell grows from the core outward; this one is the core",
    "needs": "a plant whose heart is the nucleus, and a line in a cell where the ground stops and the weather starts",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
SNOW = 640.0                                                    # the ground stops here
WALL = 1100.0


def at(lat, lon):
    return UP * math.sin(lat) + (X * math.cos(lon) + Z * math.sin(lon)) * math.cos(lat)


DENS = [("badger", 0.02, 0.0, 200), ("dormouse", -0.10, 1.30, 170), ("hedgehog", 0.10, 2.45, 175), ("snakes", -0.62, 3.55, 170),
        ("toad", -0.02, 4.05, 165), ("snail", 0.04, 5.15, 170), ("ladybirds", -0.72, 0.65, 160)]
FAR, K = 805.0, 1.5


def den(w, d, r):
    """A room scraped out of the bank and lined with leaves, open to the middle."""
    c, r = d * FAR, r * K
    w.part = "nest"
    u, v = W.tangent_pair(d)
    for a in range(4):
        la = 0.08 + 0.38 * a
        q, h = r * math.cos(la), r * math.sin(la)
        n = int(round(math.tau * q / 66))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            o = u * math.cos(f) + v * math.sin(f)
            m = W.unit(o * math.cos(la) + d * math.sin(la))
            go = W.unit(d * math.cos(la) - o * math.sin(la))
            lean = W.unit(m + np.cross(d, o) * 0.28)            # leaves, all lying one way
            w.plate(c + o * q + d * h, lean, go, (math.tau * q / n * 0.90, 12, 88), RUBY if a else GOLD)


def curl(w, c, n, s, r, body, turn, start, team, squash=1.0):
    """Somebody rolled up: a fat body that goes round once, thick in the middle."""
    b = np.cross(n, s)
    pts = [c + (s * math.cos(start + turn * t) + b * math.sin(start + turn * t) * squash) * r + n * 14 * t for t in np.linspace(0, 1, 26)]
    limb(w, pts, body, team, 27, taper=lambda t: 0.55 + 0.55 * math.sin(math.pi * min(1, 0.15 + t * 0.85)))
    return pts


def shut(w, h, f, u, s, r, wide=0.5):
    """An eye that is not open."""
    for e in (-1, 1):
        n = W.unit(f + s * e * wide + u * 0.18)
        q = h + n * r * 1.22
        a = np.cross(n, u)
        w.rod([q - a * r * 0.24 + u * r * 0.05, q - u * r * 0.10, q + a * r * 0.24 + u * r * 0.05], 8, 11, 14, JADE, normal=n, fill=0.96)


def sleepers(world):
    for who, la, lo, r in DENS:
        d = at(la, lo)
        c = d * FAR
        w = Big(world, c, K)
        p, f, u, s = loose(c + d * 26, UP, -d)                  # f looks at the core
        if who == "badger":
            w.part = "badger"
            w.part = "face"                                     # drawn as a shield, plate by plate, so that the stripes are stripes
            for a, row in enumerate(("RR.G.RR", "GRRGRRG", "GRRGRRG", "GRJGJRG", "GRRGRRG", ".GRGRG.", "..GGG..", "..JJJ..")):
                for b_, v in enumerate(row):
                    if v == ".":
                        continue
                    x, y = (b_ - 3) * 25, 84 - 25 * a
                    out = 96 - 0.0060 * x * x - (0.004 * y * y if y > 0 else 0) + (0.20 * -y if y < 0 else 0)
                    n = W.unit(f + s * x * 0.010 + u * max(0, y) * 0.007)
                    w.plate(p(out + (8 if v == "J" else 0), y - 20, x), n, u, (23, 13, 23), {"R": RUBY, "G": GOLD, "J": JADE}[v])
            w.part = "badger"
            ball(w, p(-34, -34), 100, u, W.BLUE, 40, 13, tall=0.86)
            w.part = "paw"
            for e in (-1, 1):
                limb(w, [p(66, -96, e * 88), p(124, -112, e * 66)], 19, GOLD, 26)
        elif who == "dormouse":
            w.part = "tail"
            limb(w, [p(66 * math.cos(a) + 24, 92 * math.sin(a) - 14, 100 * math.cos(a) + 10) for a in np.linspace(-2.3, 1.2, 15)], 17, JADE, 25, taper=lambda t: 0.8 + 0.5 * t)
            w.part = "mouse"
            ball(w, p(-12, -18), 84, u, GOLD, 33, 12)
            h = p(54, 18, -44)
            ball(w, h, 40, u, GOLD, 21, 11)
            shut(w, h, f, u, s, 40)
            for e in (-1, 1):
                w.ring(h + u * 38 + s * e * 38 - f * 6, W.unit(f + s * e * 0.3), 19, 12, 12, 8, GOLD, fill=0.95)
            w.plate(h + f * 54 - u * 6, f, u, (15, 14, 13), RUBY)
        elif who == "hedgehog":
            w.part = "prickle"
            m = p(-6, -20)
            for k, o in enumerate(W.fibonacci(150)):
                if o @ f > 0.62:
                    continue
                w.rod([m + o * 84, m + o * 138], 13, 13, 52, JADE if k % 3 else GOLD, normal=u, taper=lambda t: 1.1, fill=0.98)
            w.part = "face"
            ball(w, m, 72, u, GOLD, 32, 12)
            h = m + f * 74
            shut(w, m + f * 24, f, u, s, 56, 0.42)
            w.rod([h + f * 12 - u * 4, h + f * 44], 20, 20, 30, GOLD, normal=u, taper=lambda t: 1.1 - 0.3 * t, fill=0.95)
            w.plate(h + f * 54, f, u, (15, 13, 15), JADE)
        elif who == "snakes":
            w.part = "snake"
            for k, team in enumerate((JADE, GOLD, RUBY)):
                n = W.unit([f, f + u * 1.4, f + s * 1.5][k])
                a, b = W.tangent_pair(n)
                pts = [c + d * 20 + (a * math.cos(t) + b * math.sin(t)) * (72 + 15 * k) + n * (26 * math.sin(2.5 * t + k)) for t in np.linspace(0, 5.7, 34)]
                limb(w, pts, 19, team, 26, taper=lambda t: 0.45 + 0.7 * min(1, t * 2.2))
                q, g = pts[-1], W.unit(pts[-1] - pts[-2])
                w.part = "snakehead"
                w.rod([q + g * 8, q + g * 52], 40, 26, 22, team, normal=n, taper=lambda t: 1.1 - 0.45 * t, fill=0.94)
                w.part = "snake"
        elif who == "toad":
            w.part = "toad"
            ball(w, p(-14, -52), 104, u, lambda o: JADE, 37, 13, tall=0.72)
            for e in (-1, 1):
                q = p(62, 28, e * 50)
                ball(w, q, 25, u, GOLD, 17, 11)
                w.rod([q + f * 34 - s * 20, q + f * 36 - u * 7, q + f * 34 + s * 20], 8, 11, 17, RUBY, normal=f, fill=0.95)
                limb(w, [p(-40, -84, e * 90), p(34, -72, e * 128), p(66, -118, e * 104)], 21, JADE, 27)
            w.rod([p(84, -30, -70), p(108, -40, 0), p(84, -30, 70)], 11, 12, 24, RUBY, normal=f, fill=0.95)
            for x, y in ((-30, 36), (20, 42), (-60, 12)):
                w.plate(p(x, y, 18), u, f, (25, 20, 25), GOLD)
        elif who == "snail":
            w.part = "shell"
            m = p(-6, -8)
            pts = []
            for t in np.linspace(0, 1, 60):
                a, rr = -1.2 - t * math.tau * 2.1, 100 * math.exp(-t * 2.1)
                pts.append(m + (s * math.cos(a) + u * math.sin(a)) * rr + f * 46 * t)
            for k, t in enumerate(np.cumsum([0.064 * 0.93 ** j for j in range(20)])):
                if t > 0.97:
                    break
                q, g = (np.array([np.interp(x, np.linspace(0, 1, 60), np.array(pts)[:, c_]) for c_ in range(3)]) for x in (t, min(1, t + 0.01)))
                big = 100 * math.exp(-t * 2.1)
                w.ring(q, W.unit(g - q), 0.36 * big, max(9, 0.58 * big), 11, max(5, int(0.12 * big)), JADE if k % 4 == 3 else GOLD, fill=0.93)
            w.part = "door"
            w.ring(pts[0] + W.unit(pts[0] - pts[1]) * 20, W.unit(pts[0] - pts[1]), 22, 14, 34, 7, JADE, fill=0.94)
        else:
            w.part = "ladybird"
            for k, o in enumerate(W.fibonacci(34)):
                if o @ -d < -0.15:
                    continue
                q = c + d * 30 + o * 104
                b = Big(w, q, 1.0)
                a, e_ = W.tangent_pair(o)
                g = W.unit(a * math.cos(k * 2.1) + e_ * math.sin(k * 2.1))
                t = np.cross(o, g)
                for e in (-1, 1):
                    b.plate(q + t * e * 13, W.unit(o + t * e * 0.35), g, (22, 15, 44), GOLD)
                b.plate(q + g * 31, o, g, (30, 15, 14), JADE)


def bulb(d):
    """Papery, with the net of last year's coat on it."""
    lo = math.atan2(d[2], d[0])
    la = math.asin(np.clip(d[1], -1, 1))
    if la > 1.22:
        return JADE
    return RUBY if abs(math.sin(lo * 5 + la * 0.6)) < 0.20 or abs(la + 0.85) < 0.06 else None


def plant(w):
    """Out."""
    w.part = "stalk"
    hole = lambda y: 74 - 26 * (y - 430) / 400
    for k in range(9):
        y = 446 + 44 * k
        w.ring(UP * y, UP, hole(y), 41, 13, 12, JADE if k % 4 else RUBY, fill=0.93)
    w.part = "leaf"
    for k in range(7):                                          # leaves like grass, one pale line down each
        f = math.tau * k / 7 + 0.2
        o = X * math.cos(f) + Z * math.sin(f)
        t = np.cross(UP, o)
        pts = [UP * (470 + 480 * x) + o * (106 + 40 * x + 330 * x ** 2.6) + UP * (-190 * x ** 4) for x in np.linspace(0, 1, 16)]
        for e in (-1, 1):
            w.rod([q + t * e * 17 for q in pts], 30, 12, 46, JADE, normal=lambda q, o=o: W.unit(-o + UP * 0.25), taper=lambda x: 1.0 - 0.72 * x ** 2, fill=0.94)
    w.part = "petal"
    cup = lambda x: 60 + 235 * math.sin(min(1.0, x * 1.12) * math.pi / 2) ** 1.2 * (1 - 0.10 * x)
    for ring_, (n, turn, big) in enumerate(((3, 0.0, 1.0), (3, math.pi / 3, 1.0))):
        for k in range(n):
            f0 = turn + math.tau * k / n
            for a in range(8):
                x = (a + 0.5) / 8
                y, r = 800 + 318 * x, cup(x) * (1.0 if ring_ else 1.13)
                broad = 0.60 * math.sin(math.pi * min(1, 0.22 + x * 0.70)) ** 0.7 * (1 if x < 0.86 else 0.62)
                m = max(1, int(round(2 * broad * r / 46)))
                x1 = x + 0.03
                rise = W.unit(np.array([cup(x1) - cup(x), 318 * 0.03]))
                for b in range(m):
                    f = f0 + broad * ((b + 0.5) / m * 2 - 1)
                    o = X * math.cos(f) + Z * math.sin(f)
                    go = o * rise[0] + UP * rise[1]
                    vein = m > 2 and b == m // 2
                    w.plate(o * r + UP * y, W.unit(np.cross(go, np.cross(UP, o))), go, (2 * broad * r / m * 0.90, 12, 318 / 8 / rise[1] * 0.92), W.BLUE if vein else RUBY)
    w.part = "stamen"
    for k in range(3):
        f = math.tau * k / 3 + 0.5
        o = X * math.cos(f) + Z * math.sin(f)
        w.rod([UP * 812 + o * 26, UP * 930 + o * 48], 13, 13, 40, GOLD, normal=o, fill=0.94)
        w.rod([UP * 936 + o * 48, UP * 1060 + o * 78], 30, 30, 32, GOLD, normal=o, fill=0.94)


def roots(w):
    """And down, all winter, while it said that it was asleep."""
    w.part = "root"
    for k in range(15):
        f = 2.39996 * k
        big = 0.35 + 0.65 * math.sqrt((k + 0.5) / 15)
        pts = []
        for x in np.linspace(0, 1, 26):
            d = at(-math.pi / 2 + (0.30 + 0.62 * big * x ** 0.7), f + 0.55 * math.sin(3 * x + k) * x)
            pts.append(d * (452 + 600 * x * (1 - 0.22 * big)))
        w.rod(pts, 19, 17, 46, JADE, normal=lambda q: W.unit(q), taper=lambda t: 1.25 - 0.75 * t, fill=0.93)
        for j in (9, 15, 20):                                   # hairs on them
            go = W.unit(np.cross(pts[j], pts[j + 1] - pts[j - 1])) * (1 if (j + k) % 2 else -1)
            w.rod([pts[j] + go * 16, pts[j] + go * 66 - UP * 20], 10, 10, 27, JADE, normal=X, fill=0.92)


def bank(w):
    """Earth in level beds, stones in it, and the snow on top."""
    w.part = "earth"
    ds = [(at(la, lo), r) for _w, la, lo, r in DENS]
    rows = 34
    for a in range(rows):
        la = -1.53 + (0.60 + 1.53) * (a + 0.5) / rows
        n = int(round(math.tau * math.cos(la) * WALL / 74))
        for b in range(max(3, n)):
            lo = math.tau * (b + 0.5 * (a % 2)) / max(3, n)
            d = at(la, lo)
            if any(angle(d, q) < (r * K + 20) / FAR for q, r in ds) or d[1] * WALL > SNOW - 40:
                continue
            fold = 26 * math.sin(3 * lo + 5 * la) + 15 * math.sin(7 * lo - 4 * la)
            w.plate(d * (WALL + fold - 14), W.unit(d + UP * 0.05 * math.sin(lo * 5)), W.unit(np.cross(UP, d)), ((2.13 / rows) * WALL * 0.92, 14, math.tau * math.cos(la) * WALL / max(3, n) * 0.93), RUBY if a in (rows - 4, rows - 7) else JADE if a == rows - 10 and b % 3 == 0 else W.BLUE)
    w.part = "worm"                                             # who does not sleep, and was not asked
    pts = [at(-0.42 + 0.20 * math.sin(4.2 * t), 1.25 + 1.75 * t) * (1010 + 26 * math.sin(9 * t)) for t in np.linspace(0, 1, 40)]
    limb(w, pts, 27, lambda k, n: GOLD if 7 < k < 11 else RUBY, 32, taper=lambda t: 0.55 + 0.55 * math.sin(math.pi * min(1, 0.12 + 0.84 * t)))
    w.part = "turf"                                             # the roof: grass roots under, snow over
    for a in range(12):
        r = 190 + 68 * a
        n = int(round(math.tau * r / 76))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            o = X * math.cos(f) + Z * math.sin(f)
            y = SNOW + 22 * math.sin(f * 3 + a * 0.7) - 0.00012 * r * r
            if a == 0 or math.hypot(r + 40, y + 46) < 1165:
                w.plate(o * r + UP * (y + 34), UP, np.cross(UP, o), (63, 17, math.tau * r / n * 0.93), W.BLUE)
            if a and (a + b) % 3 == 0 and r < 860:
                w.part = "thread"
                w.rod([o * r + UP * (y - 4), o * (r + 14) + UP * (y - 74)], 11, 11, 34, JADE, normal=o, fill=0.92)
                w.part = "turf"
    w.part = "lip"
    w.ring(UP * (SNOW + 40), UP, 146, 30, 17, 20, GOLD, fill=0.93)


def tracks(w):
    """A bird has been to look."""
    w.part = "track"
    for k in range(9):
        f = 0.6 + 0.10 * k
        o = X * math.cos(f) + Z * math.sin(f)
        go = W.unit(np.cross(UP, o) + o * -0.35)
        s = np.cross(UP, go)
        c = o * (760 - 38 * k) + s * (34 if k % 2 else -34) + UP * (SNOW + 40)
        for a in (-0.6, 0.0, 0.6):
            t = go * math.cos(a) + s * math.sin(a)
            w.rod([c + t * 9, c + t * 52], 11, 10, 40, GOLD, normal=UP, fill=0.96)


def build(w):
    sleepers(w)
    plant(w)
    roots(w)
    for _who, la, lo, r in DENS:
        den(w, at(la, lo), r)
    tracks(w)
    bank(w)
    w.part = "coat"
    floor(w, UP, FLOOR, bulb)
    for n, d in enumerate(W.fibonacci(60)):
        if d[1] < 0.75:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for n in range(26):
        f, r = 2.39996 * n, 270 + 560 * math.sqrt(n / 26)
        o = X * math.cos(f) + Z * math.sin(f)
        w.sow(o * r + UP * (SNOW - 16), -UP, W.WATER)
        if n % 2:
            w.sow(o * r * 0.95 + UP * (SNOW + 50), UP, W.LEDGE)
    Q.first(w, "face", "paw", "tail", "snakehead", "stamen", "petal", "leaf", "stalk", "lip", "track", "thread", "worm")
    room.open_starts(w)


D = {who: at(la, lo) for who, la, lo, _r in DENS}


def visit(who, back=335, side=60, high=20):
    d = D[who]
    return eye(d * (FAR - back) + np.cross(UP, d) * side + UP * high, d * (FAR + 40), UP, 88)


SHOTS = {
    "whole": eye(at(0.18, 5.75) * 900, at(0.12, 2.6) * 300 + UP * 60, UP, 104),
    "flower": eye(at(0.93, 2.2) * 1140, UP * 830, UP, 92),
    "badger": visit("badger"),
    "dormouse": visit("dormouse"),
    "hedgehog": visit("hedgehog"),
    "toad": visit("toad"),
    "snail": visit("snail"),
    "snakes": visit("snakes"),
    "roots": eye(at(-0.75, 5.6) * 960, at(-1.2, 2.0) * 400, UP, 100),
}
PARTS = {"nucleus": "Igloo", "membrane": "Pawprints", "cytoplasm": ("Hibernation", "even"), "sky": "Burrow"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "StarMoss", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Morel", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("Centipede", "Charge"), ("Firefly", "Time"), ("Harvestman", "Space"), ("Copepod", "Time"))]
HIVES = []
