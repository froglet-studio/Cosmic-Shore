"""A dragon's hoard with the dragon out: goblets like towers, crowns to fly through, swords stuck in drifts of coin."""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "hoard"
SEED = 71
NAME = "The Hoard"
DESCRIPTION = "Something large has slept on this treasure for a very long time, and tonight it is out. Goblets stand like towers, swords like masts, and every crown and ring is wide enough to fly through. Look, thread, and be gone before it comes home."
ORIGIN = {
    "maker": "gathered: one great hoarder carried every piece here and heaped it where it slept",
    "today": "a creature that eats mass keeps none of it; the world lays the hoard",
    "needs": "a kaiju that carries off what it kills instead of eating it, and defends the pile it comes home to",
}
JADE, RUBY, GOLD = W.TEAMS
ROOF = 1100.0
_T = W.frame([0.4, 0.3, 0.85], [0.1, 0.95, 0.1])
MOUTHS = [(W.unit(np.array(v, float)) @ _T.T, a) for v, a in (((0, 1, 0), 0.27), ((0.9, -0.3, 0.3), 0.23), ((-0.75, -0.2, 0.6), 0.25), ((-0.2, -0.55, -0.8), 0.22), ((0.1, -0.9, 0.35), 0.2))]


def angle(a, b):
    return math.acos(float(np.clip(a @ b, -1, 1)))


def seats(n, clear, turn):
    """n places spread over the wall or floor, clear of the mouths when `clear` is a number."""
    d = W.fibonacci(n) @ W.frame(turn, [0.2, 0.9, 0.3]).T
    return [x for x in d if clear is None or min(angle(x, m) - a for m, a in MOUTHS) > clear]


def turned(w, at, up, profile, colour, course=50, pane=52, thick=9):
    """A thing off a potter's wheel, in level courses. profile = [(height, radius)]; colour(t) for t up the profile, 0 to 1."""
    p = np.array(profile, float)
    walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    u, v = W.tangent_pair(up)
    n = max(2, int(round(walk[-1] / course)))
    for a in range(n):
        t = (a + 0.5) / n
        (h0, r0), (h1, r1), (h, r) = (tuple(np.interp(x * walk[-1], walk, p[:, j]) for j in (0, 1)) for x in (t - 0.5 / n, t + 0.5 / n, t))
        slant = math.hypot(h1 - h0, r1 - r0)
        many = max(6, int(round(math.tau * r / pane)))
        for b in range(many):
            f = math.tau * (b + 0.5 * (a % 2)) / many
            o = u * math.cos(f) + v * math.sin(f)
            go = W.unit(up * (h1 - h0) + o * (r1 - r0))
            out = W.unit(o * (h1 - h0) - up * (r1 - r0))
            w.plate(at + up * h + o * r, out, go, (math.tau * r / many * 0.92, thick, slant * 0.92), colour(t))


def gem(w, at, up, size, team):
    """A cut stone: a flat table, a sloping crown, and a point below."""
    turned(w, at, up, [(-size * 0.75, size * 0.16), (0, size * 0.62), (size * 0.32, size * 0.42)], lambda t: team, size * 0.42, size * 0.5, 7)
    w.plate(at + up * size * 0.36, up, W.tangent_pair(up)[0], (size * 0.6, 7, size * 0.6), W.BLUE)


def goblet(w, at, up, s, metal, stone):
    turned(w, at, up, [(0, 105 * s), (16 * s, 84 * s), (40 * s, 30 * s), (125 * s, 21 * s), (146 * s, 44 * s), (168 * s, 21 * s), (214 * s, 30 * s), (240 * s, 92 * s), (300 * s, 128 * s), (430 * s, 136 * s)],
           lambda t: W.BLUE if t > 0.95 or 0.36 < t < 0.44 else metal, 44)
    u, v = W.tangent_pair(up)
    for k in range(8):
        f = math.tau * k / 8
        o = u * math.cos(f) + v * math.sin(f)
        gem(w, at + up * 345 * s + o * 140 * s, o, 52 * s, stone)


def crown(w, at, up, s, metal, stone):
    """A band, eight points with a ball on each, and a stone under every point."""
    turned(w, at, up, [(0, 150 * s), (78 * s, 158 * s)], lambda t: metal, 39 * s, 56 * s, 12)
    u, v = W.tangent_pair(up)
    w.ring(at - up * 8 * s, up, 152 * s, 16, 24, 22, W.BLUE)
    for k in range(8):
        f = math.tau * k / 8
        o = u * math.cos(f) + v * math.sin(f)
        tall = 175 if k % 2 else 130
        for j in range(4):
            t = (j + 0.5) / 4
            w.plate(at + up * (84 + tall * t) * s + o * (159 + 30 * t * t) * s, o, up, (88 * (1 - 0.86 * t) * s, 11, tall / 4 * 0.94 * s), metal)
        ball = at + up * (100 + tall) * s + o * 191 * s
        w.add(ball, W.frame(up, o), (30 * s, 30 * s, 30 * s), W.BLUE)
        gem(w, at + up * 40 * s + o * 163 * s, o, 50 * s, stone)


def sword(w, at, up, s, turn, metal, stone):
    """Point down in the coins: two bevels to a blade, a guard, a wrapped grip and a stone at the end."""
    a, b = W.tangent_pair(up)
    side, flat = a * math.cos(turn) + b * math.sin(turn), b * math.cos(turn) - a * math.sin(turn)
    for k in range(9):
        z, wide = (30 + 46 * k) * s, (26 if k else 17) * s
        for h in (-1, 1):
            w.plate(at + up * z + side * h * wide / 2, W.unit(flat + side * h * 0.35), up, (wide, 9, 43 * s), W.BLUE)
    top = 455 * s
    w.rod([at + up * (top - 26 * abs(x) ** 2 * s) + side * 112 * x * s for x in np.linspace(-1, 1, 9)], 26 * s, 24 * s, 31 * s, metal, normal=flat, fill=0.94)
    for k in range(5):
        w.add(at + up * (top + (28 + 25 * k) * s), W.frame(up, W.unit(side + flat * (k % 2))), (22 * s, 22 * s, 21 * s), stone if k % 2 else metal)
    gem(w, at + up * (top + 172 * s), up, 62 * s, stone)


def finger_ring(w, at, up, s, turn, metal, stone):
    """A ring standing on its rim, its stone at the top, open in the middle."""
    a, b = W.tangent_pair(up)
    axis = a * math.cos(turn) + b * math.sin(turn)
    c = at + up * 150 * s
    side = np.cross(up, axis)
    n = 26
    for k in range(n):
        f = math.tau * k / n
        o = up * math.cos(f) + side * math.sin(f)
        g = side * math.cos(f) - up * math.sin(f)
        broad = 1 + 0.5 * max(0, math.cos(f)) ** 3
        w.plate(c + o * 158 * s, o, g, (54 * s * broad, 13, math.tau * 158 * s / n * 0.93), metal)
        w.plate(c + o * 138 * s, o, g, (30 * s, 10, math.tau * 138 * s / n * 0.90), W.BLUE)
    gem(w, c + up * 215 * s, up, 150 * s, stone)


def chest(w, at, up, s, turn, wood, lining):
    """A chest with its lid thrown back and coins to the brim: boards, iron bands, a barrel lid."""
    a, b = W.tangent_pair(up)
    x, y = a * math.cos(turn) + b * math.sin(turn), b * math.cos(turn) - a * math.sin(turn)
    X, Y, Z = 170 * s, 105 * s, 130 * s
    for h in range(3):
        z = Z * (h + 0.5) / 3
        for k in range(5):
            q = -X + 2 * X * (k + 0.5) / 5
            for e in (-1, 1):
                w.plate(at + up * z + x * q + y * Y * e, y * e, x, (Z / 3 * 0.92, 11, 2 * X / 5 * 0.94), W.BLUE if k in (1, 3) else wood)
        for k in range(3):
            q = -Y + 2 * Y * (k + 0.5) / 3
            for e in (-1, 1):
                w.plate(at + up * z + y * q + x * X * e, x * e, y, (Z / 3 * 0.92, 11, 2 * Y / 3 * 0.94), wood)
    hinge = at + up * Z - y * Y
    for j in range(6):                                         # the lid, half a barrel, open past upright
        f = math.pi * (j + 0.5) / 6
        q = up * (Y - Y * math.cos(f)) - y * (Y * 0.8 * math.sin(f) + 14 * s)
        n = W.unit(-up * math.cos(f) / 1.0 - y * math.sin(f))
        for k in range(5):
            w.plate(hinge + q + x * (-X + 2 * X * (k + 0.5) / 5), n, x, (math.pi * Y / 6 * 0.86, 11, 2 * X / 5 * 0.94), W.BLUE if k in (1, 3) else wood)
    for k in range(34):                                        # heaped coins
        f, r = k * W.GOLDEN, math.sqrt((k + 0.5) / 34)
        w.plate(at + up * (Z * 0.86 + 44 * s * (1 - r * r)) + x * X * 0.84 * r * math.cos(f) + y * Y * 0.80 * r * math.sin(f),
                W.unit(up + 0.4 * r * (x * math.cos(f) + y * math.sin(f))), x, (34 * s, 8, 34 * s), lining)


def coin(w, at, face, r, metal):
    """One great coin: a milled rim, a field, and a star struck on it."""
    u, v = W.tangent_pair(face)
    w.ring(at, face, r, 20, 26, int(math.tau * r / 34), metal, face="axis")
    for k in range(6):
        f = math.tau * k / 6
        o = u * math.cos(f) + v * math.sin(f)
        w.plate(at + o * r * 0.42, face, o, (r * 0.34, 10, r * 0.72), W.BLUE if k % 2 else metal)
    w.plate(at + face * 9, face, u, (r * 0.3, 14, r * 0.3), W.BLUE)


FLOOR = seats(17, None, [0.3, 0.7, 0.6])
WALL = seats(20, 0.20, [0.8, 0.2, 0.5])
METAL = (GOLD, JADE, GOLD, RUBY)                               # gold, green bronze and copper; each with a stone of another colour
STONE = {GOLD: RUBY, JADE: GOLD, RUBY: JADE}


def heap(d, places, wide, tall):
    """The coins bank up round whatever stands in them."""
    a = np.arccos(np.clip(np.array(places) @ d, -1, 1))
    return float((tall * np.exp(-(a / wide) ** 2)).sum())


def build(w):
    w.part = "treasure"
    for k, d in enumerate(FLOOR):                              # standing on the core
        m = (GOLD, JADE, RUBY)[k % 3]
        at, up = d * 424, d
        kind = ("goblet", "sword", "chest", "sword", "crown", "goblet", "ring")[k % 7]
        lean = W.unit(d + 0.24 * W.unit(np.cross(d, W.unit(np.array([math.sin(k), 1, math.cos(k)])))))
        if kind == "goblet":
            goblet(w, at, up, 0.86, m, STONE[m])
        elif kind == "sword":
            sword(w, at, lean, 0.88, k, m, STONE[m])
        elif kind == "chest":
            chest(w, d * 436, up, 0.95, k * 1.3, m, GOLD if m != GOLD else RUBY)
        elif kind == "crown":
            crown(w, d * 462, lean, 0.85, m, STONE[m])
        else:
            finger_ring(w, d * 442, up, 0.95, k, m, STONE[m])
    for k, d in enumerate(WALL):                               # and heaped up against the wall, all round
        m = (RUBY, GOLD, JADE)[(k * 2 + k // 5) % 3]
        at, up = d * 1078, -d
        kind = ("ring", "goblet", "coin", "crown", "chest", "sword", "coin", "goblet")[k % 8]
        lean = W.unit(-d + 0.30 * W.unit(np.cross(d, W.unit(np.array([math.cos(k), math.sin(k), 1])))))
        if kind == "goblet":
            goblet(w, at, lean, 0.95, m, STONE[m])
        elif kind == "sword":
            sword(w, at, lean, 0.88, k, m, STONE[m])
        elif kind == "chest":
            chest(w, at, up, 1.35, k * 1.7, m, GOLD if m != GOLD else RUBY)
        elif kind == "crown":
            crown(w, d * 1050, lean, 1.3, m, STONE[m])
        elif kind == "coin":
            coin(w, d * 1000, W.unit(-d + 0.5 * W.tangent_pair(d)[k % 2]), 135, m)
        else:
            finger_ring(w, d * 1062, up, 1.25, k, m, STONE[m])
    w.part = "chain"                                           # strings of pearls, slung across the hall from wall to wall
    for k in range(7):
        a, b = WALL[(3 * k) % len(WALL)], None
        side = [x for x in WALL if 0.8 < angle(a, x) < 1.35]
        if not side:
            continue
        b = side[k % len(side)]
        P = [W.unit(a * math.sin((1 - t) * angle(a, b)) + b * math.sin(t * angle(a, b))) * (1078 - 250 * math.sin(math.pi * t) ** 0.8) for t in np.linspace(0, 1, 160)]
        L = W.resample(P, 34)
        for j, p in enumerate(L):
            big = j % 6 == 3
            g = W.unit(L[min(j + 1, len(L) - 1)] - L[max(j - 1, 0)])
            w.add(p, W.frame(g, p), (34, 34, 28) if big else (17, 17, 24), (JADE, RUBY, GOLD)[k % 3] if big else W.BLUE)
            if j == len(L) // 2:
                gem(w, p - W.unit(p) * 58, -W.unit(p), 92, (JADE, RUBY, GOLD)[k % 3])
    w.part = "mouth"
    for m, a in MOUTHS:
        u, v = W.tangent_pair(m)
        n = int(math.tau * math.sin(a) * ROOF / 50)
        for k in range(n):
            f = math.tau * k / n
            d = W.unit(m * math.cos(a) + (u * math.cos(f) + v * math.sin(f)) * math.sin(a))
            w.plate(d * ROOF, d, np.cross(d, m), (30, 34, 44), W.BLUE)
    w.part = "coins"                                           # drifts of coin on the floor, a drift to a metal
    seam = lambda d: 2.1 * math.sin(3.1 * d[0] + 1) + 2.1 * math.sin(3.7 * d[1] + 2) + 2.1 * math.sin(3.3 * d[2])
    for d in W.fibonacci(1500):
        rise = min(heap(d, FLOOR, 0.17, 30), 60)
        s = seam(d)
        w.plate(d * (443 + rise), W.unit(d + 0.22 * w.rng.normal(size=3)), W.tangent_pair(d)[0], (33, 8, 33), GOLD if s > -0.9 else W.BLUE if s > -1.6 else RUBY if s > -3.2 else JADE)
    w.part = "rock"                                            # dark rock behind it all, and coins banked where things stand
    rows = 42
    for a in range(rows):
        lat = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(lat) * ROOF / 84)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            d = _T @ np.array([math.cos(lat) * math.cos(f), math.sin(lat), math.cos(lat) * math.sin(f)])
            if any(angle(d, m) < r + 0.05 for m, r in MOUTHS):
                continue
            w.plate(d * (ROOF + 10 + 5 * math.sin(7 * d[0]) * math.sin(6 * d[1] + 8 * d[2])), W.unit(d + 0.05 * w.rng.normal(size=3)), _T @ np.array([-math.sin(f), 0, math.cos(f)]), (73, 8, 78), W.BLUE)
    for k, c in enumerate(WALL):
        u, v = W.tangent_pair(c)
        for j in range(44):
            f, r = j * W.GOLDEN, 0.034 * math.sqrt(j + 1.5)
            d = W.unit(c + (u * math.cos(f) + v * math.sin(f)) * r)
            w.plate(d * (1080 - 26 * math.exp(-(r / 0.11) ** 2)), W.unit(-d + 0.3 * w.rng.normal(size=3)), u, (36, 8, 36), GOLD)
    for k, d in enumerate(x for x in W.fibonacci(170) if min(angle(x, s) for s in FLOOR) > 0.25):
        w.sow(d * 440, d, (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(200) if min(angle(x, s) for s in WALL) > 0.17 and min(angle(x, m) - a for m, a in MOUTHS) > 0.1][:45]:
        w.sow(d * (ROOF - 6), -d, W.WATER)
    Q.open_lane(w, STARTS, 100)


STARTS = ((9, 700, 0),)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


_g, _s = FLOOR[0], FLOOR[5]
_w = WALL[3]
SHOTS = {
    "whole": {"azimuth": -129, "elevation": -53, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "goblet": eye(W.unit(_s + 0.95 * W.tangent_pair(_s)[1]) * 820, _s * 640, _s, 84),
    "crown": eye(W.unit(_w - 0.62 * W.tangent_pair(_w)[1]) * 700, _w * 940, -_w, 84),
    "mouth": eye(MOUTHS[1][0] * 1340 + W.tangent_pair(MOUTHS[1][0])[0] * 90, MOUTHS[1][0] * 600, None, 74),
}
PARTS = {"nucleus": "Roundtable", "cytoplasm": ("Wreck", "clumps"), "sky": "Icecave"}
FLORA = [
    {"species": "CaveFlower", "element": "Time", "count": 8, "cap": 10, "sites": W.LEDGE, "scale": 1.7},
    {"species": "GlowThreads", "element": "Space", "count": 5, "cap": 7, "sites": W.WATER, "scale": 1.3},
    {"species": "MapLichen", "element": "Charge", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.4},
    {"species": "StarMoss", "element": "Mass", "count": 7, "cap": 10, "sites": W.CLIMB, "scale": 1.4},
    {"species": "MossBeard", "element": "Charge", "count": 7, "cap": 9, "sites": W.WATER, "scale": 1.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Centipede", "Time"), ("Flittermouse", "Mass"), ("Firefly", "Charge"), ("BoneSnake", "Space"), ("WhipSpider", "Charge"))]
HIVES = []
