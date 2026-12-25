"""An archerfish the moment after it has spat, a beetle that was on a leaf, and the core floating between them.

It has allowed for the light bending at the surface. It has allowed for the beetle being heavier than it looks. It has not missed since it was small.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "archerfish"
SEED = 593
NAME = "It Was Only Sitting There"
DESCRIPTION = "An archerfish has just put its nose out of the water and shot a beetle off a leaf, right over the top of the core. Fly up the jet from the fish to the leaf, drop with the beetle, and come home under the water. You can see the surface from both sides."
PARTS = {"nucleus": "Gyroid", "membrane": "Kelp", "cytoplasm": ("Drop", "even"), "sky": "Lattice"}
ORIGIN = {
    "maker": "a living archerfish, a leaf that hangs over a creek, and a beetle",
    "today": "a hunter must touch what it eats, or loose a danger prism at it",
    "needs": "a creature that throws the world at things: it takes a mouthful of what it lives in and knocks down whatever is sitting out of reach",
}
Y = W.unit(np.array([0.06, 0.99, 0.10]))
Z = W.unit(np.array([0.40, 0.0, -0.92]) - Y * (np.array([0.40, 0.0, -0.92]) @ Y))
X = np.cross(Y, Z)
FISH, WATER, LEAF = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
LEVEL = -110.0
NOSE = (-430.0, 520.0)                                                      # where it came up, across and toward the pilot


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def skin(w, body, n, pane, thick, look):
    """One plate deep, laid as hoops. `look(s, f, i, q)` gives a plate's part and colour, or None to leave it out."""
    for i in range(n):
        s = (i + 0.5) / n
        m = max(5, int(math.tau * math.sqrt((body.wide(s) ** 2 + body.tall(s) ** 2) / 2) / pane))
        L = np.linalg.norm(body.path(min(1, s + 0.5 / n)) - body.path(max(0, s - 0.5 / n)))
        g = W.unit(body.path(min(1, s + 0.01)) - body.path(max(0, s - 0.01)))
        for q in range(m):
            f = ((q + 0.5) / m * math.tau + math.pi) % math.tau - math.pi
            got = look(s, f, i, q)
            p = body.at(s, f, 0)
            if got is None or not 470 < np.linalg.norm(p) < 1140:
                continue
            w.part = got[0]
            w.plate(p, body.out(s, f), g, (np.linalg.norm(body.at(s, f + math.pi / m) - body.at(s, f - math.pi / m)) * 0.90, thick, L * 0.90), got[1])


def fish(w):
    body = B.Body(B.path(B.bezier([at(-430, -70, 520), at(-550, -250, 570), at(-690, -430, 460), at(-880, -560, 270)], 60), 50),
                  [(0, 26), (0.08, 58), (0.3, 116), (0.55, 104), (0.85, 42), (1, 26)], [(0, 30), (0.08, 82), (0.3, 206), (0.5, 224), (0.8, 100), (1, 66)], back=W.unit(Y * 0.7 - X * 0.7))
    bars = (0.17, 0.35, 0.54, 0.72, 0.90)
    def look(s, f, i, q):
        up = math.cos(f)                                                   # the bars are wedges, wide at the back
        dark = any(abs(s - b) < 0.034 + 0.040 * max(0, up) for b in bars) and up > -0.70
        return ("bar", W.BLUE) if dark else ("scale", FISH)
    skin(w, body, 32, 46, 18, look)
    for m in (-1, 1):
        p, o = body.at(0.135, m * 1.25, 8), body.out(0.135, m * 1.25)
        w.part = "eye"                                                     # big, and both of them look forward
        w.plate(p + o * 30, o, Y, (44, 16, 44), W.BLUE)
        for i, r in enumerate((54, 80)):
            w.ring(p + o * (18 - 10 * i), o, r, 22, 16, (10, 14)[i], (WATER, FISH)[i], face="axis")
        w.part = "side fin"
        a, _z, up, side = body.frame(0.36)
        for j in range(6):
            d = W.unit(side * m * 0.8 - Y * (0.2 + 0.18 * j) + X * 0.2)
            w.rod([a + side * m * 90 + d * e for e in (40, 86, 132, 176 - 8 * j)], 26, 12, 44, FISH if j % 2 else W.BLUE, normal=Z)
    for s0, s1, side, L in ((0.55, 0.86, 1, 190), (0.58, 0.86, -1, 170)):   # the fins above and below, both set far back
        for j in range(9):
            s = s0 + (s1 - s0) * j / 8
            c, z, up, _b = body.frame(s)
            d = W.unit(up * side + z * (0.5 + 0.07 * j))
            w.part = "fin"
            w.rod([c + up * side * body.tall(s) + d * e for e in np.linspace(14, L * (1 - 0.07 * j), 5)], 30, 12, 44, FISH if j % 3 else W.BLUE, normal=np.cross(d, up) if abs(d @ up) < 0.99 else Z)
    c, z, up, b = body.frame(1.0)
    w.part = "tail"
    for j in range(9):
        d = W.unit(z + up * (j - 4) * 0.30)
        w.rod([hold(c + d * e, 480, 1135) for e in np.linspace(70, 210 + 6 * abs(j - 4), 4)], 30, 12, 42, FISH if j % 4 else W.BLUE, normal=b)


def surface(w):
    """The water seen from the side as well as from above: it is cut away toward the pilot."""
    step = 47.0
    for i in range(-24, 25):
        for j in range(-24, 25):
            x, z = (i + 0.5 * (j % 2)) * step, j * step * 0.87
            if z > 60 - 0.00008 * x * x and math.hypot(x - NOSE[0], z - NOSE[1]) > 150:
                continue
            r0, r1 = math.hypot(x - NOSE[0], z - NOSE[1]), math.hypot(x, z)
            if r0 < 74:
                continue
            h = 34 * math.sin(r0 / 31) * math.exp(-r0 / 620) + 20 * math.sin((r1 - 430) / 29) * math.exp(-(r1 - 430) / 420)
            p = at(x, LEVEL + h, z)
            if not 446 < np.linalg.norm(p) < 1140:
                continue
            g0, g1 = 34 / 31 * math.cos(r0 / 31) * math.exp(-r0 / 620), 20 / 29 * math.cos((r1 - 430) / 29) * math.exp(-(r1 - 430) / 420)
            n = W.unit(Y - at((x - NOSE[0]) / r0, 0, (z - NOSE[1]) / r0) * g0 - (at(x / r1, 0, z / r1) * g1 if r1 > 1 else 0))
            w.part = "water"
            w.plate(p, n, X, (41, 12, 36), W.BLUE if h > 9 else WATER)
    w.part = "splash"
    for j in range(12):
        f = 2 * math.pi * j / 12
        d = X * math.cos(f) + Z * math.sin(f)
        o = at(NOSE[0], LEVEL + 24, NOSE[1])
        w.rod([o + d * (88 + 0.35 * e) + Y * e for e in (0, 34)], 24, 12, 38, WATER, normal=d, taper=lambda u: 1.2 - 0.7 * u)


def jet(w):
    """It lets the back of the shot go faster than the front, so that all of it arrives at once."""
    P = W.resample(np.array(B.bezier([at(-425, 10, 520), at(-380, 620, 540), at(30, 900, 470), at(470, 800, 300)], 90)), 30)
    n = len(P)
    for i in range(1, n - 1):
        t = i / n
        g = W.unit(P[i + 1] - P[i - 1])
        r = 13 + 25 * t ** 2 + 5 * math.sin(i * 1.3)
        w.part = "jet"
        w.ring(P[i], g, r, 26, 14, 6 if r > 24 else 5, W.BLUE if i % 4 == 0 else WATER)
    a, b = W.tangent_pair(W.unit(P[-1] - P[-4]))
    w.part = "burst"
    for j in range(34):                                                    # where it hit
        f = j * W.GOLDEN
        d = W.unit(a * math.cos(f) + b * math.sin(f) + W.unit(P[-1] - P[-4]) * (0.5 - 1.1 * ((j * 0.377) % 1)))
        for k in range(2 + j % 2):
            w.plate(P[-1] + d * (62 + 44 * k), np.cross(d, a), d, (17 - 3 * k, 13, 34 - 6 * k), WATER if j % 4 else W.BLUE)


def leaf(w):
    """One long leaf, with the place on it where the beetle was."""
    P = B.path(B.bezier([at(1060, 60, 60), at(960, 640, 60), at(700, 890, 130), at(330, 830, 250)], 60), 60)
    n = 27
    for i in range(n):
        s = (i + 0.5) / n
        p, g = P(s), W.unit(P(min(1, s + 0.01)) - P(max(0, s - 0.01)))
        nn = W.unit(Y * 0.9 + X * 0.5 - g * ((Y * 0.9 + X * 0.5) @ g))
        side = np.cross(nn, g)
        half = 215 * math.sin(math.pi * min(1, 0.06 + 0.94 * s)) ** 0.75 + 12
        L = np.linalg.norm(P(min(1, s + 0.5 / n)) - P(max(0, s - 0.5 / n)))
        w.part = "midrib"
        w.plate(p + nn * 6, nn, g, (24, 26, L * 0.92), W.BLUE)
        k = max(1, int(half / 46))
        for m in (-1, 1):
            for q in range(k):
                u = (q + 0.5) / k
                c = p + side * m * (15 + (half - 15) * u) + nn * (30 * u - 46 * u * u) + g * 40 * u
                if 470 < np.linalg.norm(c) < 1145:
                    w.part = "leaf"
                    w.plate(c, W.unit(nn - side * m * (0.25 - 0.5 * u)), W.unit(g + side * m * 0.4), ((half - 15) / k * 0.93, 13, L * 0.88), W.BLUE if (i + q) % 7 == 3 else LEAF)
    for k, (root, tip, ctrl) in enumerate(((at(1060, 60, 60), at(1010, -330, -260), at(1080, -120, -80)), (at(1040, 160, 40), at(760, 470, -640), at(960, 420, -320)), (at(1060, 0, 70), at(940, 80, 560), at(1090, 60, 320)))):
        w.part = "stalk"
        w.rod(W.resample(np.array([hold(p, 500, 1140) for p in B.bezier([root, ctrl, tip], 30)]), 46), 36, 30, 46, LEAF if k else W.BLUE, normal=Y, taper=lambda u: 1.2 - 0.6 * u)


def beetle(w):
    """On its back, in the air, with its wing cases half open. It had not seen that coming."""
    c = at(300, 590, 420)
    z = W.unit(X * 0.75 + Y * 0.45 + Z * 0.3)
    y = W.unit(-Y * 0.55 + Z * 0.75 - z * ((-Y * 0.55 + Z * 0.75) @ z))
    x = np.cross(y, z)
    w.part = "beetle"
    for d in W.fibonacci(60):
        if d @ y < 0.25:
            w.plate(c + x * (d @ x) * 62 + y * (d @ y) * 40 + z * (d @ z) * 88, d, W.unit(z - d * (d @ z) + x * 1e-3), (28, 13, 30), W.BLUE if abs(d @ x) < 0.14 else FISH)
    for m in (-1, 1):
        for j in range(3):
            a = c + x * m * 66 + z * (j - 1) * 52 + y * 14
            w.part = "beetle leg"
            w.rod([a, a + x * m * 34 + y * 40, a + x * m * 72 + y * 58 + z * (j - 1) * 18, a + x * m * 96 + y * 24 + z * (j - 1) * 30], 12, 12, 34, FISH, normal=z)
        w.part = "case"
        g = W.unit(x * m * 0.9 - z * 0.5 - y * 0.2)
        for j in range(3):
            w.plate(c + z * 26 - y * 48 + g * (56 + 40 * j), y, g, (66 - 14 * j, 14, 37), FISH)
        w.part = "feeler"
        w.rod([c + z * 122 + x * m * 14, c + z * 158 + x * m * 38, c + z * 176 + x * m * 74], 10, 10, 36, FISH, normal=y)
    w.part = "beetle"
    w.plate(c + z * 106, z, x, (44, 26, 56), W.BLUE)


def under(w):
    """Mangrove roots, and three friends who saw it too and will get there first if it is not quick."""
    rng = np.random.default_rng(12)
    for k in range(15):
        f = 0.75 + 4.8 * k / 14
        d = X * math.sin(f) + Z * math.cos(f)
        a = d * rng.uniform(700, 900) + Y * (LEVEL - 60)
        b = d * rng.uniform(560, 760) + np.cross(Y, d) * rng.uniform(-160, 160) + Y * rng.uniform(-830, -690)
        P = [hold(p, 500, 1125) for p in B.bezier([a, (a + b) / 2 + d * rng.uniform(80, 220), b], 24)]
        w.part = "root"
        w.rod(W.resample(np.array(P), 46), 38, 34, 46, LEAF if k % 3 else W.BLUE, normal=d, taper=lambda u: 1.15 - 0.5 * u)
    for k, (p, g) in enumerate(((at(-60, -640, 560), at(-0.35, 0.8, 0.1)), (at(330, -590, 540), at(-0.7, 0.7, 0)), (at(640, -480, 380), at(-0.6, 0.8, 0)))):
        g = W.unit(g)
        b = B.Body(B.path([p - g * 130, p - g * 40, p + g * 60, p + g * 140], 20), [(0, 12), (0.5, 38), (1, 10)], [(0, 30), (0.45, 78), (0.85, 40), (1, 12)], back=W.unit(np.cross(g, Z)))
        skin(w, b, 9, 32, 14, lambda s, f, i, q: ("friend", W.BLUE if i % 3 == 1 and math.cos(f) > -0.2 else FISH))
        u = W.unit(np.cross(g, Z))
        for j in range(5):
            d = W.unit(-g + u * (j - 2) * 0.35)
            w.part = "friend tail"
            w.rod([p - g * 136 + d * e for e in (34, 68, 102)], 20, 11, 34, FISH, normal=Z)


def build(w):
    fish(w)
    jet(w)
    beetle(w)
    leaf(w)
    surface(w)
    under(w)
    B.first(w, "eye", "beetle", "case", "beetle leg", "feeler", "jet", "bar", "scale", "side fin", "fin", "tail", "midrib", "leaf", "stalk", "friend", "friend tail", "burst", "splash", "root", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 60, 1150).tolist(), "target": at(0, 40, 0).tolist(), "fov": 108},
    "fish": {"pos": at(60, -160, 1120).tolist(), "target": at(-520, -330, 480).tolist(), "fov": 92},
    "beetle": {"pos": at(60, 760, 860).tolist(), "target": at(480, 640, 200).tolist(), "fov": 92},
    "under": {"pos": at(720, -560, 640).tolist(), "target": at(-200, -160, 100).tolist(), "fov": 106},
}
FLORA = [
    {"species": "Mangrove", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Papyrus", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "WaterHyacinth", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("WaterStrider", "Charge"), ("Ladybird", "Mass"), ("Minnow", "Time"), ("Crab", "Space"))]
HIVES = []
