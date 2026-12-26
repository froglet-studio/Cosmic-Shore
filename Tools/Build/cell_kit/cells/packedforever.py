"""A pharaoh's tomb: papyrus columns from floor to roof, and everything packed for the journey, just as it was left."""
import math

import numpy as np

import quilt as Q
import room
import world as W

KEY = "packedforever"
SEED = 263
NAME = "Packed for Ever"
DESCRIPTION = "A pharaoh's tomb with everything in it that a pharaoh might want. Coffins stand open with their lids beside them, and nobody is in. Jackals lie on their shrines and watch the way through the columns, and the boat for the last voyage hangs overhead with its oars already out. The signs for life are there to be flown through."
ORIGIN = {
    "maker": "built to be shut once and never seen: every wall is cut and painted for one reader",
    "today": "a cell is made to be flown through from the first minute; this one was made so that nobody ever would",
    "needs": "a place that is dark and still until the first pilot comes, and that lights up from that pilot outward",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([-0.26, 0.93, 0.25]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def angle(a, b):
    return math.acos(float(np.clip(a @ b, -1, 1)))


def turned(w, foot, up, profile, colour, course=46, pane=52, thick=10, skip=None):
    """A thing off a wheel, in courses. profile = [(height, radius)]; colour(t, f) for t up the profile and f round it; skip(p) leaves a hole."""
    p = np.array(profile, float)
    walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    u, v = W.tangent_pair(up)
    n = max(2, int(round(walk[-1] / course)))
    for a in range(n):
        t = (a + 0.5) / n
        (h0, r0), (h1, r1), (h, r) = (tuple(np.interp(x * walk[-1], walk, p[:, j]) for j in (0, 1)) for x in (t - 0.5 / n, t + 0.5 / n, t))
        many = max(6, int(round(math.tau * r / pane)))
        for b in range(many):
            f = math.tau * (b + 0.5 * (a % 2)) / many
            o = u * math.cos(f) + v * math.sin(f)
            c = foot + up * h + o * r
            if skip and skip(c):
                continue
            go = W.unit(up * (h1 - h0) + o * (r1 - r0))
            w.plate(c, W.unit(o * (h1 - h0) - up * (r1 - r0)), go, (math.tau * r / many * 0.92, thick, math.hypot(h1 - h0, r1 - r0) * 0.93), colour(t, f))


def shell(w, foot, up, out, tall, rows, colour, back):
    """The shape of a wrapped king, in courses: the hollow back half of it, or the lid with a face."""
    side = np.cross(up, out)
    wide = [(0, 50), (0.05, 54), (0.12, 40), (0.35, 58), (0.62, 86), (0.73, 88), (0.79, 52), (0.86, 57), (0.95, 46), (1.0, 20)]
    h = tall / rows
    for a in range(rows):
        t = (a + 0.5) / rows
        x = float(np.interp(t, *zip(*wide)))
        deep = 0.62 * x + 14
        n = 7
        for b in range(n):
            f = math.pi * ((b + 0.5) / n - 0.5) + (math.pi if back else 0)
            o = side * math.sin(f) * x + out * math.cos(f) * deep
            nrm = W.unit(side * math.sin(f) * deep + out * math.cos(f) * x)
            go = side * math.cos(f) * x - out * math.sin(f) * deep
            if not back and 0.78 < t < 0.95 and b in (2, 3, 4):
                continue
            w.plate(foot + up * h * (a + 0.5) + o, nrm, up, (math.pi / n * np.linalg.norm(go) * 0.93, 11, h * 0.90), colour(t, b))


def coffin(w, d, face, i):
    """A coffin on its feet with nobody in it, and the lid set down beside it."""
    side = np.cross(d, face)
    H = 336
    w.part = "coffin"
    foot = d * (FLOOR + 22) - side * 104
    for c in (foot, foot + side * 208):
        w.plate(c - d * 12, d, side, (128, 18, 142), W.BLUE)
    shell(w, foot, d, face, H, 13, lambda t, b: GOLD, True)
    edge = [(0, 50), (0.05, 54), (0.12, 40), (0.35, 58), (0.62, 86), (0.73, 88), (0.79, 52), (0.86, 57), (0.95, 46), (1.0, 20)]
    for e in (-1, 1):                                          # a pale rim round the opening
        w.rod([foot + d * H * t + side * e * (x + 5) + face * 9 for t, x in edge], 14, 16, 32, W.BLUE, normal=face, fill=0.92)
    w.part = "lid"
    c = foot + side * 208 + face * 4
    shell(w, c, d, face, H, 13, lambda t, b: W.BLUE if t > 0.72 and b in (1, 5) or 0.15 < t < 0.55 and b == 3 else GOLD, False)
    m = c + d * H * 0.865
    for e in (-1, 1):
        w.plate(m + face * 50 + side * e * 14, face + side * e * 0.5, d, (27, 12, 46), GOLD)      # the face, in two halves
        w.plate(m + face * 60 + side * e * 14 + d * 7, face + side * e * 0.5, side, (6, 7, 19), W.BLUE)
        a, b = c + d * H * 0.60 + side * e * 62 + face * 52, c + d * H * 0.70 - side * e * 22 + face * 74
        w.rod([a, b], 19, 13, 46, RUBY, normal=face, fill=0.94)                                   # the arms are crossed
    w.plate(m + face * 58 - d * 40, face, d, (12, 12, 40), W.BLUE)                                # and the beard is false


def jackal(w, d, face):
    """A jackal lying on a shrine with its paws out in front, ears up."""
    side = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + y) + face * x + side * z
    w.part = "shrine"
    for j, (h, long, wide) in enumerate(((26, 216, 98), (76, 206, 92))):
        for e in (-1, 1):
            for k in range(5):
                w.plate(p((k - 2) * long * 0.4, h, e * wide), side * e + d * 0.12, face, (45, 10, long * 0.4 * 0.92), W.BLUE if (k + j) % 2 else JADE)
            for k in range(2):
                w.plate(p(e * long, h, (k - 0.5) * wide), face * e + d * 0.12, side, (45, 10, wide * 0.92), W.BLUE if (k + j) % 2 else JADE)
    for e in (-1, 1):
        for k in range(6):
            w.plate(p((k - 2.5) * 72, 108, e * 54), d, face, (102, 13, 67), JADE)
    w.part = "jackal"
    S = 1.32                                                   # the beast is drawn at one size and laid at another
    b = lambda x, y, z=0.0: p(S * x, 116 + S * y, S * z)
    box = lambda c, normal, along, size, team=RUBY: w.plate(c, normal, along, tuple(S * q for q in size), team)
    limb = lambda pts, wide, high, step, fill=0.94: w.rod(pts, S * wide, S * high, S * step, RUBY, normal=side, fill=fill)
    for x, y, r, long in ((-96, 38, 34, 38), (-58, 40, 32, 38), (-20, 42, 32, 38), (18, 50, 34, 38), (52, 62, 33, 34)):
        w.ring(b(x, y), face, S * r * 0.94, S * long, S * 9, 8, RUBY, face="out")
    box(b(-122, 38), face, d, (48, 12, 52))
    for e in (-1, 1):
        box(b(-86, 26, e * 40), side * e, face, (52, 14, 66))    # haunch
        limb([b(-66, 9, e * 42), b(-10, 9, e * 46)], 16, 16, 30)
        limb([b(56, 40, e * 25), b(66, 11, e * 27), b(150, 10, e * 27)], 18, 20, 34)
        box(b(82, 214, e * 15), side * e, d - face * 0.1, (34, 11, 84))      # an ear
        box(b(106, 154, e * 25), side * e, face, (10, 7, 24), W.BLUE)                      # and an eye
    for x, y, r in ((62, 92, 25), (72, 116, 22)):              # the neck
        w.ring(b(x, y), W.unit(d + face * 0.4), S * r, S * 24, S * 9, 7, RUBY)
    w.add(b(92, 148), W.frame(face, d), (S * 46, S * 42, S * 54), RUBY)
    limb([b(122, 143), b(152, 137), b(196, 130)], 23, 28, 36, 0.96)
    w.ring(b(60, 78), W.unit(d + face * 0.4), S * 41, S * 13, S * 10, 10, GOLD)
    limb([b(-128, 26), b(-172, 8), b(-190, -30), b(-190, -74)], 17, 17, 36)


def boat(w, d, face):
    """The boat for the last voyage: a crescent of planks with both ends curled up, a cabin, and five oars a side."""
    side = np.cross(d, face)
    c = d * 820
    L = 300
    keel = lambda s: -58 + 176 * abs(s) ** 2.6
    beam = lambda s: 64 * math.sqrt(max(0.0, 1 - s * s)) + 5
    w.part = "boat"
    n = 15
    for k in range(n):
        s = 2 * (k + 0.5) / n - 1
        s0, s1 = s - 1 / n, s + 1 / n
        go = W.unit(face * (s1 - s0) * L + d * (keel(s1) - keel(s0)))
        up = np.cross(go, side) * np.sign(float(np.cross(go, side) @ d))
        long = math.hypot((s1 - s0) * L, keel(s1) - keel(s0)) * 0.94
        base = c + face * s * L + d * keel(s)
        for f in (0, 38, 76):
            for e in ((0,) if f == 0 else (-1, 1)):
                a = math.radians(f)
                w.plate(base + side * e * math.sin(a) * beam(s) + up * (1 - math.cos(a)) * 52, up * -math.cos(a) + side * e * math.sin(a), go, (max(12, beam(s) * 0.64), 10, long), GOLD if f == 76 else RUBY)
    for e in (-1, 1):                                          # the ends are bundles of reeds, tied, and curl back over
        q = [c + face * e * (L * x) + d * y for x, y in ((0.99, 118), (1.05, 165), (1.03, 208), (0.93, 226), (0.86, 208))]
        w.rod(q, 24, 24, 32, GOLD, normal=side, fill=0.92)
        for k in range(5):
            x = (k - 2) * 78
            hip = c + face * x + side * e * 72 + d * 14
            w.rod([hip - side * e * 26 + d * 14, hip + side * e * 62 - d * 38, hip + side * e * 128 - d * 80], 8, 8, 50, W.BLUE, normal=face, fill=0.95)
            w.plate(hip + side * e * 152 - d * 95, face, side * e * 1.6 - d, (22, 7, 50), GOLD)
        for x in (-62, 0, 62):
            w.rod([c + face * x + side * e * 34 - d * 28, c + face * x + side * e * 34 + d * 74], 10, 10, 48, W.BLUE, normal=face)
        w.plate(c + side * e * 21 + d * 92, d + side * e * 0.35, face, (42, 9, 164), JADE)
    for e in (-1, 1):                                          # it hangs by ropes
        w.rod([c + face * e * 190 + d * 34, c + face * e * 220 + d * (WALL - 838)], 7, 7, 46, W.BLUE, normal=side, fill=0.95)


def jars(w, d, face):
    """Four jars with the heads of four sons for stoppers: a hawk, a jackal, an ape and a man."""
    side = np.cross(d, face)
    w.part = "jar"
    for i in range(4):
        foot = d * (FLOOR + 6) + side * (i - 1.5) * 108 + face * (24 if i in (1, 2) else 0)
        turned(w, foot, d, [(0, 28), (40, 40), (100, 49), (128, 38)], lambda t, f: JADE, course=33, pane=34)
        h = foot + d * 166
        w.add(h, W.frame(face, d), (56, 54, 70), GOLD)
        if i == 0:
            w.plate(h + face * 38 - d * 4, d, face - d * 0.7, (18, 18, 38), W.BLUE)
        elif i == 1:
            w.plate(h + face * 50 - d * 8, d, face, (24, 22, 48), GOLD)
            for e in (-1, 1):
                w.plate(h + d * 62 + side * e * 17, face, d, (18, 9, 52), GOLD)
        elif i == 2:
            w.plate(h + face * 40 - d * 12, d, face, (36, 32, 28), GOLD)
            for e in (-1, 1):
                w.plate(h + side * e * 38 - d * 4, face + side * e, d, (34, 12, 66), GOLD)
        else:
            for e in (-1, 1):
                w.plate(h + side * e * 38 - d * 14, side * e, d, (46, 12, 88), GOLD)
        for e in (-1, 1):
            w.plate(h + face * 31 + side * e * 14 + d * 14, face, side, (8, 6, 16), W.BLUE)


def column(w, d, k):
    """A bundle of papyrus in stone, tied below the flower, with the roof standing on the flower."""
    w.part = "column"
    tall = WALL - FLOOR - 14
    shape = [(0, 56), (14, 60), (18, 38), (60, 46), (tall * 0.70, 36), (tall * 0.80, 36), (tall * 0.93, 88), (tall, 112)]
    bands = lambda t, f: W.BLUE if t < 0.05 or 0.70 < t < 0.76 else JADE
    turned(w, d * (FLOOR + 4), d, shape, bands, course=62, pane=44, thick=13)


def ankh(w, d, r, face):
    """The sign for life, hung from the roof by its loop, big enough to loop through."""
    side = np.cross(d, face)
    c = d * r
    w.part = "ankh"
    loop = [c + side * 62 * math.sin(f) * (1 - 0.32 * math.cos(f / 2) ** 2) - d * (82 * math.cos(f) - 10) for f in np.linspace(0.18, math.tau - 0.18, 17)]
    w.rod(loop, 24, 19, 38, JADE, normal=face, fill=0.94)
    for e in (-1, 1):
        w.rod([c - d * 92 + side * e * x for x in (18, 104)], 27, 19, 44, JADE, normal=face, fill=0.95)
    w.rod([c - d * 84, c - d * 226], 27, 19, 48, JADE, normal=face, fill=0.95)
    w.rod([c + d * 104, d * (WALL - 6)], 7, 7, 44, W.BLUE, normal=face, fill=0.95)


def horus(w, d, face, team):
    """An eye on the wall, wide open, with the brow above it, the tear and the curl below."""
    side = np.cross(face, d)
    p = lambda x, y: d * (WALL - 34) + side * x + face * y
    w.part = "eye"
    t = np.linspace(-1, 1, 14)
    w.rod([p(120 * s, 56 * (1 - s * s)) for s in t], 20, 14, 34, team, normal=d, fill=0.93)
    w.rod([p(120 * s, -44 * (1 - s * s) - 4) for s in t], 18, 14, 34, team, normal=d, fill=0.93)
    w.rod([p(118, 0), p(180, -8), p(232, -8)], 17, 14, 38, team, normal=d, fill=0.93)
    w.rod([p(-140 + 24 * k, 74 + 34 * math.sin(math.pi * (k + 1.5) / 14)) for k in range(14)], 24, 14, 40, team, normal=d, fill=0.93)
    w.ring(p(0, 6), d, 25, 14, 25, 9, W.BLUE)
    w.rod([p(-22, -58), p(-30, -112), p(-26, -160)], 24, 14, 38, team, normal=d, fill=0.93)
    w.rod([p(30, -56), p(72, -112), p(128, -148), p(172, -140), p(186, -108), p(160, -88), p(140, -104)], 17, 14, 32, team, normal=d, fill=0.92)


def choose(want, gap, ok, seed=700):
    """`want` directions at least `gap` apart that pass ok(d)."""
    got = []
    for d in W.fibonacci(seed):
        if ok(d) and all(angle(d, g) > gap for g in got):
            got.append(d)
            if len(got) == want:
                break
    return got


def line(d, f):
    u, v = W.tangent_pair(d)
    return u * math.cos(f) + v * math.sin(f)


COLUMNS = [W.unit(d) for d in choose(11, 0.84, lambda d: True, 420)]
free = lambda d, a: all(angle(d, c) > a for c in COLUMNS)
JACKALS = choose(6, 0.95, lambda d: free(d, 0.33), 1400)
COFFINS = choose(6, 0.75, lambda d: free(d, 0.30) and all(angle(d, j) > 0.62 for j in JACKALS), 1800)
JARS = choose(7, 0.50, lambda d: free(d, 0.30) and all(angle(d, j) > 0.50 for j in JACKALS + COFFINS), 2300)
BOATS = choose(4, 0.95, lambda d: free(d, 0.33) and all(angle(d, j) > 0.42 for j in JACKALS), 1700)
DOORS = [(d, 0.17) for d in choose(5, 0.95, lambda d: free(d, 0.30) and all(angle(d, b) > 0.42 for b in BOATS), 900)]
off = lambda d, a: all(angle(d, m) > r + a for m, r in DOORS)
EYES = choose(8, 0.48, lambda d: free(d, 0.27) and off(d, 0.22) and all(angle(d, b) > 0.20 for b in BOATS), 1500)

ANKHS = choose(13, 0.40, lambda d: free(d, 0.20) and off(d, 0.06) and all(angle(d, b) > 0.46 for b in BOATS) and all(angle(d, e) > 0.20 for e in EYES), 2600)


def build(w):
    for i, d in enumerate(JACKALS):
        jackal(w, d, line(d, i * 2.3))
    for i, d in enumerate(COFFINS):
        coffin(w, d, line(d, i * 1.9), i)
    for i, d in enumerate(JARS):
        jars(w, d, line(d, i * 1.1))
    for i, d in enumerate(BOATS):
        boat(w, d, line(d, i * 1.6))
    for i, d in enumerate(COLUMNS):
        column(w, d, i)
    for i, d in enumerate(EYES):
        horus(w, d, line(d, i * 2.7), (GOLD, RUBY)[i % 2])
    for i, d in enumerate(ANKHS):
        ankh(w, d, 930 - 35 * (i % 3), line(d, i * 2.4))
    w.part = "door"                                            # doors within doors, each a step further in
    for i, (m, a) in enumerate(DOORS):
        u, v = W.tangent_pair(m)
        for j in range(3):
            x, y, r = 150 - 24 * j, 172 - 24 * j, WALL - 78 + 26 * j
            for e in (-1, 1):
                w.rod([m * r + u * e * x + v * q for q in (-y, y)], 22, 30, 62, (GOLD, W.BLUE, JADE)[j], normal=m, fill=0.94)
                w.rod([m * r + v * e * y + u * q for q in (12 - x, x - 12)], 22, 30, 62, (GOLD, W.BLUE, JADE)[j], normal=m, fill=0.94)
    w.part = "wall"                                            # long courses of cut stone
    rows = 30
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 150)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if off(d, 0.0):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.93, 14, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 6), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if min(angle(d, f) for f in JACKALS + COFFINS + JARS) > 0.36 and free(d, 0.2)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(260) if off(x, 0.1) and free(x, 0.16) and all(angle(x, s) > 0.24 for s in EYES)][:36]:
        w.sow(d * (WALL - 4), -d, W.WATER)
    Q.first(w, "eye", "jackal")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(COFFINS[3], 5.6, 720, 500, 650, 0),
    "jackal": front(JACKALS[4], 4.2, 780, 360, 660, 0),
    "coffin": front(COFFINS[2], 4.0, 640, 340, 620, 0),
    "boat": front(BOATS[2], 4.98, 800, 430, 850, 0),
    "eye": eye(EYES[3] * 790, EYES[3] * 1090, line(EYES[3], 3 * 2.7), 84),
    "jars": front(JARS[4], 3.93, 600, 290, 550, 0),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Grain", "clumps"), "sky": "Abyss"}
FLORA = [
    {"species": "RootCurtain", "element": "Time", "count": 6, "cap": 8, "sites": W.WATER, "scale": 1.3},
    {"species": "Morel", "element": "Mass", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.1},
    {"species": "GhostBells", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 1.2},
    {"species": "LanternCap", "element": "Charge", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Beetle", "Charge"), ("WhipSpider", "Space"), ("Harvestman", "Time"), ("Firefly", "Charge"))]
HIVES = []
