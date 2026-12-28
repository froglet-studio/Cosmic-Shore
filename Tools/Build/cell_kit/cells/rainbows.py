"""A storm going over, at the minute the sun gets in under it.

A rainbow is not anywhere. It is an angle, forty-two degrees off the light, and everybody sees a different one; the second, fainter bow outside
it has its colours the other way round because its light has been turned twice in the drop. Here they have been made to stay put.
"""
import math

import numpy as np

import land
import world as W

KEY = "rainbows"
SEED = 1039
NAME = "Sun Coming Through"
DESCRIPTION = "Thunderheads tower over wet fields, lightning is still walking about under them, and the sun has just got in at the side. Fly under the rainbow, then along it, and find out what is at the end."
ORIGIN = {
    "maker": "nobody; it is what light does to a crowd of falling drops",
    "today": "light in a cell comes from its core and bends for nothing (Docs/CELL_PARTS.md)",
    "needs": "a shape made only of the angle it is seen from",
}
H = W.frame([0.66, 0.29, 0.69], [0.7, 0.4, -0.5])
G0 = 456.0
CLOUDS = [W.unit(H @ d) for d in W.fibonacci(8)]
rng = np.random.default_rng(SEED)
# the great circle each bow stands across, by the two clouds it springs between
BOWS = [(0, 3, 330), (2, 5, 300), (4, 7, 330), (1, 6, 270)]


def cloud(w, k):
    """A thunderhead: a flat dark foot, heaped domes, and the top drawn out flat where the sky stops it."""
    d = CLOUDS[k]
    a, b = W.tangent_pair(d)
    a = a * math.cos(1.3 * k) + b * math.sin(1.3 * k)
    b = np.cross(d, a)
    team = W.TEAMS[k % 3]
    base = 770 + 22 * math.sin(2.1 * k)
    puffs = [(0, 0, 72, 92)]
    for i in range(6):
        e = math.tau * i / 6 + k
        puffs.append((92 * math.cos(e), 92 * math.sin(e), 34 + 12 * math.sin(3 * i), 60 + 9 * math.sin(2 * i + k)))
    for i in range(4):
        e = math.tau * i / 4 + 0.6 * k
        puffs.append((44 * math.cos(e), 44 * math.sin(e), 128 + 10 * math.sin(2 * i), 52))
    puffs.append((0, 0, 190, 56))
    C = [(d * (base + h) + a * x + b * y, R) for x, y, h, R in puffs]
    for m, (c, R) in enumerate(C):
        rows = max(5, round(math.pi * R / 29))                   # courses round each dome, so the heaps look heaped
        for v in range(rows):
            la = math.pi * ((v + 0.5) / rows - 0.5)
            n = max(3, round(math.tau * R * math.cos(la) / 30))
            for u in range(n):
                e = math.tau * (u + 0.5 * (v % 2)) / n
                o, t = a * math.cos(e) + b * math.sin(e), b * math.cos(e) - a * math.sin(e)
                q = o * math.cos(la) + d * math.sin(la)
                p = c + q * R
                if (p @ d) < base + 6 or any(np.linalg.norm(p - x) < r * 1.05 for z, (x, r) in enumerate(C) if z != m):
                    continue
                lit = q @ W.unit(H[:, 0] + 0.6 * d) > 0.70       # the side toward the sun has its colour
                w.part = "cloud"
                w.plate(p, q, t, (math.pi * R / rows * 0.88, 7, math.tau * R * math.cos(la) / n * 0.88), team if lit else W.BLUE)
    for i in range(3):                                           # the foot: rings of darker plates, open between
        R = 38 + 42 * i
        w.part = "foot"
        w.rod([d * (base - 14) + (a * math.cos(e) + b * math.sin(e)) * R for e in np.linspace(0, math.tau, 60)], 26, 6, 28, W.BLUE, normal=d, fill=0.84)
    for i in range(13):                                          # the anvil, blown out down the wind
        t = i / 12
        for z in (-1, 0, 1):
            q = d * (base + 262 + 10 * math.sin(5 * t)) + a * (-70 + 320 * t) + b * z * (44 + 34 * t)
            w.part = "anvil"
            w.plate(q, d + 0.12 * z * b, a + 0.25 * z * b, ((44 + 34 * t) * 0.88, 7, 23), team if i % 4 == 2 else W.BLUE)


def rain(w, k):
    """What falls from it, leaning, in curtains with room between them."""
    d = CLOUDS[k]
    a, b = W.tangent_pair(d)
    base = 750 + 22 * math.sin(2.1 * k)
    slant = 0.20 * (a * math.cos(2 * k) + b * math.sin(2 * k))
    for ring, m in ((52, 9), (102, 15)):
        for i in range(m):
            e = math.tau * (i + 0.5 * (ring > 60)) / m
            x = (a * math.cos(e) + b * math.sin(e)) * ring
            top = base - 8 - 60 * ((i * 0.618) % 1.0)
            w.part = "rain"
            for h in np.arange(top, G0 + 22, -47):
                q = d * h + x + slant * (base - h)
                w.plate(q, x, d - slant, (4, 4, 27), W.TEAMS[(k + 1) % 3] if i % 3 == 0 else W.BLUE)


def bolt(w, p, q, k, team, size=11.0, depth=0):
    """Lightning: always toward the ground, never straight there, and it tries more ways than it uses."""
    n = max(4, int(np.linalg.norm(q - p) / 34))
    go = W.unit(q - p)
    x, y = W.tangent_pair(go)
    pts = [p]
    for i in range(1, n):
        f = i / n
        wob = 26 * (1 - f * 0.5) * (0.6 if depth else 1)
        pts.append(p + (q - p) * f + x * rng.uniform(-wob, wob) + y * rng.uniform(-wob, wob))
    pts.append(q)
    w.part = "bolt"
    for i in range(n):
        g = pts[i + 1] - pts[i]
        w.plate((pts[i] + pts[i + 1]) / 2, x, g, (size * (1 - 0.35 * i / n), size * 0.7, np.linalg.norm(g) * 0.86), team)
        if depth < 1 and i in (2, 4, 5):
            side = W.unit(go + 1.1 * (x * math.cos(2.4 * i + k) + y * math.sin(2.4 * i + k)))
            bolt(w, pts[i + 1], pts[i + 1] + side * 120, k + i, team, size * 0.6, depth + 1)


def bow(w, k):
    """Seven bands of the inner arch, a dark gap, then three of the outer one in the other order."""
    i, j, R = BOWS[k]
    m = W.unit(CLOUDS[i] + CLOUDS[j])
    across = W.unit(CLOUDS[j] - CLOUDS[i] - m * ((CLOUDS[j] - CLOUDS[i]) @ m))
    n = np.cross(m, across)
    c = m * (G0 - 40)
    colours = [W.TEAMS[0], W.TEAMS[0], W.BLUE, W.TEAMS[1], W.TEAMS[1], W.BLUE, W.TEAMS[2], W.TEAMS[2]]
    span = np.linspace(-0.12, math.pi + 0.12, 90)
    w.part = "bow"
    for q, colour in enumerate(colours):
        r = R + 15.5 * q
        w.rod([c + (across * math.cos(e) + m * math.sin(e)) * r + n * 3 * math.sin(3 * e) for e in span], 13.5, 22 if q in (0, 7) else 14, 33, colour, normal=lambda p: p - c, fill=0.95)
    w.part = "second"
    for q, colour in enumerate((W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])):
        r = R + 178 + 21 * q
        w.rod([c + (across * math.cos(e) + m * math.sin(e)) * r for e in span], 13, 8, 36, colour, normal=lambda p: p - c, fill=0.62)
    w.part = "gold"                                              # and there is something at the end
    for z in (1, -1):
        foot = W.unit(c + across * z * (R + 54) * math.cos(0.12)) * (G0 + 2) + 88 * n
        u = W.unit(foot)
        x, y = W.tangent_pair(u)
        for h, r, m2 in ((9, 24, 9), (27, 30, 11), (45, 27, 10)):
            for t in range(m2):
                e = math.tau * (t + 0.5 * (h == 27)) / m2
                o = x * math.cos(e) + y * math.sin(e)
                w.plate(foot + u * h + o * r, o, u, (math.tau * r / m2 * 0.88, 5, 16), W.TEAMS[(k + 1) % 3] if h == 45 else W.BLUE)
        for t in range(9):
            e = 2.4 * t
            w.plate(foot + u * (58 + 6 * (t % 3)) + (x * math.cos(e) + y * math.sin(e)) * 7 * math.sqrt(t), u + 0.5 * x * math.sin(t), y, (13, 4, 13), W.TEAMS[k % 3])


def fields(w):
    """The wet ground: ploughed strips that turn at every hedge, and puddles with rings in them."""
    P = W.fibonacci(56) @ H.T
    P = W.unit(P + 0.10 * np.random.default_rng(3).normal(size=P.shape))
    D = W.fibonacci(1750) @ H.T
    near = np.argsort(-(D @ P.T), axis=1)
    gap = np.take_along_axis(D @ P.T, near[:, :1], 1)[:, 0] - np.take_along_axis(D @ P.T, near[:, 1:2], 1)[:, 0]
    for i, d in enumerate(D):
        k = int(near[i, 0])
        t0 = W.tangent_pair(P[k])[0]
        t = t0 * math.cos(2.4 * k) + np.cross(P[k], t0) * math.sin(2.4 * k)
        t = W.unit(t - d * (t @ d))
        if gap[i] < 0.012:
            w.part = "hedge"
            w.plate(d * (G0 + 5), d, t, (17, 20, 25), W.BLUE)
            if i % 9 == 0:
                w.sow(d * (G0 + 15), d, (W.CLIMB, W.BED)[(i // 9) % 2])
        elif k % 7 == 0:
            continue
        else:
            w.part = "field"
            w.plate(d * (G0 - 6), d, t, (13 if k % 3 else 26, 7, 32), W.BLUE if k % 4 else W.TEAMS[(k // 4) % 3])
    for k in range(0, len(P), 7):
        d = P[k]
        a, b = W.tangent_pair(d)
        w.part = "puddle"
        for R in (17, 37, 58):
            w.rod([W.unit(d * G0 + (a * math.cos(e) + b * math.sin(e)) * R) * (G0 - 5) for e in np.linspace(0, math.tau, 60)], 11, 5, 18, W.TEAMS[(k // 7) % 3] if R == 37 else W.BLUE, normal=lambda q: q, fill=0.88)
        w.sow(d * G0, d, W.WATER)


def build(w):
    for k in range(len(BOWS)):
        bow(w, k)
    for k, d in enumerate(CLOUDS):
        cloud(w, k)
        rain(w, k)
        a, b = W.tangent_pair(d)
        for z in range(2):
            e = 1.9 * k + 2.6 * z
            o = a * math.cos(e) + b * math.sin(e)
            bolt(w, d * 745 + o * 60, W.unit(d + 0.30 * o) * (G0 + 8), k + z, W.TEAMS[(k + z) % 3])
    fields(w)
    land.first(w, "bow", "bolt", "gold", "second", "cloud", "anvil", "foot", "rain", "hedge", "puddle")


def bowed(k, off, up, out, tilt=0.0, fov=88):
    i, j, R = BOWS[k]
    m = W.unit(CLOUDS[i] + CLOUDS[j])
    across = W.unit(CLOUDS[j] - CLOUDS[i] - m * ((CLOUDS[j] - CLOUDS[i]) @ m))
    n = np.cross(m, across)
    return {"pos": (m * (G0 + up) + n * out + across * off).tolist(), "target": (m * (G0 + 170 + tilt)).tolist(), "fov": fov, "up": m.tolist()}


SHOTS = {
    "whole": {"azimuth": 26, "elevation": 24, "radius": 960, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "bow": bowed(0, 60, 150, 430),
    "under": bowed(1, -120, 60, 170, 40, 100),
    "storm": {"pos": (CLOUDS[2] * 640 + W.tangent_pair(CLOUDS[2])[0] * 390).tolist(), "target": (CLOUDS[2] * 760).tolist(), "fov": 90, "up": CLOUDS[2].tolist()},
    "end": bowed(2, 420, 110, 260, -150),
}
PARTS = {"nucleus": "Balloons", "membrane": "Teacupstorm", "cytoplasm": ("Onceuponatime", "streams"), "sky": "Lighthouses"}
FLORA = [
    {"species": "Lupin", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "Calla", "element": "Time", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 7), ("Firefly", "Charge", 6), ("Hare", "Mass", 5), ("Hummingbird", "Space", 4))]
HIVES = []
