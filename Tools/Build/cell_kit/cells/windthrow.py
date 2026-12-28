"""The morning after the great storm: spruces laid over by one wind, each still holding up the ground it stood in.

Spruce roots go wide, not deep. When the tree falls the whole plate comes up with it and stands on edge like a wheel, with
stones in its fingers, taller than a house, and there is a round pond where it was. Every trunk points the same way. A few
are still standing, broken off at the waist, and in the light that has come in the first birches are already up.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "windthrow"
SEED = 683
NAME = "Windthrow"
DESCRIPTION = "A forest the storm laid flat, all one way. Root plates stand on edge like great wheels with stones caught in their spokes. Fly through the spokes, along the trunks, and between the snapped stumps."
ORIGIN = {
    "maker": "one night of wind, in a wood whose roots had found rock and gone sideways",
    "today": "a plant that dies crumbles where it stood",
    "needs": "a tree that falls whole when it is rammed, and lifts the floor with it",
}
N = 11
AXIS = W.unit(np.array([0.5, 0.75, -0.42]))


def lee(d):
    """The way the wind went: round the axis, wandering a little."""
    return W.unit(np.cross(AXIS, d) + 0.35 * (AXIS - d * (AXIS @ d)) * math.sin(4 * float(d @ AXIS)))


def plate(w, c, face, up, R, dom, stone, k):
    """The wheel: spokes that fork and thin, two or three rings of runners tangled between them, and stones."""
    s = np.cross(up, face)
    n = 13
    hold = lambda p: np.linalg.norm(p) > 440
    for i in range(n):
        a = i * math.tau / n + 0.16 * math.sin(i * 2.3 + k)
        o = s * math.cos(a) + up * math.sin(a)
        q = np.cross(face, o)
        L = R * (0.92 + 0.16 * math.sin(i * 1.7 + k))
        f = lambda t: c + o * (24 + (L - 24) * t) + q * 13 * math.sin(4 * t + i) - face * 30 * t * t
        w.part = "spoke"
        w.rod([p for p in (f(t) for t in np.linspace(0, 1, 10)) if hold(p)], 25, 19, 30, dom, normal=face, taper=lambda t: 1.35 - 0.95 * t)
        for z, t in enumerate((0.34, 0.55, 0.74)):
            for v in (-1, 1):
                if (i + z + (v > 0)) % 2:
                    continue
                p = f(t)
                g = W.unit(o * 0.75 + q * v * 0.75 + face * 0.20 * math.sin(i + z))
                l = L * (0.52 - 0.17 * z)
                pts = [p + g * l * u + q * v * -l * 0.20 * u * u for u in np.linspace(0.12, 1, 6)]
                w.part = "root"
                w.rod([x for x in pts if hold(x)], 14, 11, 28, dom, normal=face, taper=lambda u: 1.2 - 0.75 * u)
        if i % 2 == 0:                                          # a stone in its fist
            p = c + o * R * (0.50 + 0.12 * math.sin(i)) + q * R * 0.17 + face * 6
            if hold(p):
                w.part = "stone"
                for z in range(7):
                    h = W.unit(T.round_about(face, z * 2.4) * math.sin(0.5 + z * 0.33) + face * math.cos(0.5 + z * 0.33))
                    w.plate(p + h * R * 0.078, h, np.cross(h, o + 0.1 * face), (R * 0.105, 9, R * 0.105), stone)
    w.part = "earth"                                            # what soil still clings, thick in the middle
    for z in range(46):
        r = R * 0.082 * math.sqrt(z + 0.5)
        a = z * 2.39996 + k
        o = s * math.cos(a) + up * math.sin(a)
        p = c + o * r - face * (20 + 5 * math.sin(z))
        if hold(p) and r > 40:
            w.plate(p, face, o, (22, 8, 22), stone if z % 3 == 0 else dom)


def boughs(w, axis, L, r0, up0, dom, needle, k, start=0.42):
    """Dead whorls low down, live drooping ones toward the tip, those underneath crushed short."""
    p, g, x, y = T.frames([axis(t) for t in np.linspace(0, 1, 30)])
    m = 11
    for j in range(m):
        t = start + (0.97 - start) * j / (m - 1)
        i = int(t * 29)
        for z in range(5):
            a = z * math.tau / 5 + j * 0.7 + k
            o = x[i] * math.cos(a) + y[i] * math.sin(a)
            under = max(0.0, -float(o @ W.unit(p[i])))
            l = 152 * (1.10 - t) * (1 - 0.55 * under) + 26
            h = W.unit(o + g[i] * 0.35)
            b = [p[i] + h * (12 + l * u) + g[i] * l * 0.22 * u * u for u in np.linspace(0, 1, 5)]
            b = [q for q in b if 434 < np.linalg.norm(q) < 1160]
            if len(b) < 3:
                continue
            w.part = "bough"
            w.rod(b, 7, 7, 30, dom, normal=g[i], taper=lambda u: 1.2 - 0.6 * u)
            if t > 0.72:
                w.part = "spray"
                q = np.cross(h, g[i])
                for u in range(1, len(b)):
                    for v in (-1, 1):
                        e = W.unit(h * 0.6 + q * v)
                        c = b[u] + e * 17
                        w.plate(c, g[i], e, (10, 4, 27), needle)


def build(w):
    feet = T.spread(N, 683, jitter=0.35)
    teams = T.share([0.62 if i % 5 == 4 else 1 + 0.16 * math.sin(i * 2.3) for i in range(N)])
    for i, d in enumerate(feet):
        dom = teams[i]
        other = T.after(dom, 1 + (i // 3) % 2)
        go = lee(d)
        if i % 5 == 4:                                          # snapped: a stump with a splintered top, its crown thrown down beside
            H = 330
            w.part = "trunk"
            T.stem(w, [d * (T.FLOOR + 6 + H * t) + go * 24 * t * t for t in np.linspace(0, 1, 12)], lambda t: 44 - 12 * t + 20 * math.exp(-9 * t), 8, 42, dom, thick=10, stagger=0.5)
            w.part = "splinter"
            for z in range(14):
                o = T.round_about(d, z * math.tau / 14)
                l = 46 + 62 * (0.5 + 0.5 * float(o @ -go)) + 18 * math.sin(z * 2.7)
                w.plate(d * (T.FLOOR + 6 + H + l / 2 + 4) + go * 26 + o * 27, o, W.unit(d + o * 0.10), (10, 8, l), dom)
            a = T.ground(d, go, 60, 340)
            tip = W.unit(d * 460 + go * 560) * (T.FLOOR + 120)
            axis = lambda t: a + (tip - a) * t + W.unit(a + tip) * 60 * math.sin(math.pi * t)
            T.stem(w, [axis(t) for t in np.linspace(0, 1, 14)], lambda t: 27 - 22 * t, 6, 40, dom, thick=8, stagger=0.5)
            boughs(w, axis, 560, 27, d, dom, other, i, start=0.10)
            for z in range(3):
                b = T.ground(d, W.unit(-go + T.round_about(d, z * 2.0) * 0.7), 150, 2)
                w.sow(b, b, W.BED)
            continue
        R = 226 + 26 * math.sin(i * 2.3)
        tilt = 0.22 + 0.42 * (0.5 + 0.5 * math.sin(i * 1.9))     # how far the trunk is propped off the ground
        face = W.unit(-go * math.cos(tilt) - d * math.sin(tilt))
        c = d * (T.FLOOR + R * 0.84 + 14)
        L = 640 + 60 * math.sin(i * 1.3)
        up = W.unit(d - face * (d @ face))
        plate(w, c, face, up, R, dom, other, i)
        s = np.cross(d, go)

        def axis(t, d=d, go=go, c=c, L=L, tilt=tilt, i=i):       # lies over round the curve of the core
            a = L * t / 640.0
            h = np.linalg.norm(c) + L * 0.80 * math.sin(tilt) * t + 40 * t
            return W.unit(d * math.cos(a) + go * math.sin(a) + np.cross(d, go) * 0.05 * math.sin(3 * t + i)) * h
        w.part = "trunk"
        T.stem(w, [axis(t) for t in np.linspace(0.01, 1, 24)], lambda t: 41 - 35 * t + 20 * math.exp(-14 * t), 8, 42, dom, thick=10, stagger=0.5)
        boughs(w, axis, L, 41, d, dom, other, i)
        w.part = "pit"                                          # where it stood: a round pond with a broken rim
        for z in range(22):
            a = z * math.tau / 22
            o = -go * math.cos(a) + s * math.sin(a)
            p = T.ground(W.unit(d - go * 0.24), o, 88 + 8 * math.sin(3 * a), 15 + 5 * math.sin(5 * a))
            w.plate(p, W.unit(p), np.cross(o, d), (24, 12, 23), other if z % 4 == 0 else dom)
        for q in (-1, 1):
            b = T.ground(d, W.unit(s * q - go * 0.5), 190, 2)
            w.sow(b, b, W.BED)
        m = axis(0.26)
        w.sow(m + W.unit(m) * 38, W.unit(m), W.LEDGE)
    for j, c in enumerate(T.spread(44, 684, jitter=0.6)):        # the first birches
        if j % 2 == 0 and max(float(c @ f) for f in feet) < math.cos(0.36):
            T.sapling(w, c * (T.FLOOR + 6), 150 + 60 * math.sin(j), W.TEAMS[(j // 2) % 3], lean=lee(c) * 0.4)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, trunk=W.TEAMS[2], bough=W.TEAMS[2], splinter=W.TEAMS[2], spoke=W.TEAMS[1], root=W.TEAMS[1], earth=W.TEAMS[1], spray=W.TEAMS[0], stone=W.TEAMS[0], pit=W.TEAMS[0])


F = T.spread(N, 683, jitter=0.35)
D0 = F[3]
G0 = lee(D0)
S0 = np.cross(D0, G0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "wheel": {"pos": (D0 * 660 - G0 * 430 + S0 * 90).tolist(), "target": (D0 * 620).tolist(), "fov": 84},
    "along": {"pos": (D0 * 770 - G0 * 60 + S0 * 120).tolist(), "target": (D0 * 560 + G0 * 520).tolist(), "fov": 92},
    "lee": {"pos": (D0 * 900 + S0 * 440).tolist(), "target": (D0 * 560 + G0 * 180).tolist(), "fov": 90},
}
PARTS = {"nucleus": "Halfhorse", "membrane": "Straightenthestar", "cytoplasm": ("Needles", "funnel"), "sky": "Kiteflyers"}
FLORA = [
    {"species": "Foxglove", "element": "Charge", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "FallFern", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.8},
    {"species": "Haircap", "element": "Mass", "count": 7, "cap": 9, "sites": W.LEDGE, "scale": 1.0},
    {"species": "ShelfStair", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wolf", "Time"), ("Hare", "Time"), ("Hare", "Space"), ("Beaver", "Mass"), ("Stag", "Charge"), ("Owl", "Time"), ("Beetle", "Mass"))]
HIVES = [("Bee Hive", "Time")]
