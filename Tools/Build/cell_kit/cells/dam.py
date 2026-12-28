"""Four valleys, each with a wall across the end of it, and the lake that was made by saying no to a river.

The wall is thin for what it does. It is bent into the weight of the water like a bow, so that the harder it is pushed the tighter it sits. There was
a village where the lake is now, and the top of the church still shows when the water is low.
"""
import math

import numpy as np

import land
import world as W

KEY = "dam"
SEED = 1151
NAME = "Hold It Back"
DESCRIPTION = "Four great curved dams stand across four valleys. Fly down the face of the wall between the jets, drop through the round spillway into the lake, and look for the drowned village lying on the bottom with its lamps still lit."
ORIGIN = {
    "maker": "builders that wall off a current so as to live behind it",
    "today": "water here goes where it is laid (Riverrun, Mirror Flat)",
    "needs": "water held up by a wall, with a world left underneath it",
}
H = W.frame([0.57, 0.40, 0.72], [0.8, -0.5, -0.2])
G0 = 456.0
VALE = 236.0                                                     # half the width of a valley, wall to wall
LAKE = 196.0                                                     # how deep the water stands
SITES = []
for _k, _d in enumerate(((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))):
    _D = W.unit(H @ np.array(_d, float))
    _a, _b = W.tangent_pair(_D)
    _t = (0.4, 1.9, 3.3, 5.0)[_k]
    _f = _a * math.cos(_t) + _b * math.sin(_t)
    SITES.append((_D, np.cross(_D, _f), _f))
HOLE = (96.0, -150.0)


def put(k, u, v, h=0.0):
    """A place in valley k: u across it, v down it, h above its floor."""
    D, x, f = SITES[k]
    return W.unit(D * G0 + x * u + f * v) * (G0 + h)


def arch(q, h=0.0):
    """The wall in plan: q runs from -1 to 1 along it, and it leans upstream as it goes up and then back."""
    e = q * 0.93
    R = 290.0
    return R * math.sin(e), 70 + R - R * math.cos(e) - 26 * math.sin(math.pi * min(1, h / 250)) * (1 - q * q)


def height(d):
    """The hills: a horseshoe round each lake, open where the wall is."""
    best = 0.0
    for D, x, f in SITES:
        c = D @ d
        if c < 0.35:
            continue
        u, v = d @ x / c * G0, d @ f / c * G0
        gap = abs(u) - VALE if v > -190 else math.hypot(u, v + 190) - VALE
        fade = 1.0 if v < 120 else max(0.0, 1 - (v - 120) / 190)
        h = (244 + 26 * math.sin(u * 0.021 + v * 0.016)) * math.exp(-((gap - 26) / 66.0) ** 2) * fade ** 1.3
        best = max(best, h)
    return best


def hills(w):
    N = land.noise(SEED, 3.0)
    for i, d in enumerate(W.fibonacci(2600) @ H.T):
        h = height(d)
        a, b = W.tangent_pair(d)
        s = 12 / G0
        ga, gb = ((height(W.unit(d + v * s)) - height(W.unit(d - v * s))) / 24 for v in (a, b))
        steep = math.hypot(ga, gb)
        n = W.unit(d - a * ga - b * gb)
        go = W.unit(a * ga + b * gb + d * steep * steep) if steep > 0.05 else a
        k = int(np.argmax([d @ D for D, _, _ in SITES]))
        colour = W.BLUE
        band = int(h // 34)
        if h > 40 and band % 3 == 1:
            colour = W.TEAMS[k % 3]
        w.part = "hill"
        w.plate(d * (G0 - 8 + h + (3 * N(d) if h > 20 else 0)), n, go, (25, 8, 25 * min(2.6, math.sqrt(1 + steep * steep))), colour)
        if h > 215 and i % 5 == 0:                               # pines along the tops
            t = 34 + 16 * ((i * 0.618) % 1.0)
            w.part = "pine"
            for j in range(3):
                for q in range(4):
                    e = math.tau * (q + 0.5 * (j % 2)) / 4
                    o = a * math.cos(e) + b * math.sin(e)
                    w.plate(d * (G0 + h + 9 + t * (0.18 + 0.28 * j)) + o * (9.5 - 2.6 * j), W.unit(d + 1.3 * o), W.unit(o - d), (11 - 2 * j, 4, 16 - 3 * j), W.TEAMS[(k + 1) % 3] if j else W.BLUE)
        elif i % 43 == 0:
            w.sow(d * (G0 + h), d, (W.BED, W.CLIMB)[(i // 43) % 2])


def wall(w, k):
    D, x, f = SITES[k]
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    rows, cols = 9, 22
    top = 236.0
    for j in range(rows):
        h = top * (j + 0.5) / rows
        for i in range(cols):
            q = ((i + 0.5 + 0.0 * j) / cols - 0.5) * 2
            p, p1, p0 = (put(k, *arch(v, h), h) for v in (q, q + 0.03, q - 0.03))
            up = W.unit(put(k, *arch(q, h + 8), h + 8) - put(k, *arch(q, h - 8), h - 8))
            t = W.unit(p1 - p0)
            n = np.cross(t, up)
            w.part = "wall"
            if j in (2, 5) and i in (5, 8, 13, 16):              # the gates
                continue
            w.plate(p, n, t, (top / rows * 0.94, 17 - 0.9 * j, 2 * 0.93 * 290 / cols * (G0 + h) / G0 * 0.94), team if (i // 2 + j) % 6 == 0 else W.BLUE)
    w.part = "crest"                                             # the road along the top, with its lamps and two towers
    pts = np.array([put(k, *arch(q, top), top + 10) for q in np.linspace(-1.02, 1.02, 60)])
    w.rod(pts, 34, 7, 30, lambda i, n: other if i % 3 == 1 else W.BLUE, normal=lambda c: c, fill=0.94)
    for q in np.linspace(-0.92, 0.92, 13):
        c = put(k, *arch(q, top), top + 16)
        u = W.unit(c)
        w.plate(c + u * 17, f, u, (4, 4, 32), W.BLUE)
        w.plate(c + u * 37, u, f, (13, 7, 13), team)
    for z in (-0.40, 0.40):
        c = put(k, *arch(z, top), top + 14)
        u = W.unit(c)
        for i in range(6):
            e = math.tau * i / 6
            o = x * math.cos(e) + W.unit(f - u * (f @ u)) * math.sin(e)
            w.part = "tower"
            for j in range(2):
                w.plate(c + o * 17 + u * (17 + 33 * j) - f * 40, o, u, (17, 5, 31), W.BLUE if j == 0 else other)
            w.plate(c + o * 11 + u * 79 - f * 40, W.unit(o + 0.8 * u), W.unit(u - 0.8 * o), (17, 4, 28), team)


def jets(w, k):
    """Water let go: a rope of it out of each gate, falling into the pool, and mist where it lands."""
    D, x, f = SITES[k]
    team = W.TEAMS[(k + 2) % 3]
    for j, i in ((5, 5), (5, 16), (2, 8), (2, 13), (5, 8), (5, 13), (2, 5), (2, 16)):
        q = ((i + 0.5) / 22 - 0.5) * 2
        h = 236.0 * (j + 0.5) / 9
        u0, v0 = arch(q, h)
        fly = 175 if j == 5 else 118
        pts = [put(k, u0 * (1 - 0.35 * t) - 0.0, v0 + 8 + fly * t, h * (1 - t * t) + 3) for t in np.linspace(0.02, 1, 26)]
        w.part = "jet"
        for z in (-1, 1):
            w.rod(np.array(pts) + x * z * 6, 10, 9, 21, lambda m, n, z=z: team if (m + (z > 0)) % 4 else W.BLUE, normal=lambda c: x, fill=0.92)
        w.part = "mist"
        c = pts[-1]
        for m in range(9):
            e = math.tau * m / 9
            o = x * math.cos(e) + f * math.sin(e)
            w.plate(c + o * (17 + 5 * (m % 3)) + W.unit(c) * (10 + 13 * (m % 3)), o, W.unit(W.unit(c) + 0.6 * o), (7, 4, 16), team if m % 3 == 0 else W.BLUE)
    w.part = "house"                                             # the power house at the foot, with a round roof
    for i in range(5):
        for e in (0.35, 1.05, 1.75, 2.45, 3.0 - 0.2):
            c = put(k, -96 + 48 * i, 214, 12)
            u = W.unit(c)
            o = f * math.cos(e) + u * math.sin(e)
            w.plate(c + o * 30, o, x, (19, 5, 43), W.TEAMS[(k + 1) % 3] if i % 2 else W.BLUE)


def lake(w, k):
    """The skin of the water, thin enough to break, with rings on it and the round spillway let into it like a plughole."""
    D, x, f = SITES[k]
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    s = 33.0
    w.part = "water"
    for i in range(-9, 10):
        for j in range(-13, 5):
            u, v = (i + 0.5 * (j % 2)) * s, j * s * 0.92
            gap = abs(u) - VALE if v > -190 else math.hypot(u, v + 190) - VALE
            if gap > -52 or abs(u) > 262 or v > arch(max(-1, min(1, u / 236)), LAKE)[1] - 30:
                continue
            r = math.hypot(u - HOLE[0], v - HOLE[1])
            if r < 66 or math.hypot(u + 84, v + 214) < 27:
                continue
            p = put(k, u, v, LAKE + 3 * math.sin(r * 0.11))
            w.plate(p, W.unit(p), f, (30, 4, 27.5), other if int(r // 46) % 3 == 0 else W.BLUE)
    w.part = "spillway"
    for m, (r, h) in enumerate(((60, LAKE + 2), (46, LAKE - 14), (37, LAKE - 38), (33, LAKE - 66), (33, LAKE - 94), (36, LAKE - 122))):
        n = 12
        for i in range(n):
            e = math.tau * (i + 0.5 * (m % 2)) / n
            o = x * math.cos(e) + f * math.sin(e)
            c = put(k, HOLE[0] + r * math.cos(e), HOLE[1] + r * math.sin(e), h)
            u = W.unit(c)
            tilt = (2.2, 0.8, 0.25, 0, 0, -0.1)[m]
            w.plate(c, W.unit(o - tilt * -1 * u), W.unit(u + tilt * o), (math.tau * r / n * 0.86, 5, (17, 22, 26, 25, 25, 25)[m]), team if m % 2 == 0 else W.BLUE)
    for m in range(5):                                           # small boats that have noticed
        u, v = ((-120, -60), (30, -290), (-60, -330), (10, -20), (-150, -200))[m]
        c = put(k, u, v, LAKE + 9)
        n = W.unit(c)
        g = W.unit(x * math.cos(1.3 * m) + f * math.sin(1.3 * m))
        w.part = "boat"
        for z in (1, -1):
            w.plate(c + np.cross(n, g) * z * 6, W.unit(np.cross(n, g) * z - 0.5 * n), g, (12, 4, 36), other)
        w.plate(c + n * 26, np.cross(n, g), n, (4, 4, 42), W.BLUE)
        w.plate(c + n * 27 + g * 11, np.cross(n, g), W.unit(n + 0.25 * g), (17, 3, 33), team)


def village(w, k):
    """On the bottom: a street of small houses with lit windows, and a church whose spire comes up through the lake."""
    D, x, f = SITES[k]
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    for m in range(9):
        u = (-34 if m % 2 else 26) - 18
        v = -330 + 36 * m
        if math.hypot(u - HOLE[0], v - HOLE[1]) < 58 or math.hypot(u + 84, v + 214) < 50:
            continue
        c = put(k, u, v, -4)
        n = W.unit(c)
        a = W.unit(x - n * (x @ n))
        g = np.cross(n, a)
        w.part = "cottage"
        for z in (1, -1):
            w.plate(c + n * 14 + a * z * 13, a * z, n, (29, 4, 25), W.BLUE)
            w.plate(c + n * 14 + g * z * 14, g * z, n, (21, 4, 25), W.BLUE)
            w.plate(c + n * 36 + a * z * 9, W.unit(n + 0.9 * a * z), g, (22, 4, 34), team if m % 3 else other)
        w.part = "lamp"
        w.plate(c + n * 15 - a * (15.8 if u > 0 else -15.8), a, n, (8, 3, 10), other)
    c = put(k, -84, -214, -4)
    n = W.unit(c)
    a = W.unit(x - n * (x @ n))
    g = np.cross(n, a)
    w.part = "church"
    for j in range(4):
        for o, t in ((a, g), (-a, g), (g, a), (-g, a)):
            w.plate(c + n * (17 + 32 * j) + o * 16, o, n, (27, 5, 30), W.BLUE if j != 3 else other)
    for j in range(5):
        r = 17 * (1 - j / 5.4)
        for i in range(4):
            e = math.tau * (i + 0.5) / 4
            o = a * math.cos(e) + g * math.sin(e)
            w.plate(c + n * (146 + 24 * j) + o * r * 0.8, W.unit(o + 0.15 * n), W.unit(n - 0.15 * o), (r * 1.15 + 2, 4, 22), team)
    w.plate(c + n * 274, a, n, (4, 4, 26), W.BLUE)
    w.plate(c + n * 278, a, g, (4, 4, 16), W.BLUE)


def rain(w, k):
    """Where it all comes from: a cloud over the lake with its flat dark foot, letting down rain in slanting lines."""
    D, x, f = SITES[k]
    team = W.TEAMS[(k + 2) % 3]
    c = put(k, 20, -180, 465)
    u = W.unit(c)
    a = W.unit(x - u * (x @ u))
    b = np.cross(u, a)
    w.part = "cloud"
    for p, q, z, R in ((0, 0, 0, 92), (112, 22, -10, 66), (-114, -16, -8, 70), (22, 104, -14, 58), (-30, -106, -12, 60), (186, -6, -20, 40)):
        for j, la in enumerate((0.10, 0.48, 0.90, 1.32)):
            n = max(4, round(math.tau * R * math.cos(la) / 33))
            for i in range(n):
                e = math.tau * (i + 0.5 * (j % 2)) / n
                o = (a * math.cos(e) + b * math.sin(e)) * math.cos(la) + u * math.sin(la)
                at = c + a * p + b * q + u * z + o * R
                w.plate(at, o, np.cross(u, o), (R * 0.36, 6, math.tau * R * math.cos(la) / n * 0.88), W.BLUE if j else team)
    w.part = "rain"
    for m, o in enumerate(W.fibonacci(64)):
        p, q = o[0] * 165, o[1] * 120
        top = c + a * p + b * q - u * 26
        for j in range(4):
            at = top - (u + 0.22 * a) * (44 * j + 30 * ((m * 0.618) % 1.0))
            w.plate(at, a, u + 0.22 * a, (4, 4, 25), team if (m + j) % 3 == 0 else W.BLUE)


def river(w, k):
    """What is let through runs on round the world to the back of the next valley's hills."""
    D, x, f = SITES[k]
    w.part = "river"
    for z in range(-2, 3):
        pts = [put(k, z * 24 + 38 * math.sin(v * 0.012 + k), v, 8 + 2 * math.sin(v * 0.05 + z)) for v in np.linspace(330, 740, 40)]
        w.rod(np.array(pts), 20, 5, 29, lambda i, n, z=z: W.TEAMS[(k + 2) % 3] if (i + z) % 5 == 0 else W.BLUE, normal=lambda c: c, fill=0.92)


def build(w):
    for k in range(4):
        wall(w, k)
        jets(w, k)
        lake(w, k)
        village(w, k)
        river(w, k)
        rain(w, k)
    hills(w)
    for m, d in enumerate(W.fibonacci(22) @ H.T):                # gulls over the water
        a, b = W.tangent_pair(d)
        c = d * (900 + 150 * ((m * 0.618) % 1.0))
        g = a * math.cos(2.4 * m) + b * math.sin(2.4 * m)
        s = np.cross(d, g)
        w.part = "gull"
        w.plate(c, d, g, (12, 9, 44), W.BLUE)
        for z in (1, -1):
            v = W.unit(s * z + 0.45 * d)
            q = W.unit(s * z - 0.30 * d - 0.35 * g)
            w.plate(c + v * 27, np.cross(v, g), v, (21, 4, 42), W.BLUE)
            w.plate(c + v * 48 + q * 22, np.cross(q, g), q, (15, 4, 42), W.TEAMS[m % 3])
    land.first(w, "lamp", "church", "cottage", "crest", "tower", "spillway", "wall", "boat", "jet", "water", "house", "cloud", "rain", "gull", "pine", "hill", "river", "mist")


def look(k, a, b, fov=88):
    p, q = put(k, *a), put(k, *b)
    return {"pos": p.tolist(), "target": q.tolist(), "fov": fov, "up": W.unit(q).tolist()}


SHOTS = {
    "whole": {"azimuth": 45, "elevation": 30, "radius": 960, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "face": look(0, (60, 520, 230), (0, 90, 130)),
    "lake": look(1, (-150, 330, 520), (0, -130, 180), 80),
    "under": look(0, (20, -60, 110), (-60, -250, 60), 98),
    "spillway": look(2, (-40, -40, 330), (HOLE[0], HOLE[1], 170), 80),
    "road": look(3, (-270, 230, 330), (90, 90, 220), 88),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Oars", "cytoplasm": ("Quietafternoon", "streams"), "sky": "Nottired"}
FLORA = [
    {"species": "Lupin", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 7), ("Crane", "Time", 3), ("Firefly", "Charge", 6), ("Beetle", "Mass", 4))]
HIVES = []
