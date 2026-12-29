"""The board says when it is safe to cross.

The board has been wrong before.
"""
import math

import numpy as np

import land
import world as W

KEY = "causeways"
SEED = 1697
NAME = "Cut Off Twice a Day"
DESCRIPTION = "Nine rocky islands stand on wet sand with the tide out, and a cobbled road winds from each to the next between tall marker poles. There is a castle on top of one, a chapel or a light or a single tree on others, and the sea is on its way back in along the channels. Follow the road from island to island, climb the terraces to whatever is on top, and look for the hut on stilts for anybody who left it too late."
ORIGIN = {
    "maker": "a tide that goes out a very long way and comes back faster than you can walk",
    "today": "islands here float, or sit in lakes (Skylands, An Island in a Lake on an Island)",
    "needs": "a road that is only there half the time",
}
H = W.frame([0.42, 0.77, 0.48], [0.88, -0.17, -0.45])
G0 = 456.0
N = 9
SPOTS = W.fibonacci(N) @ H.T
RADII = [142, 108, 126, 100, 138, 118, 132, 104, 122]
STEPS = [4, 3, 4, 3, 4, 3, 4, 3, 3]
RISE = 42.0


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.3 * k
    f = a * math.cos(t) + b * math.sin(t)
    return d, f, np.cross(d, f)


def _links():
    """Every island to its nearest that is already joined on, and two more to make it possible to go round."""
    on, out = [0], []
    while len(on) < N:
        _, i, j = max((SPOTS[i] @ SPOTS[j], i, j) for i in on for j in range(N) if j not in on)
        out.append((i, j))
        on.append(j)
    spare = sorted(((SPOTS[i] @ SPOTS[j], i, j) for i in range(N) for j in range(i) if (i, j) not in out and (j, i) not in out), reverse=True)
    return out + [(i, j) for _, i, j in spare[:3]]


LINKS = _links()


def lane(i, j, n=60):
    """Directions along the road between two islands. It does not go straight, because the sand does not."""
    a, b = SPOTS[i], SPOTS[j]
    s = W.unit(np.cross(a, b))
    e = math.acos(a @ b)
    out = []
    for q in range(n + 1):
        t = q / n
        d = (a * math.sin((1 - t) * e) + b * math.sin(t * e)) / math.sin(e)
        out.append(W.unit(d + s * 0.085 * math.sin(math.tau * t) * (1 if (i + j) % 2 else -1)))
    return np.array(out)


LANES = [lane(i, j) for i, j in LINKS]
ALL = np.concatenate(LANES)


def island(w, k):
    d, f, s = axes(k)
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    R, m = RADII[k], STEPS[k]
    ring = lambda e: f * math.cos(e) + s * math.sin(e)
    rough = lambda e, j: 1 + 0.10 * math.sin(3 * e + k + j) + 0.05 * math.sin(7 * e + 2 * j)
    w.part = "rock"
    for j in range(m):
        r = R * (1 - 0.68 * j / m)
        n = max(7, round(math.tau * r / 31))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = ring(e)
            w.plate(d * (G0 - 8 + RISE * (j + 0.5)) + o * r * rough(e, j), W.unit(o + d * 0.12), np.cross(d, o), (RISE * 0.96, 9, math.tau * r / n * 0.94), hue if (m - 1 - j) % 2 == 0 else W.BLUE)
    w.part = "turf"
    for j in range(m):
        r = R * (1 - 0.68 * (j + 0.5) / m)
        n = max(6, round(math.tau * r / 30))
        for i in range(n):
            e = math.tau * (i + 0.5 * ((j + 1) % 2)) / n
            o = ring(e)
            w.plate(d * (G0 - 14 + RISE * (j + 1)) + o * r * rough(e, j), d, np.cross(d, o), (0.68 * R / m - 14, 6, 0.96 * math.tau * r / n * 0.94), trim if j % 2 == 0 else W.BLUE)
    r = R * 0.32 - 8
    for i in range(6):
        o = ring(math.tau * i / 6)
        w.plate(d * (G0 - 12 + RISE * m) + o * r * 0.55, d, np.cross(d, o), (r * 0.8, 6, r * 0.6), W.BLUE)
    top = G0 + RISE * m - 8
    start = len(w.c)
    kind = k % 5
    P = lambda x, y, z: d * (top + z) + f * x + s * y
    w.part = "house"
    if kind == 0:                                                # a castle
        for x in (-1, 1):
            for y in (-1, 1):
                for h in range(4):
                    w.plate(P(22 * x, 22 * y, 14 + 27 * h), f, d, (20, 20, 26), hue if h == 3 else W.BLUE)
                w.plate(P(22 * x, 22 * y, 116), f, d, (15, 15, 20), trim)
        for h in range(5):
            w.plate(P(0, 0, 14 + 30 * h), f, d, (24, 24, 29), trim if h == 4 else W.BLUE)
        w.plate(P(0, 0, 168), f, d, (6, 6, 34), W.BLUE)
        w.plate(P(0, 15, 176), f, s, (17, 4, 24), hue)
    elif kind == 1:                                              # a chapel
        for x in (-1, 0, 1):
            for z in (-1, 1):
                w.plate(P(20 * x, 14 * z, 20), s, d, (18.5, 6, 40), W.BLUE)
                w.plate(P(20 * x, 8.5 * z, 50), W.unit(d + s * z * 1.1), f, (26, 5, 19), hue)
        for h in range(5):
            w.plate(P(42, 0, 13 + 25 * h), f, d, (22 - (8 if h == 4 else 0), 22 - (8 if h == 4 else 0), 24), hue if h > 2 else W.BLUE)
        w.plate(P(42, 0, 143), f, d, (7, 7, 26), trim)
    elif kind == 2:                                              # a light
        for h in range(6):
            r = 21 - 1.7 * h
            for i in range(6):
                o = ring(math.tau * (i + 0.5 * (h % 2)) / 6)
                w.plate(P(0, 0, 14 + 27 * h) + o * r, o, d, (r * 1.02, 5, 26), hue if h % 2 else W.BLUE)
        w.plate(P(0, 0, 176), f, d, (15, 15, 21), trim)
        w.plate(P(0, 0, 192), d, f, (32, 7, 32), hue)
        for z in (-1, 1):
            for i in range(5):
                w.plate(P((36 + 40 * i) * z, 0, 176), d, f, (8 + 5 * i, 5, 36), trim)
    elif kind == 3:                                              # three cottages
        for i in range(3):
            o = ring(math.tau * i / 3)
            t = np.cross(d, o)
            c = d * (top + 14) + o * 24
            w.plate(c, o, t, (27, 23, 29), W.BLUE)
            for z in (-1, 1):
                w.plate(c + d * 20 + o * 8 * z, W.unit(d + o * z), t, (20, 5, 32), hue if i % 2 else trim)
            w.plate(c + d * 34 + t * 10, o, d, (8, 8, 16), trim)
    else:                                                        # one tree, and a bench
        for h in range(4):
            w.plate(P(4 * math.sin(h), 0, 12 + 24 * h), f, d, (13 - 2 * h, 13 - 2 * h, 23), W.BLUE)
        for j, (r, h) in enumerate(((28, 96), (38, 116), (26, 134))):
            n = round(math.tau * r / 24)
            for i in range(n):
                o = ring(math.tau * (i + 0.5 * (j % 2)) / n)
                w.plate(P(8, 0, h) + o * r, W.unit(o + d * (0.6 * (j - 0.7))), np.cross(d, o), (22, 5, math.tau * r / n * 0.92), hue)
    land.grow(w, start, d * top, 1.45)
    w.part = "boat"                                              # drawn up, for the other half of the day
    o = ring(2.4)
    u = W.unit(d * G0 + o * (R + 42))
    g = np.cross(u, o)
    for z in (-1, 1):
        for x in (-1, 0, 1):
            w.plate(u * (G0 + 3) + g * 21 * x + np.cross(u, g) * (13 - 5 * abs(x)) * z, W.unit(np.cross(u, g) * z - u * 0.6), g + np.cross(u, g) * -0.24 * x * z, (17, 5, 21), trim)


def road(w):
    rng = np.random.default_rng(SEED)
    for q, L in enumerate(LANES):
        i, j = LINKS[q]
        P = L * G0
        e = span = land.span(P)
        n = round(span / 24)
        for m in range(n):
            t = (m + 0.5) / n * 60
            a = int(t)
            d = W.unit(L[a] + (L[min(a + 1, 60)] - L[a]) * (t - a))
            if math.acos(np.clip(d @ SPOTS[i], -1, 1)) * G0 < RADII[i] + 6 or math.acos(np.clip(d @ SPOTS[j], -1, 1)) * G0 < RADII[j] + 6:
                continue
            g = W.unit(L[min(a + 1, 60)] - L[max(a - 1, 0)])
            r = np.cross(d, g)
            w.part = "road"
            for y in (-1, 0, 1):
                w.plate(d * (G0 + 2) + r * 21 * y, d, g, (20, 7, 22.6), W.TEAMS[q % 3] if y == 0 else W.BLUE)
            if m % 3 == 0:
                w.part = "pole"
                z = 1 if m % 2 else -1
                lean = W.unit(d + r * 0.08 * rng.normal() + g * 0.08 * rng.normal())
                for h in range(3):
                    w.plate(d * G0 + r * 44 * z + lean * (14 + 29 * h), g, lean, (7, 7, 28), W.TEAMS[(q + 1) % 3] if h == 1 else W.BLUE)
                if m % 6 == 0:
                    w.plate(d * G0 + r * 44 * z + lean * 91, g, r, (9, 5, 21), W.TEAMS[(q + 1) % 3])
        if q % 3 == 0:                                           # for anybody who left it too late
            d, g = L[30], W.unit(L[31] - L[29])
            r = np.cross(d, g)
            c = d * G0 + r * 78
            w.part = "hut"
            for x in (-1, 1):
                for y in (-1, 1):
                    for h in range(3):
                        w.plate(c + g * 19 * x + r * 19 * y + d * (12 + 28 * h), g, d, (7, 7, 27), W.BLUE)
            w.plate(c + d * 88, d, g, (54, 7, 54), W.TEAMS[(q // 3 + 1) % 3])
            for x in (-1, 1):
                w.plate(c + g * 20 * x + d * 112, g, r, (38, 6, 44), W.BLUE)
                w.plate(c + g * 14 * x + d * 142, W.unit(d + g * x * 0.8), r, (37, 6, 54), W.TEAMS[(q // 3) % 3])
            for h in range(6):
                w.plate(c - r * (30 + 1.5 * (6 - h)) + d * (10 + 14 * h), d, g, (6, 5, 22), W.TEAMS[(q // 3) % 3])


def sands(w):
    """Ripples, with the sea coming back in along the low places."""
    A = H[:, 1]
    low = land.noise(SEED, 3.4)
    m = 46
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 39))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            v = float(np.asarray(low(d)).ravel()[0])
            k = int(np.argmax(SPOTS @ d))
            far = math.acos(np.clip(SPOTS[k] @ d, -1, 1)) * G0 - RADII[k]
            track = math.acos(np.clip(np.max(ALL @ d), -1, 1)) * G0
            wet = abs(v) < 0.24 and far > 26
            w.part = "tide" if wet else "sand"
            w.plate(d * (G0 - (26 if wet else 17 - 5 * math.sin(0.9 * j))), d, np.cross(A, o), (28.5, 6, math.tau * r / n * 0.95), W.TEAMS[1] if wet and abs(v) < 0.13 else W.BLUE)
            if not wet and far > 50 and track > 85 and (i + 5 * j) % 6 == 0:
                w.sow(d * (G0 - 10), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def pools(w):
    n = 0
    put = []
    for d in W.fibonacci(130) @ H.T:
        far = min(math.acos(np.clip(SPOTS[k] @ d, -1, 1)) * G0 - RADII[k] for k in range(N))
        if far < 85 or np.max(ALL @ d) > math.cos(0.24) or any(d @ q > math.cos(0.34) for q in put) or n >= 9:
            continue
        put.append(d)
        a, b = W.tangent_pair(d)
        w.part = "pool"
        for i in range(13):                                      # a ring of stones
            e = math.tau * i / 13
            o = a * math.cos(e) + b * math.sin(e)
            r = 50 + 7 * math.sin(3 * e + n)
            w.plate(d * (G0 + 1) + o * r, W.unit(d + o * 0.5), np.cross(d, o), (19, 13, 22), W.BLUE)
        w.part = "star"                                          # and who lives in it
        for i in range(5):
            e = math.tau * i / 5 + n
            o = a * math.cos(e) + b * math.sin(e)
            for x in range(2):
                w.plate(d * (G0 - 4) + o * (11 + 16 * x), d, o, (12 - 5 * x, 7, 15), W.TEAMS[n % 3])
        n += 1


def build(w):
    for k in range(N):
        island(w, k)
    road(w)
    pools(w)
    sands(w)
    land.first(w, "house", "hut", "star", "boat", "road", "pole", "rock", "turf", "pool", "tide", "sand")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def by(k, x, y, h, th, fov=80):
    d, f, s = axes(k)
    return look(d * (G0 + h) + f * x + s * y, d * (G0 + th), fov, d)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "castle": by(0, 480, 230, 330, 200),
    "chapel": by(1, 420, 260, 280, 160),
    "light": by(2, 440, 320, 360, 200),
    "road": look(LANES[0][12] * (G0 + 90), LANES[0][46] * (G0 + 80), 88),
    "hut": look(LANES[3][14] * (G0 + 130), LANES[3][32] * (G0 + 80), 84),
}
PARTS = {"nucleus": "Shattered", "membrane": "Highbridge", "cytoplasm": ("Twouponeacross", "layers"), "sky": "Trench"}
FLORA = [
    {"species": "Cattail", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonbill", "Space", 5), ("Crane", "Time", 4), ("Ray", "Mass", 4), ("Dragonfly", "Charge", 5))]
HIVES = []
