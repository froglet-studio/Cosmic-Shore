"""A peacock spider at the top of his dance, on a fallen leaf, with the core set in the middle of his fan.

The fan is the cell: half a sphere of bright scales standing up behind the core, banded and set with eyes. He looks out from under it,
two legs thrown up on either side with a white brush at each tip, and the other six on the leaf.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import setting
import world as W

KEY = "peacockspider"
SEED = 211
NAME = "The Dance"
DESCRIPTION = "A spider no bigger than a grain of rice, dancing for his life. His fan stands up round the core. Slip through the slits between its bands, round his two raised legs, and under the four eyes that watch to see if it worked."
PARTS = {"nucleus": "Onemanband", "membrane": "Conga", "cytoplasm": ("Teahouse", "even"), "sky": "Curtainup"}
ORIGIN = {
    "maker": "a living spider that has raised its fan, on a leaf some tree let fall",
    "today": "creatures find each other by being near",
    "needs": "courtship: a creature that shows its colours to another, and is answered or eaten",
}
Y = W.unit(np.array([0.06, 0.99, -0.10]))
Z = W.unit(np.array([-0.55, 0.0, 0.84]) - Y * (np.array([-0.55, 0.0, 0.84]) @ Y))      # the way he faces
X = np.cross(Y, Z)
FLAME, LIME, FUR = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=470.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def reach(a):
    """How far the fan spreads from its middle, by the angle from straight up."""
    c = math.cos(a)
    return 1.74 - (0.06 * c * c if c > 0 else 0.74 * c * c)


def fan_at(q, a, lift=0.0):
    t = q * reach(a)
    d = -Z * math.cos(t) + (Y * math.cos(a) + X * math.sin(a)) * math.sin(t)
    return d * (745 + 185 * q * q + 20 * math.sin(8 * a) * q * q + lift)


#        inner, outer, colour: slits are left between the bands
BANDS = ((0.05, 0.20, "f"), (0.215, 0.27, "b"), (0.30, 0.52, "l"), (0.535, 0.585, "b"), (0.615, 0.86, "f"), (0.885, 0.94, "b"))


def fan(w):
    for q0, q1, kind in BANDS:
        rows = max(1, round((q1 - q0) * 1100 / 62))
        w.part = "fan"
        for i in range(rows):
            q = q0 + (q1 - q0) * (i + 0.5) / rows
            round_ = math.tau * math.sin(min(1.5, q * 1.5)) * 840
            n = max(9, int(round(round_ / (54 if kind != "b" else 46))))
            for k in range(n):
                a = (k + 0.5 * (i % 2)) / n * math.tau
                p = fan_at(q, a)
                g = W.unit(fan_at(q + 0.01, a) - p)
                x = np.linalg.norm(fan_at(q, a + math.pi / n) - fan_at(q, a - math.pi / n))
                o = W.unit(p)
                g = W.unit(g + o * 0.16)                 # each scale stands off at its tip
                y = np.linalg.norm(fan_at(q + (q1 - q0) * 0.5 / rows, a) - fan_at(q - (q1 - q0) * 0.5 / rows, a))
                w.plate(p, W.unit(-o + g * (o @ g)), g, (x * 0.88, 21 if kind == "l" else 13, y * 1.06), {"f": FLAME, "l": LIME, "b": W.BLUE}[kind])
    w.part = "fringe"
    for k in range(150):
        a = (k + 0.5) / 150 * math.tau
        p = fan_at(0.965, a)
        g = W.unit(fan_at(0.99, a) - fan_at(0.95, a) + W.unit(p) * 0.004)
        L = 104 if k % 2 else 70
        w.plate(p + g * L * 0.5, W.unit(p), g, (15, 10, L), FUR if k % 2 else LIME)
    for q, a, R in [(0.41, m * b, 60) for m in (-1, 1) for b in (0.42, 1.25, 2.1)] + [(0.74, m * b, 82) for m in (-1, 1) for b in (0.30, 0.92, 1.56, 2.15)]:
        w.part = "eyespot"                               # set in front of the scales, like buttons
        p = fan_at(q, a, -40)
        n = -W.unit(p)
        c = LIME if q > 0.6 else FLAME
        w.plate(p + n * 14, n, Y - n * (Y @ n), (R * 0.42, 15, R * 0.42), c)
        w.ring(p + n * 6, n, R * 0.52, R * 0.40, 14, 10, W.BLUE, face="axis")
        w.ring(p, n, R * 0.98, R * 0.40, 14, 16, c, face="axis")


HC = at(0, -800, 210)
HEAD = B.Body(lambda s: HC + Z * (-330 + 600 * s) + Y * (20 * math.sin(math.pi * s)), [(0, 90), (0.25, 226), (0.6, 268), (0.88, 236), (1, 170)], [(0, 80), (0.25, 170), (0.6, 212), (0.88, 200), (1, 150)], back=Y)
BELLY = B.Body(B.path([at(0, -790, -190), at(0, -760, -560), at(0, -380, -900), at(0, 40, -990), at(0, 420, -880)], 60), [(0, 40), (0.2, 96), (0.55, 168), (0.85, 120), (1, 40)], [(0, 36), (0.2, 80), (0.55, 110), (0.85, 80), (1, 34)])


def spider(w):
    w.part = "head"
    B.tufts(w, HEAD, 14, 48, lambda s, f, i, k: FLAME if abs(abs(f) - 0.55) < 0.17 and s < 0.8 else FUR, along=-1, out=0.16, thick=12, seed=1,
            skip=lambda s, f, i, k: s > 0.9 and abs(f) < 2.2)
    w.part = "belly"
    B.tufts(w, BELLY, 22, 48, lambda s, f, i, k: FUR, along=1, out=0.16, thick=12, seed=2)
    face = HC + Z * 268
    for m in (-1, 1):
        for x, y, z, R, turn in ((112, 40, 40, 112, 0.10), (268, 80, -50, 66, 0.62)):
            n = W.unit(Z + X * m * turn + Y * 0.10)
            e = face + X * m * x + Y * y + Z * z
            w.part = "eye"
            for r, wide, h, dom in ((0.20, 0.36, 34, W.BLUE), (0.55, 0.34, 26, W.BLUE), (0.88, 0.28, 8, LIME), (1.14, 0.22, -12, FLAME)):
                w.ring(e + n * h * R / 92, n, R * r, R * wide, 15, max(6, int(math.tau * R * r / 24)), dom, face="axis")
            w.plate(e + n * 50 * R / 92 + Y * R * 0.32 + X * R * 0.30, n, Y - n * (Y @ n), (R * 0.30, 10, R * 0.30), LIME)
        w.part = "eye"                                   # two more on the crown, looking up at the fan
        e = HEAD.at(0.52, m * 0.95, 12)
        n = HEAD.out(0.52, m * 0.95)
        w.ring(e, n, 16, 30, 24, 6, W.BLUE, face="axis")
        w.ring(e - n * 6, n, 42, 20, 20, 11, LIME, face="axis")
        w.part = "jaw"
        w.rod([face + X * m * 52 + Y * (-50 - 110 * t) + Z * (18 + 30 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 5)], 76, 34, 34, FLAME, normal=Z, taper=lambda t: 1.1 - 0.4 * t)
        w.part = "palp"                                  # held up in front of the face, pale and feathered
        P = B.path([face + X * m * 170 - Y * 60, face + X * m * 280 - Y * 60 + Z * 90, face + X * m * 210 + Y * 60 + Z * 210, face + X * m * 120 - Y * 20 + Z * 190], 40)
        B.tufts(w, B.Body(P, [(0, 26), (0.6, 34), (1, 24)], back=Y), 9, 28, LIME, along=1, out=0.3, long=1.5, seed=3)


def leg(w, pts, wide, dom, knee, seed):
    P = B.path(pts, 80)
    b = B.Body(P, [(0, wide), (0.28, wide * 1.18), (0.42, wide * 0.8), (0.55, wide * 0.92), (0.8, wide * 0.55), (1, wide * 0.4)])
    B.tufts(w, b, max(9, int(b.length() / 46)), 30, lambda s, f, i, k: knee if any(abs(s - q) < 0.035 for q in (0.36, 0.60, 0.80)) else dom, along=1, out=0.14, thick=10, seed=seed)
    return P


def legs(w):
    for m in (-1, 1):
        w.part = "flag"                                  # the third pair, thrown straight up on either side of the fan
        P = leg(w, [HEAD.at(0.42, m * 1.5, -20), at(m * 700, -760, 330), at(m * 1100, -420, 420), at(m * 960, 160, 470), at(m * 720, 700, 380)], 62, FUR, LIME, 5)
        tip, g = P(1.0), W.unit(P(1.0) - P(0.96))
        u, v = W.tangent_pair(g)
        w.part = "brush"
        for i in range(5):
            for k in range(11):
                a = (k + 0.5 * (i % 2)) / 11 * math.tau
                o = u * math.cos(a) + v * math.sin(a)
                q = W.unit(g * (0.9 + 0.35 * i) + o)
                w.plate(P(0.86 + 0.034 * i) + o * 34 + q * 56, W.unit(o - q * (o @ q)), q, (21, 14, 108), LIME)
        w.part = "leg"
        for j, (s, x, z) in enumerate(((0.62, 640, 720), (0.30, 860, 60), (0.14, 640, -460))):
            y = -math.sqrt(1096 ** 2 - x * x - z * z) if x * x + z * z < 1096 ** 2 else -200
            foot = at(m * x, y, z)
            hip = HEAD.at(s, m * 1.7, -20)
            mid = (hip + foot) / 2
            up = Y * 250 + X * m * 90
            leg(w, [hip, hip * 0.6 + foot * 0.4 + up * 1.0, mid + up * 0.9, foot * 0.97 + up * 0.2, foot], 50, FUR, FLAME, 7 + j)


def leaf(w):
    """The leaf he stands on: a cap of the wall, veined, curling up at its tip and torn at one edge."""
    def p(u, v, lift=0.0):
        d = W.unit(-Y + Z * math.tan(u) + X * math.tan(v))
        return d * (1112 - 50 * u * u - 30 * v * v - lift)
    tip, U = 1.02, 26
    half = lambda u: 0.84 * math.sin(math.pi * min(1, max(0, (u + tip) / (2 * tip)))) ** 0.7
    w.part = "leafvein"
    w.rod([p(u, 0.05 * math.sin(3 * u), 14) for u in np.linspace(-tip, tip, 34)], 34, 26, 60, W.BLUE, normal=lambda q: -W.unit(q), taper=lambda t: 1.2 - 0.6 * t)
    for i in range(U):
        u = -tip + 2 * tip * (i + 0.5) / U
        n = int(half(u) * 1100 / 66)
        for m in (-1, 1):
            for k in range(n):
                v = m * (0.035 + half(u) * (k + 0.5) / max(1, n) * 0.96)
                uu = u + abs(v) * 0.34
                if (i % 5 == 0) or uu > tip or (m > 0 and 0.30 < uu < 0.44 and abs(v) > 0.45):
                    continue
                a, b = p(uu, v), p(uu + 0.03, v + m * 0.0102)
                g = W.unit(b - a)
                w.plate(a, W.unit(-a - g * (-a @ g)), g, (62, 9, 2 * tip * 1140 / U * 0.86), FLAME)
            if i % 5 == 0:
                w.part = "leafvein"
                w.rod([p(u + abs(v) * 0.34, v, 8) for v in np.linspace(m * 0.04, m * half(u) * 0.96, 9)], 22, 18, 56, W.BLUE, normal=lambda q: -W.unit(q), taper=lambda t: 1 - 0.5 * t)
            w.part = "leaf"


def heath(w):
    """Bell flowers and grass, standing in from the wall behind and to the sides, never before his face."""
    rng = np.random.default_rng(SEED)
    rm = D.Room(w)
    n = 0
    for d in D.scatter(rng, 300, 0.17):
        if n >= 26 or d @ Z > 0.45 or d @ Y < -0.35 or not rm.free(d * 1010, 80, 12):
            continue
        u, v = W.tangent_pair(d)
        a = rng.uniform(0, math.tau)
        g = W.unit(u * math.cos(a) + v * math.sin(a) + Y * 0.8)
        w.part = "stem"
        P = [d * (1140 - 150 * t) + g * 120 * t * t for t in np.linspace(0, 1, 6)]
        w.rod(P, 15, 15, 40, W.BLUE, normal=u)
        ax = W.unit(-d + g * 0.5)
        c = P[-1]
        dom = LIME if n % 3 else FLAME
        w.part = "bell"
        B.Body(lambda s: c + ax * 116 * s, [(0, 18), (0.3, 42), (0.75, 46), (1, 60)], back=u).lay(w, 4, 32, dom, thick=9, stagger=0.5)
        if n % 4 == 0:
            w.sow(c - d * 60, -d, W.BASKET)
        rm.see()
        n += 1


def around(w):
    """Gum blossom, come down out of a tree that he has never seen the top of."""
    e = setting.Empty(w, Z, 420)
    for k, p in enumerate(e.places(30, 115, 280)):
        setting.blossom(w, p, W.unit(np.array([math.sin(1.9 * k), math.cos(2.7 * k), math.sin(0.8 * k + 1)])), 92 + 34 * ((k * 0.618) % 1), W.TEAMS[1 if k % 3 else 0], W.TEAMS[2])


def build(w):
    spider(w)
    legs(w)
    fan(w)
    leaf(w)
    heath(w)
    B.first(w, "eye", "jaw", "palp")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    B.plots(w, W.LEDGE, 5, air=(640, 1080))
    around(w)
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (Z * 1160 + Y * 90).tolist(), "target": (-Y * 60).tolist(), "fov": 108},
    "side": {"pos": (X * 780 + Z * 860 + Y * 30).tolist(), "target": (-Z * 120 - Y * 100).tolist(), "fov": 104},
    "face": {"pos": (Z * 1060 - Y * 250 + X * 260).tolist(), "target": (HC + Z * 100).tolist(), "fov": 84},
    "fan": {"pos": (X * 560 + Y * 330 + Z * 420).tolist(), "target": (-X * 300 - Z * 560 + Y * 160).tolist(), "fov": 98},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Mass", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "AirPlant", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.6},
    {"species": "VeilLantern", "element": "Mass", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("PeacockSpider", "Time"), ("PeacockSpider", "Charge"), ("PeacockSpider", "Space"), ("LeafInsect", "Time"), ("Butterfly", "Mass"))]
HIVES = []
