"""A beach on the last hour before the tide comes back, with everything the day's builders left standing on it.

A tower here is a bucket turned over: wide at the top when it was full, so wide at the bottom now. The sand holds because it is wet, and it will
stop holding when the sea arrives, which has already reached the first moat.
"""
import math

import numpy as np

import land
import world as W

KEY = "sandcastles"
SEED = 997
NAME = "Before the Tide"
DESCRIPTION = "Seven sandcastles, a bucket and a spade as tall as a house, and a line of surf coming up the beach. Fly in through a gate, round the keep and out over the battlements while there are still battlements."
ORIGIN = {
    "maker": "burrowers that throw up a new town between one tide and the next",
    "today": "ground dwellers here build nothing (ECOSYSTEM 24)",
    "needs": "a home that is meant to be washed away",
}
H = W.frame([0.33, 0.52, 0.79], [0.9, 0.2, -0.3])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(13)]
CASTLES, THINGS = SPOTS[1::2][:6], SPOTS[0::2]
SEA = H[:, 2]


def around(d, turn=0.0):
    a0, b0 = W.tangent_pair(d)
    return a0 * math.cos(turn) + b0 * math.sin(turn), -a0 * math.sin(turn) + b0 * math.cos(turn)


def on(d, a, b, x, y, h):
    """A place x along a, y along b and h up, over the curved beach."""
    t = math.hypot(x, y)
    if t < 1e-6:
        return d * (G0 + h), d
    o = (a * x + b * y) / t
    u = d * math.cos(t / G0) + o * math.sin(t / G0)
    return u * (G0 + h), u


def tower(w, c, u, R, tall, team, flag=None, open_to=None):
    """A bucket of sand: courses that narrow upward, the rim the bucket left, battlements, and perhaps a flag."""
    a, b = W.tangent_pair(u)
    courses = max(2, round(tall / 27))
    for j in range(courses):
        h = tall * (j + 0.5) / courses
        r = R * (1 - 0.24 * h / tall)
        n = max(6, round(math.tau * r / 25))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = a * math.cos(e) + b * math.sin(e)
            if open_to is not None and j < 2 and o @ open_to > 0.80:
                continue
            w.part = "tower"
            w.plate(c + o * r + u * h, W.unit(o + 0.24 * R / tall * u), u, (math.tau * r / n * 0.90, 8, tall / courses * 0.93), team if j == courses - 1 else W.BLUE)
    r = R * 0.76
    n = 2 * max(4, round(math.tau * (r + 4) / 34))
    for i in range(n):
        e = math.tau * i / n
        o = a * math.cos(e) + b * math.sin(e)
        w.part = "top"
        if i % 2:
            w.plate(c + o * (r + 3) + u * (tall + 9), o, u, (math.tau * r / n * 0.95, 9, 16), team)
    if flag is not None:
        w.part = "flag"
        w.rod([c + u * (tall - 10), c + u * (tall + 100)], 5, 5, 34, W.BLUE, normal=a, fill=0.95)
        for i in range(4):
            q = c + u * (tall + 88 - 1.5 * i) + a * (12 + 17 * i) + b * 5 * math.sin(1.6 * i)
            w.plate(q, W.unit(b - a * 0.45 * math.cos(1.6 * i)), a, (30 - 6.5 * i, 4, 16), flag)


def castle(w, k):
    d = CASTLES[k]
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    a, b = around(d, 0.9 * k)
    sides = (4, 5, 6)[k % 3]
    wall = 128.0 if sides > 4 else 134.0
    corners = [(wall * math.cos(math.tau * (i + 0.5) / sides), wall * math.sin(math.tau * (i + 0.5) / sides)) for i in range(sides)]
    for i, (x, y) in enumerate(corners):
        c, u = on(d, a, b, x, y, -4)
        tower(w, c, u, 36, 104 + 22 * ((i + k) % 2), team, flag=other if i % 2 == k % 2 else None)
    for i in range(sides):
        (x0, y0), (x1, y1) = corners[i], corners[(i + 1) % sides]
        long = math.hypot(x1 - x0, y1 - y0)
        n = max(3, round((long - 70) / 25))
        out = W.unit(a * (y1 - y0) - b * (x1 - x0)) * (1 if (y1 - y0) * (x0 + x1) - (x1 - x0) * (y0 + y1) > 0 else -1)
        for j in range(n):
            f = (35 + (long - 70) * (j + 0.5) / n) / long
            x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
            gate = i == 0 and abs(f - 0.5) < 0.21
            for m in range(3):
                if gate and m < 2:
                    continue
                c, u = on(d, a, b, x, y, 13 + 25 * m)
                w.part = "wall"
                w.plate(c, out, u, ((long - 70) / n * 0.92, 11, 23), W.BLUE)
            if j % 2 == 0:
                c, u = on(d, a, b, x, y, 86)
                w.part = "top"
                w.plate(c, out, u, (17, 11, 14), team)
    c, u = on(d, a, b, 0, 0, -4)
    tower(w, c, u, 62, 176, team, open_to=W.unit(a * math.cos(math.pi / sides * 2) + b * math.sin(math.pi / sides * 2)))
    tower(w, c + u * 172, u, 37, 92, other, flag=team)
    w.part = "stair"                                             # a road of shells winds up the keep
    for i in range(30):
        e = 0.27 * i
        o = a * math.cos(e) + b * math.sin(e)
        h = 10 + 5.4 * i
        r = 62 * (1 - 0.24 * h / 176) + 17
        w.plate(c + o * r + u * h, u, o, (13, 5, 20), other)
    ring = [on(d, a, b, 196 * math.cos(e), 196 * math.sin(e), -2)[0] for e in np.linspace(0, math.tau, 80)]
    w.part = "moat"
    w.rod(ring, 30, 5, 26, team, normal=lambda q: q, fill=0.9)
    w.part = "bank"
    for r in (174, 219):
        w.rod([on(d, a, b, r * math.cos(e), r * math.sin(e), 7)[0] for e in np.linspace(0, math.tau, 80)], 13, 17, 30, W.BLUE, normal=lambda q: q, fill=0.94)
    for i in range(5):
        e = math.tau * (i + 0.3) / 5
        c, u = on(d, a, b, 240 * math.cos(e), 240 * math.sin(e), 0)
        w.sow(c, u, (W.BED, W.CLIMB, W.WATER)[i % 3])


def bucket(w, d, k):
    """Left where it was dropped, on its side, big enough to fly into."""
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    a, b = around(d, 1.7 * k)
    ax = W.unit(a + 0.34 * d)
    c = d * (G0 + 118) - ax * 100
    x, y = W.tangent_pair(ax)
    w.part = "bucket"
    for j in range(8):
        h = 12 + 27 * j
        r = 78 + 0.17 * h
        n = 18
        for i in range(n):
            e = math.tau * i / n
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(c + ax * h + o * r, o, ax, (math.tau * r / n * 0.92, 7, 25), other if j == 3 else team)
    w.rod([c + ax * 228 + (x * math.cos(e) + y * math.sin(e)) * 124 for e in np.linspace(0, math.tau, 60)], 12, 12, 30, other, normal=lambda _c: ax, fill=0.93)
    for r in (22, 56):
        w.rod([c + (x * math.cos(e) + y * math.sin(e)) * r for e in np.linspace(0, math.tau, 40)], 30, 7, 24, team, normal=lambda _c: ax, fill=0.92)
    w.part = "handle"
    z = W.unit(d - ax * (d @ ax))
    s = np.cross(ax, z)
    w.rod([c + ax * (215 + 150 * math.sin(e) * 0.8) + s * 128 * math.cos(e) + z * 60 * math.sin(e) for e in np.linspace(0, math.pi, 30)], 8, 8, 24, W.BLUE, normal=lambda _c: z, fill=0.95)


def spade(w, d, k):
    """Standing where it was stuck, the blade half in the sand."""
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 2) % 3]
    a, b = around(d, 0.8 * k)
    v = W.unit(d + 0.30 * a)
    n = W.unit(a - v * (a @ v))
    c = d * (G0 - 20)
    w.part = "spade"
    shape = [(-58, 40), (-62, 178), (-40, 206), (40, 206), (62, 178), (58, 40), (32, 0), (-32, 0)]
    strips, step = land.slices(shape, 7)
    for x, lo, hi in strips:
        m = max(1, round((hi - lo) / 42))
        for i in range(m):
            h = lo + (hi - lo) * (i + 0.5) / m
            w.plate(c + b * x + v * h + n * (0.006 * x * x), W.unit(n - b * 0.012 * x), v, (step * 0.92, 8, (hi - lo) / m * 0.93), team)
    w.rod([c + v * 196 + n * 6, c + v * 455 + n * 6], 24, 24, 36, W.BLUE, normal=n, fill=0.95)
    w.part = "grip"
    top = c + v * 505 + n * 6
    w.rod([top + b * 44 * math.cos(e) + v * 44 * math.sin(e) for e in np.linspace(0, math.tau, 40)], 15, 18, 25, other, normal=lambda _c: n, fill=0.93)


def star(w, d, k):
    a, b = around(d, k)
    team = W.TEAMS[k % 3]
    c = d * (G0 + 14)
    w.part = "starfish"
    for i in range(5):
        e = math.tau * i / 5
        o = a * math.cos(e) + b * math.sin(e)
        s = np.cross(d, o)
        for j in range(6):
            q = 24 + 25 * j
            for z in (1, -1):
                w.plate(c + o * q + s * z * (13.5 - 1.7 * j) + d * (16 - 2.3 * j - 0.0011 * q * q), W.unit(d + 0.6 * z * s), o, (25 - 3.2 * j, 9, 23), team)
        w.plate(c + o * 12 + d * 26, d, o, (13, 9, 15), W.BLUE)


def beach(w):
    """Ripples the last tide combed, and the next one coming: surf round the pole that is already sea."""
    f = land.noise(SEED, 3.4)
    V, _ = land.ball(6)
    z = V @ SEA
    clear = np.arccos(np.clip((V @ np.array(CASTLES).T).max(1), -1, 1)) * G0 > 236
    field = (z * 24 + 1.5 * f(V))
    for m in range(-22, 16):
        for run in land.lines(np.asarray(field), m + 0.5, where=clear):
            if land.span(run) * G0 < 70:
                continue
            w.part = "ripple"
            w.rod(run * (G0 - 6), 15, 6, 30, W.BLUE, normal=lambda q: q, fill=0.92)
    deep = z * 24 + 0.8 * land.noise(SEED + 2, 6.0)(V)
    for at in np.arange(17.6, 25.5, 0.55):                       # open water behind the surf
        for run in land.lines(np.asarray(deep), at):
            if land.span(run) * G0 > 60:
                w.part = "swell"
                w.rod(run * (G0 - 9 + 4 * math.sin(4 * at)), 17, 6, 34, W.BLUE, normal=lambda q: q, fill=0.86)
    shore = z * 24 + 2.6 * land.noise(SEED + 1, 4.0)(V)
    for m, (at, h, size) in enumerate(((13.6, 10, 34), (15.6, 30, 46), (18.0, 14, 30), (20.3, 8, 24))):
        for run in land.lines(np.asarray(shore), at):
            if land.span(run) * G0 < 120:
                continue
            q = W.resample(run * G0, 27)
            for i in range(len(q) - 1):
                p = (q[i] + q[i + 1]) / 2
                u, t = W.unit(p), W.unit(q[i + 1] - q[i])
                o = np.cross(t, u)
                o = -o if o @ SEA > 0 else o                     # o runs up the beach
                w.part = "surf"
                w.plate(u * (G0 + h * 0.5) - o * size * 0.3, W.unit(u - 0.6 * o), t, (size, 7, 25), W.BLUE)
                w.part = "foam"
                if m == 1:
                    w.plate(u * (G0 + h + 17) + o * 12, W.unit(u + 0.8 * o), t, (24, 7, 25), W.TEAMS[(i // 9) % 3])
                    if i % 3 == 0:
                        w.plate(u * (G0 + h + 38 + 9 * math.sin(i)) + o * 25, o, u, (9, 7, 13), W.TEAMS[(i // 9) % 3])
                elif i % 2:
                    w.plate(u * (G0 + h + 9) + o * 6, u, t, (12, 6, 20), W.TEAMS[(i // 9) % 3])


def balls(w):
    """Beach balls the wind has got hold of: six gores and a button at each end."""
    for m, d in enumerate(W.fibonacci(16)):
        d = W.unit(H @ d + 0.1 * H[:, 0])
        c = d * (690 + 330 * ((m * 0.618) % 1.0))
        R = 58 + 20 * ((m * 0.382) % 1.0)
        if any(np.linalg.norm(c - s * 640) < 250 for s in SPOTS):
            continue
        ax = W.unit(d + 1.2 * around(d, 1.9 * m)[0])
        x, y = W.tangent_pair(ax)
        w.part = "ball"
        for j in range(7):
            la = math.pi * ((j + 0.5) / 7 - 0.5) * 0.93
            for i in range(12):
                e = math.tau * (i + 0.5) / 12
                o = x * math.cos(e) + y * math.sin(e)
                n = o * math.cos(la) + ax * math.sin(la)
                wide = math.tau * R * math.cos(la) / 12
                if wide > 7:
                    g = (i // 2) % 6
                    w.plate(c + n * R, n, W.unit(ax * math.cos(la) - o * math.sin(la)), (wide * 0.88, 5, R * math.pi / 7 * 0.86), W.BLUE if g % 2 else W.TEAMS[(g // 2 + m) % 3])
        for z in (1, -1):
            w.plate(c + ax * z * (R + 3), ax, x, (17, 6, 17), W.TEAMS[m % 3])


def gulls(w):
    """The only ones not worried."""
    for m, d in enumerate(W.fibonacci(54)):
        d = W.unit(H @ d)
        c = d * (840 + 240 * ((m * 0.618) % 1.0))
        a, b = around(d, 2.4 * m)
        w.part = "gull"
        w.plate(c, d, a, (13, 10, 40), W.BLUE)
        w.plate(c + a * 25 + d * 3, d, a, (9, 8, 9), W.TEAMS[m % 3])
        w.plate(c - a * 25, d, a, (18, 4, 13), W.BLUE)
        flap = 0.35 * math.sin(2.1 * m)
        for z in (1, -1):
            v = W.unit(b * z + d * (0.45 + flap))
            w.plate(c + v * 23 + a * 4, np.cross(v, a), v, (18, 4, 30), W.BLUE)
            v2 = W.unit(b * z - d * (0.15 - flap) - a * 0.35)
            w.plate(c + v * 39 + v2 * 19 + a * 3, np.cross(v2, a), v2, (12, 4, 34), W.TEAMS[m % 3])


def build(w):
    for k in range(len(CASTLES)):
        castle(w, k)
    for k, d in enumerate(THINGS):
        (bucket, spade, star)[k % 3](w, d, k)
    beach(w)
    balls(w)
    gulls(w)
    land.first(w, "flag", "ball", "top", "tower", "stair", "wall", "bucket", "spade", "grip", "starfish", "foam", "moat", "bank", "surf")


def by(d, p, q, r, tr, fov=88):
    a, b = W.tangent_pair(d)
    return {"pos": (d * r + a * p + b * q).tolist(), "target": (d * tr).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 52, "elevation": 30, "radius": 900, "distance": 0.95, "centreOrigin": True, "fov": 56},
    "castle": by(CASTLES[1], 330, 170, 690, 570),
    "bucket": by(THINGS[3], 340, 150, 690, 570),
    "spade": by(THINGS[1], 350, -170, 740, 690),
    "surf": by(W.unit(SEA + 0.55 * H[:, 0]), 250, 160, 610, 480, 92),
}
PARTS = {"nucleus": "Sandcastle", "membrane": "Sandcastles", "cytoplasm": ("Wreck", "streams"), "sky": "Highwatermark"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 7), ("Swallow", "Space", 6), ("Hare", "Time", 5), ("Firefly", "Charge", 5))]
HIVES = []
