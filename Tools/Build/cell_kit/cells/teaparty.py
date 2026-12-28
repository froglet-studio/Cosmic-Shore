"""Tea for giants: four teapots pouring at once into cups as big as arenas, with the tea hanging in the air between spout and cup.

Every vessel is one outline turned round an axis and laid in courses, open at the top, so a pot is a hall and a cup is a bowl to dive into.
Each pour is a rope of strands on a falling curve that twists as it goes. Cakes with a slice gone, spoons and sugar stand round about.
"""
import math

import numpy as np

import detail
import setting
import world as W

KEY = "teaparty"
SEED = 487
NAME = "Tea for Giants"
DESCRIPTION = "Four great teapots tip and pour, and the tea hangs in the air on its way to the cup. Dive in at a lid, shoot out through the spout, and follow the stream down into the bowl. There is cake."
ORIGIN = {
    "maker": "a sac that fills, leans, and empties itself into the next one along",
    "today": "a creature keeps what it has eaten until it dies (ECOSYSTEM 41.3.3)",
    "needs": "a store that can be passed on, and somebody holding out a cup",
}
F = W.frame([0.22, 0.88, 0.42], [0.95, -0.14, -0.28])


def turned(w, o, up, a, prof, m, team, S, gap=None, thick=8):
    """Courses round an axis: prof is (radius, height, trim?) from foot to lip. gap(q, i) leaves a piece out."""
    b = np.cross(up, a)
    for q, ((r0, h0, _), (r1, h1, tm)) in enumerate(zip(prof, prof[1:])):
        for i in range(m):
            if gap and gap(q, i):
                continue
            e = math.tau * (i + 0.5) / m
            x = a * math.cos(e) + b * math.sin(e)
            t = b * math.cos(e) - a * math.sin(e)
            go = x * (r1 - r0) + up * (h1 - h0)
            L = np.linalg.norm(go) * S
            w.plate(o + (x * (r0 + r1) / 2 + up * (h0 + h1) / 2) * S, np.cross(t, go), go, ((r0 + r1) * S * math.tan(math.pi / m) * 0.94, thick, L * 0.94), tm(i) if callable(tm) else tm)


def tube(w, pts, rad, m, team, k=0.92, gap=0, thick=7):
    """A pipe of panels along a curve, with a radius for every point."""
    P = np.array(pts)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    n = W.unit(np.cross(T[0], P[0]) + 1e-6)
    for i in range(len(P) - 1):
        t = W.unit(P[i + 1] - P[i])
        n = W.unit(n - t * (n @ t))
        x = np.cross(t, n)
        r = (rad[i] + rad[i + 1]) / 2
        for g in range(m):
            if gap and (g + 2 * i) % gap == 0:
                continue
            e = math.tau * (g + 0.5) / m
            o = n * math.cos(e) + x * math.sin(e)
            w.plate((P[i] + P[i + 1]) / 2 + o * r, o, t, (2 * r * math.tan(math.pi / m) * 0.93, thick, np.linalg.norm(P[i + 1] - P[i]) * k), team(i, g) if callable(team) else team)


def bez(p, n):
    p = np.array(p, float)
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t * t * p[2] + t ** 3 * p[3]


# each pot stands off the core at d, leans toward its cup, and pours along the ground's curve
POTS = [(F @ W.unit(v), F @ W.unit(g)) for v, g in (
    ((1, 1, 1), (-1, 0.1, 0.9)), ((-1, -1, 1), (0.9, 0.2, 1.1)), ((-1, 1, -1), (0.1, -1, -1.05)), ((1, -1, -1), (0.2, 1, -0.8)))]


def frame_of(k):
    d, g = POTS[k]
    g = W.unit(g - d * (g @ d))
    c = math.cos(0.50)
    s = math.sin(0.50)
    up = d * c + g * s                                           # the pot's own up, tipped toward the cup
    fwd = g * c - d * s
    return d, g, up, fwd, np.cross(up, fwd)


POT_AT = 770.0
POT, CAKE, CUP = W.TEAMS                                         # one colour to a kind of thing, white where it is trimmed or iced


def pot(w, k):
    d, g, up, fwd, x = frame_of(k)
    A, B, C = POT, POT, W.BLUE
    o = d * POT_AT - g * 90

    def at(f, h, s=0.0):
        return o + fwd * f + up * h + x * s
    w.part = "pot"
    band = lambda i: C if i % 3 == 0 else A
    prof = [(66, -128, A), (80, -112, B), (122, -84, A), (152, -40, A), (160, 8, band), (146, 52, A), (112, 86, A), (74, 104, B)]
    m = 18

    def gap(q, i):
        e = math.tau * (i + 0.5) / m                             # the way out through the spout, and two panes to see by
        return (math.cos(e) > 0.93 and q in (2, 3)) or (q == 5 and i % 9 == 4)
    turned(w, o, up, fwd, prof, m, A, 1.0, gap)
    w.part = "lid"                                               # the lid, knocked open and hanging by its rim
    lu = W.unit(up * 0.72 - fwd * 0.70)
    lo = at(-88, 158)
    turned(w, lo, lu, W.unit(np.cross(lu, x)), [(80, 0, B), (74, 12, B), (48, 32, A), (16, 42, A)], 12, B, 1.0)
    turned(w, lo + lu * 46, lu, x, [(8, 0, C), (19, 12, C), (19, 26, C), (6, 38, C)], 7, C, 1.0)
    w.part = "spout"
    pts = bez([at(128, -46), at(212, -42), at(196, 52), at(262, 92)], 9)
    tube(w, pts, np.linspace(47, 24, 9), 9, lambda i, g_: B if i == 7 else A)
    w.part = "handle"
    pts = bez([at(-128, 66), at(-290, 96), at(-282, -92), at(-138, -62)], 13)
    for i in range(12):
        t = W.unit(pts[i + 1] - pts[i])
        n = W.unit(np.cross(t, x))
        L = np.linalg.norm(pts[i + 1] - pts[i])
        for s in (-1, 1):
            w.plate((pts[i] + pts[i + 1]) / 2 + n * s * 10, n, t, (30, 8, L * 0.96), B)
            w.plate((pts[i] + pts[i + 1]) / 2 + x * s * 18, x, t, (14, 7, L * 0.96), C)
    w.sow(at(-60, 118), up, W.BASKET)
    w.sow(at(0, 60, 158), x, W.CLIMB)
    w.sow(at(0, -20, -168), -x, W.LEDGE)
    return at(262, 92), W.unit(fwd * 0.62 + up * 0.42)


def cup_at(k):
    d, g = POTS[k]
    g = W.unit(g - d * (g @ d))
    v = 0.60
    return W.unit(d * math.cos(v) + g * math.sin(v)), g


def cup(w, k):
    c, g = cup_at(k)
    g = W.unit(g - c * (g @ c))
    A, B, C = CUP, CUP, W.BLUE
    o = c * 478
    w.part = "saucer"
    turned(w, o, c, g, [(50, -6, A), (96, -4, B), (138, 6, A), (172, 24, A), (182, 32, C)], 24, A, 1.0)
    w.part = "cup"
    turned(w, o, c, g, [(48, 0, B), (56, 14, B), (90, 34, B), (116, 68, B), (128, 108, lambda i: C if i % 3 else B), (138, 146, B), (144, 156, A)], 18, B, 1.0)
    w.part = "handle"
    b = np.cross(c, g)
    pts = bez([o + b * 124 + c * 122, o + b * 214 + c * 140, o + b * 196 + c * 34, o + b * 104 + c * 52], 9)
    for i in range(8):
        t = W.unit(pts[i + 1] - pts[i])
        w.plate((pts[i] + pts[i + 1]) / 2, np.cross(t, g), t, (26, 12, np.linalg.norm(pts[i + 1] - pts[i]) * 0.95), A)
    w.part = "tea"                                               # rings going out from where the stream lands
    for q, r in enumerate((30, 56, 82, 106)):
        m = max(8, round(math.tau * r / 34))
        for i in range(m):
            e = math.tau * (i + 0.5 * (q % 2)) / m
            u = g * math.cos(e) + b * math.sin(e)
            w.plate(o + c * (104 + 5 * math.cos(q * 2.2)) + u * r, W.unit(c + u * 0.35 * math.sin(q * 2.2)), np.cross(c, u), (17, 5, math.tau * r / m * 0.92), W.BLUE if q % 2 else POT)
    w.part = "splash"
    for i in range(9):
        e = math.tau * i / 9
        u = g * math.cos(e) + b * math.sin(e)
        w.plate(o + c * 136 + u * 38, W.unit(u - c * 0.5), W.unit(c + u * 0.5), (12, 5, 38), W.BLUE)
        w.plate(o + c * 172 + u * 58, u, W.unit(c + u), (11, 8, 14), W.BLUE)
    w.sow(o + c * 6 + g * 214, c, W.BED)
    w.sow(o + c * 2 - g * 214, c, W.WATER)
    return o + c * 112


def pour(w, k, p0, v0, p1):
    """The stream: seven strands that cling at the spout, twist, and spread a little before they land."""
    c, _ = cup_at(k)
    L = np.linalg.norm(p1 - p0)
    P = bez([p0, p0 + v0 * L * 0.42, p1 + c * L * 0.55, p1 + c * 26], 15)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    n = W.unit(np.cross(T[0], c) + 1e-6)
    N = []
    for t in T:
        n = W.unit(n - t * (n @ t))
        N.append(n)
    w.part = "stream"
    for s in range(7):
        pts = []
        for i in range(len(P)):
            f = i / (len(P) - 1)
            e = math.tau * s / 7 + 3.4 * f
            r = 15 + 11 * math.sin(math.pi * f) ** 2 + 4 * f
            pts.append(P[i] + (N[i] * math.cos(e) + np.cross(T[i], N[i]) * math.sin(e)) * r)
        for i in range(len(P) - 1):
            t = pts[i + 1] - pts[i]
            u = (pts[i] + pts[i + 1]) / 2 - (P[i] + P[i + 1]) / 2
            w.plate((pts[i] + pts[i + 1]) / 2, u, t, (13, 6, np.linalg.norm(t) * 0.95), W.BLUE if s % 2 else POT)
    return P


def steam(w, o, up, a, team):
    b = np.cross(up, a)
    w.part = "steam"
    for s in range(3):
        pts = []
        for i in range(12):
            f = i / 11
            e = math.tau * s / 3 + 2.6 * f + 0.7 * math.sin(4 * f)
            r = 34 + 62 * f
            pts.append(o + up * (30 + 270 * f) + (a * math.cos(e) + b * math.sin(e)) * r)
        for i in range(11):
            t = pts[i + 1] - pts[i]
            m = (pts[i] + pts[i + 1]) / 2
            if np.linalg.norm(m) > 1130:
                break
            w.plate(m, np.cross(t, up) + a * 0.01, t, (30 * math.sin(math.pi * (i + 1) / 13) + 6, 5, np.linalg.norm(t) * 0.90), team)


CAKES = [W.unit(-POTS[k][0] - 0.12 * POTS[k][1]) for k in range(4)]


def cake(w, k):
    """Three tiers with one slice out, so the inside is a stair of rooms; icing over each edge, and candles on top."""
    d = CAKES[k]
    a, b = W.tangent_pair(d)
    A, B, C = CAKE, W.BLUE, CAKE
    w.part = "stand"
    turned(w, d * 458, d, a, [(70, 0, C), (40, 14, C), (22, 40, C), (22, 74, C), (60, 92, C), (182, 100, C)], 16, C, 1.0)
    z = 562.0
    for q, (r, h) in enumerate(((150, 84), (106, 76), (64, 68))):
        m = (20, 16, 10)[q]
        out = lambda i: i < round(m * 0.17)                      # the slice that has gone
        w.part = "cake"
        for j in range(2):
            for i in range(m):
                if out(i):
                    continue
                e = math.tau * (i + 0.5) / m
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(d * (z + h * (0.25 + 0.5 * j)) + o * r, o, d, (2 * r * math.tan(math.pi / m) * 0.94, 9, h * 0.46), A)
        for e in (0.0, math.tau * round(m * 0.17) / m):          # the cut faces, in layers
            o = a * math.cos(e) + b * math.sin(e)
            t = b * math.cos(e) - a * math.sin(e)
            for j in range(4):
                w.plate(d * (z + h * (j + 0.5) / 4) + o * r * 0.56, t, o, (h * 0.21, 7, r * 0.72), W.BLUE if j % 2 else A)
        w.part = "icing"
        inner = (106, 64, 0)[q]
        for i in range(m):
            if out(i):
                continue
            e = math.tau * (i + 0.5) / m
            o = a * math.cos(e) + b * math.sin(e)
            t = np.cross(d, o)
            w.plate(d * (z + h + 4) + o * (r + inner) / 2, d, t, (r - inner - 4, 7, (r + inner) * math.tan(math.pi / m) * 0.93), B)
            drip = 20 + 13 * math.sin(2.4 * i + q)
            w.plate(d * (z + h - drip / 2) + o * (r + 10), o, d, (2 * r * math.tan(math.pi / m) * 0.72, 7, drip), B)
        z += h + 9
    w.part = "candle"
    for i in range(6):
        e = math.tau * (i + 0.9) / 6
        o = a * math.cos(e) + b * math.sin(e)
        p = d * z + o * 42
        w.rod([p, p + d * 62], 9, 9, 31, CUP)
        for s in range(3):
            g = math.tau * s / 3
            v = a * math.cos(g) + b * math.sin(g)
            w.plate(p + d * 82 + v * 7, W.unit(v + d * 0.25), d, (11, 5, 24), B)
    w.sow(d * 462 + a * 200, d, W.BED)
    w.sow(d * 462 - b * 200, d, W.WATER)
    w.sow(d * (z + 10), d, W.BASKET)


def spoon(w, k):
    """A teaspoon left leaning on the saucer, its bowl a dish big enough to turn in."""
    c, g = cup_at(k)
    g = W.unit(g - c * (g @ c))
    b = np.cross(c, g)
    lie = W.unit(-b * 0.86 + g * 0.5)
    x = np.cross(c, lie)
    o = c * 530 + x * 178 - lie * 150
    team = CUP
    w.part = "spoon"
    for q, (r, dip) in enumerate(((14, -20), (30, -11), (43, 4))):
        m = (6, 10, 14)[q]
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            u = lie * math.cos(e) * 1.4 + x * math.sin(e)
            w.plate(o + u * r + c * dip, W.unit(c - W.unit(u) * 0.45 * q), np.cross(c, W.unit(u)), (14, 6, math.tau * r * 1.2 / m * 0.88), team)
    pts = [o + lie * (62 + 34 * i) + c * (6 + 26 * math.sin(0.33 * i)) for i in range(9)]
    for i in range(8):
        t = pts[i + 1] - pts[i]
        w.plate((pts[i] + pts[i + 1]) / 2, c, t, (12 + (14 if i > 5 else 0), 9, np.linalg.norm(t) * 0.94), team if i < 6 else W.BLUE)


def table(w):
    """The cloth: a white check, with sugar and spoons where there is room."""
    room = detail.Room(w)
    rng = np.random.default_rng(SEED)
    w.part = "cloth"
    axis, u, v = F[:, 1], F[:, 0], F[:, 2]
    rows = 30
    for q in range(rows):
        l = -math.pi / 2 + math.pi * (q + 0.5) / rows
        m = max(4, 2 * round(math.cos(l) * rows))
        for i in range(m):
            if (i // 2 + q // 2) % 2:
                continue
            e = math.tau * (i + 0.5) / m
            d = axis * math.sin(l) + (u * math.cos(e) + v * math.sin(e)) * math.cos(l)
            if not room.free(d * 457, 20, 1):
                continue
            w.plate(d * 457, d, axis - d * (axis @ d), (math.tau * math.cos(l) * 446 / m * 0.9, 5, 43), W.BLUE)
    w.part = "sugar"
    n = 0
    for d in W.fibonacci(90):
        d = W.unit(d + 0.08 * rng.normal(size=3))
        S = float(rng.uniform(22, 34))
        c = d * (454 + S)
        if n >= 13 or not room.free(c, S * 1.9, 4):
            continue
        a, b = W.tangent_pair(d)
        tilt = float(rng.uniform(0, 1.5))
        a, b = a * math.cos(tilt) + b * math.sin(tilt), b * math.cos(tilt) - a * math.sin(tilt)
        for nn, l in ((a, d), (-a, d), (b, d), (-b, d), (d, a)):
            for s in (-1, 1):
                sd = np.cross(nn, l)
                w.plate(c + nn * S + sd * s * S * 0.49, nn, l, (S * 0.90, 6, S * 1.86), W.BLUE)
        n += 1
        room.see()


def dropped(w):
    """Sugar and biscuits, on their way to a cup or past it."""
    e = setting.Empty(w, W.unit(np.array([math.cos(math.radians(26)) * 0.5, math.sin(math.radians(26)), math.cos(math.radians(26)) * 0.866])), 330)
    for k, p in enumerate(e.places(62, 82, 215)):
        q = W.unit(p)
        n = W.unit(q * math.cos(1.7 * k) + W.tangent_pair(q)[k % 2] * math.sin(1.7 * k))
        R = min(66, 0.62 * float(e.clear(p)[0]))
        if k % 5 < 2:
            w.part = "biscuit"
            setting.biscuit(w, p, n, R, W.TEAMS[2], W.TEAMS[1])
        else:
            w.part = "sugar"
            for j in range(3):
                a = 2.1 * j + k
                x, y = W.tangent_pair(n)
                setting.sugar(w, p + (x * math.cos(a) + y * math.sin(a)) * R * 0.85 + n * R * 0.5 * (j - 1), W.unit(n + x * math.cos(3 * j + k)), R * 0.38, W.BLUE if j else W.TEAMS[0])


def build(w):
    for k in range(4):
        p0, v0 = pot(w, k)
        p1 = cup(w, k)
        pour(w, k, p0, v0, p1)
        d, g, up, fwd, x = frame_of(k)
        steam(w, d * POT_AT - g * 90 + up * 120 + fwd * 30, W.unit(up + d), fwd, W.BLUE)
        cake(w, k)
        spoon(w, k)
    dropped(w)
    table(w)


def shot(k, f, h, s, tf, th, ts, fov=88):
    d, g, up, fwd, x = frame_of(k)
    o = d * POT_AT - g * 90
    q = lambda f, h, s: o + fwd * f + up * h + x * s
    return {"pos": q(f, h, s).tolist(), "target": q(tf, th, ts).tolist(), "fov": fov, "up": d.tolist()}


def cup_shot(k, r, h, th, fov=88):
    c, g = cup_at(k)
    b = np.cross(c, g)
    return {"pos": (c * (478 + h) + W.unit(g - b) * r).tolist(), "target": (c * (478 + th)).tolist(), "fov": fov, "up": c.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "pouring": shot(0, 190, 60, 560, 170, -20, 0, 82),
    "inside": shot(1, -110, 20, 20, 150, -46, 0, 100),
    "cup": cup_shot(2, 330, 300, 90, 84),
    "cake": {"pos": (CAKES[0] * 790 + W.unit(W.tangent_pair(CAKES[0])[0] + 0.5 * W.tangent_pair(CAKES[0])[1]) * 380).tolist(),
             "target": (CAKES[0] * 660).tolist(), "fov": 80, "up": CAKES[0].tolist()},
    "side": shot(3, 60, 200, -520, 60, -40, 0, 86),
}
PARTS = {"nucleus": "Crockery", "membrane": "Itisquitesafe", "cytoplasm": ("Spoon", "streams"), "sky": "Harbour"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Marram", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.5},
    {"species": "RockJasmine", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Fiddlehead", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BASKET, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ladybird", "Mass", 6), ("Silkmoth", "Space", 4), ("Hare", "Charge", 4), ("Swallow", "Time", 5))]
HIVES = []
