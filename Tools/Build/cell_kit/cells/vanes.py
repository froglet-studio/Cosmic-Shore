"""Weathervanes on their steeples, windsocks on their masts, and cups that count the wind: everything here says the same thing at the same time.

The wind is one field over the whole ball. A vane is a flat shape with more of itself behind the pin than in front, so it can only point one way.
"""
import math

import numpy as np

import land
import world as W

KEY = "vanes"
SEED = 919
NAME = "Which Way the Wind Blows"
DESCRIPTION = "Copper cockerels, whales and ships turn on the tips of their steeples, and every one agrees. Follow the wind over slate roofs, dive through a striped windsock, and come out pointing the right way."
ORIGIN = {
    "maker": "flat growths that turn on one stalk until the push on both their sides is even",
    "today": "the flow in a cell moves the motes and nothing that stands (ECOSYSTEM 33)",
    "needs": "plants that turn with the flow",
}
H = W.frame([0.30, -0.62, 0.72], [0.9, 0.4, 0.1])
G0 = 458.0
STEEPLES = [W.unit(H @ d) for d in W.fibonacci(9)]
SOCKS = [W.unit(H @ W.unit(d)) for d in ([1, 0.2, 0.05], [-0.4, 0.9, -0.15], [-0.75, -0.6, 0.25], [0.5, -0.7, -0.55], [0.1, 0.5, 0.85], [-0.2, 0.3, -0.95], [0.75, 0.55, -0.5])]
SOCKS = [W.unit(s) for s in SOCKS]
BUMP = land.noise(41, 1.7)


def wind(p):
    """The way the wind blows at a direction p: round the axis, pushed off it by one slow wave."""
    p = W.unit(np.asarray(p, float))
    t = np.cross(H[:, 2], p)
    t = t + 0.55 * BUMP(p[None])[0] * W.unit(H[:, 2] - p * (p @ H[:, 2]) + 1e-9) + 1e-6 * H[:, 0]
    return W.unit(t - p * (t @ p))


SHAPES = {                                                       # outlines, nose to the left, in hundredths of the vane's length
    "cock": [(-36, 6), (-40, 28), (-46, 38), (-60, 34), (-50, 45), (-49, 58), (-42, 52), (-38, 64), (-33, 54), (-26, 60), (-25, 44), (-18, 26), (0, 14), (14, 22), (20, 44), (34, 62), (52, 62), (64, 46), (66, 20), (56, 38), (48, 40), (52, 14), (44, 24), (38, 6), (24, -8), (8, -14), (8, -28), (-8, -28), (-8, -14), (-26, -8)],
    "whale": [(-62, 2), (-58, 20), (-40, 30), (-12, 30), (14, 20), (36, 12), (48, 24), (64, 36), (62, 18), (54, 8), (64, -4), (46, -4), (30, -4), (6, -14), (-22, -18), (-50, -14)],
    "ship": [(-58, -4), (-66, 10), (-44, 6), (-42, 40), (-22, 46), (-20, 8), (-14, 8), (-12, 62), (14, 66), (16, 8), (22, 8), (24, 42), (44, 38), (45, 8), (62, 14), (54, -14), (40, -22), (-44, -22)],
    "fish": [(-62, 6), (-44, 20), (-18, 28), (4, 38), (12, 24), (30, 14), (44, 14), (64, 32), (58, 6), (64, -20), (44, -4), (28, -4), (6, -16), (-4, -28), (-16, -16), (-42, -10)],
    "hare": [(-60, 14), (-54, 26), (-44, 32), (-20, 50), (-10, 50), (-32, 30), (-10, 26), (16, 30), (38, 24), (50, 28), (46, 14), (62, -8), (66, -20), (54, -16), (34, 0), (6, 0), (-20, 0), (-44, -18), (-60, -20), (-42, -4), (-36, 8)],
}


def slices(shape, n):
    """The outline cut into n upright strips: [(x, low, high)], one entry for each run of the shape a strip crosses."""
    P = np.array(shape, float)
    Q = np.roll(P, -1, axis=0)
    x0, x1 = P[:, 0].min(), P[:, 0].max()
    out = []
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        ys = sorted(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for p, q in zip(P, Q) if (p[0] > x) != (q[0] > x))
        out += [(x, lo, hi) for lo, hi in zip(ys[::2], ys[1::2]) if hi - lo > 2]
    return out, (x1 - x0) / n


def steeple(w, k):
    d = STEEPLES[k]
    a, b = W.tangent_pair(d)
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    base, tall, R = G0 + 2, 190 + 30 * math.sin(2 * k), 122.0
    w.part = "spire"
    n, rows = 8, 7
    for j in range(rows):
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            o = a * math.cos(e) + b * math.sin(e)
            t = np.cross(d, o)
            q0, q1 = j / rows, (j + 1) / rows
            r0, r1 = R * (1 - q0) ** 1.25 + 9, R * (1 - q1) ** 1.25 + 9
            p, q = d * (base + tall * q0) + o * r0, d * (base + tall * q1) + o * r1
            go = q - p
            wide = 2 * (r0 + r1) / 2 * math.tan(math.pi / n)
            m = max(1, round(wide / 34))
            for s in range(m):
                w.plate((p + q) / 2 + t * wide * ((s + 0.5) / m - 0.5), np.cross(go, t) if np.cross(go, t) @ o > 0 else -np.cross(go, t), go, (wide / m * 0.86, 7, np.linalg.norm(go) * 0.93), (team if (i + j) % 2 else trim) if j in (1, 4) else W.BLUE)
    top = base + tall
    pin = top + 210
    w.part = "mast"
    w.rod([d * (top - 6), d * pin], 13, 13, 58, W.BLUE, normal=lambda _c: a, fill=0.98)
    for i, o in enumerate(W.fibonacci(16)):                      # a gilt ball where the mast leaves the spire
        w.plate(d * (top + 24) + o * 19, o, W.tangent_pair(o)[0], (15, 6, 15), trim)
    north = W.unit(H[:, 2] - d * (d @ H[:, 2]) + 1e-6 * a)
    east = np.cross(north, d)
    w.part = "arm"
    for i, x in enumerate((north, east, -north, -east)):         # four arms with a letter at the end of each
        y = d
        at = d * (top + 92)
        w.rod([at + x * 9, at + x * 84], 9, 9, 40, W.BLUE, normal=lambda _c: d, fill=0.96)
        c = at + x * 112
        for (px, py), (qx, qy) in {0: (((-1, -1), (-1, 1)), ((-1, 1), (1, -1)), ((1, -1), (1, 1))),
                                   1: (((-1, -1), (-1, 1)), ((-1, 1), (1, 1)), ((-1, 0), (0.7, 0)), ((-1, -1), (1, -1))),
                                   2: (((1, 1), (-1, 1)), ((-1, 1), (-1, 0)), ((-1, 0), (1, 0)), ((1, 0), (1, -1)), ((1, -1), (-1, -1))),
                                   3: (((-1, 1), (-0.5, -1)), ((-0.5, -1), (0, 0.6)), ((0, 0.6), (0.5, -1)), ((0.5, -1), (1, 1)))}[i]:
            p, q = c + x * px * 17 + y * py * 25, c + x * qx * 17 + y * qy * 25
            w.plate((p + q) / 2, np.cross(x, y), q - p, (8, 8, np.linalg.norm(q - p) * 0.92), team)
    f = -wind(d)                                                 # the nose looks into the wind
    side = np.cross(d, f)
    name = list(SHAPES)[k % 5]
    c = d * (pin + 62)
    L = 2.2
    w.part = "vane"
    strips, step = slices(SHAPES[name], 27)
    for i, (x, lo, hi) in enumerate(strips):
        tallness = (hi - lo) * L
        m = max(1, round(tallness / 56))
        for s in range(m):
            y = lo * L + tallness * (s + 0.5) / m
            w.plate(c - f * x * L + d * y, side, d, (step * L * 0.93, 11, tallness / m * 0.94), team if name != "ship" or y < 12 else (trim if (s % 2) else team))
    w.part = "arrow"                                             # and an arrow under it, for anyone who cannot read a whale
    at = d * (pin + 2)
    w.rod([at + f * 128, at - f * 128], 10, 10, 52, trim, normal=lambda _c: d, fill=0.97)
    for g in (-1, 1):
        w.plate(at + f * 136 + d * g * 12, side, W.unit(-f + 0.75 * d * g), (13, 9, 44), trim)
        for s in range(3):
            w.plate(at - f * (104 + 17 * s) + d * g * 18, side, W.unit(-f * 0.8 + d * g), (11, 8, 30), trim)
    w.sow(d * (top + 46), d, W.BASKET)


def sock(w, k):
    """A windsock wide enough to fly down: striped hoops, narrowing, the last ones drooping."""
    d = SOCKS[k]
    a, _ = W.tangent_pair(d)
    f = wind(d)
    team = W.TEAMS[k % 3]
    tall = 300 + 60 * math.sin(2.6 * k)
    top = d * (G0 + tall)
    w.part = "mast"
    w.rod([d * G0, top + d * 62], 15, 15, 60, W.BLUE, normal=lambda _c: f, fill=0.98)
    pts, p, go = [top + f * 70], top + f * 70, f
    for q in np.linspace(0, 1, 40):
        up = W.unit(p)
        flat = W.unit(f - up * (f @ up))
        go = W.unit(flat - up * (0.05 + 0.5 * q * q) + 0.14 * math.sin(6 * q + k) * np.cross(up, flat))
        p = p + go * 9.6
        pts.append(p)
    w.part = "sock"
    land.tube(w, pts, lambda q: 60 - 24 * q, 12, 37, lambda j, i, n: team if j % 2 == 0 else W.BLUE, 7, 0.93, 0.94)
    w.part = "bridle"
    side = np.cross(d, f)
    for i in range(4):
        e = math.tau * (i + 0.5) / 4
        o = d * math.cos(e) + side * math.sin(e)
        w.rod([top + f * 9 + d * 8 * math.cos(e), top + f * 64 + o * 62], 7, 7, 40, W.BLUE, normal=lambda _c, o=o: o, fill=0.92)


def cups(w, k):
    """Four cups on a cross: the wind catches the open side of one and slides off the round back of the next, so they go round."""
    ds = W.unit(STEEPLES[k] + STEEPLES[(k + 3) % 9])
    a, b = W.tangent_pair(ds)
    h = G0 + 205 + 50 * (k % 3)
    w.part = "mast"
    w.rod([ds * G0, ds * h], 13, 13, 56, W.BLUE, normal=lambda _c: a, fill=0.98)
    w.part = "cup"
    for i in range(4):
        e = math.tau * i / 4 + k
        o = a * math.cos(e) + b * math.sin(e)
        t = np.cross(ds, o)
        c = ds * h + o * 100
        w.rod([ds * h + o * 9, c - o * 36], 9, 9, 40, W.BLUE, normal=lambda _c: ds, fill=0.95)
        for th, m in ((1.32, 11), (0.80, 8), (0.28, 3)):
            for j in range(m):
                z = math.tau * j / m
                n = t * math.cos(th) + (o * math.cos(z) + ds * math.sin(z)) * math.sin(th)
                w.plate(c + n * 34, n, W.unit(t - n * (t @ n)), (math.tau * 34 * math.sin(th) / m * 0.88, 6, 17), W.TEAMS[(k + 1) % 3])


def gusts(w):
    """Long lines the wind draws, each curling once as it goes."""
    for k in range(15):
        d = W.unit(W.fibonacci(15)[k])
        r = 860 + 190 * ((k * 0.618) % 1)
        pts = []
        for s in range(74):
            pts.append(d * r)
            d = W.unit(d + wind(d) * 0.021)
        pts = np.array(pts)
        go = wind(d)
        side = np.cross(d, go)
        curl = [pts[-1] + d * 46 * (1 - math.cos(e)) * (1 - e / 11) + go * 52 * math.sin(e) * (1 - e / 11) + side * 3 * e for e in np.linspace(0.2, 5.2, 24)]
        w.part = "gust"
        w.rod(np.vstack([pts, curl]), 15, 6, 48, W.TEAMS[k % 3] if k % 2 else W.BLUE, normal=lambda c: c, fill=0.8)


def roofs(w):
    """Slate roofs, seen from above: every quarter of the town has its own pitch, and a ridge where two pitches meet."""
    F = np.array([W.unit(H @ d) for d in W.fibonacci(30)])
    for i, p in enumerate(W.fibonacci(1160)):
        dots = F @ p
        o = np.argsort(-dots)
        k, k2 = int(o[0]), int(o[1])
        edge = (dots[k] - dots[k2]) / np.linalg.norm(F[k] - F[k2]) * G0
        n = W.unit((F[k2] - F[k]) - p * ((F[k2] - F[k]) @ p))
        if edge < 15:
            w.part = "ridge"
            w.plate(p * (G0 + 8), p, np.cross(p, n), (15, 15, 35), W.TEAMS[(k + k2) % 3])
            continue
        w.part = "slate"
        w.plate(p * (G0 - 7), W.unit(p + 0.30 * n), n, (32, 6, 40), W.TEAMS[k % 3] if i % 5 == 0 else W.BLUE)
        if i % 27 == 3:
            w.sow(p * (G0 - 3), p, (W.LEDGE, W.CLIMB, W.WATER)[i // 27 % 3])


def build(w):
    for k in range(9):
        steeple(w, k)
    for k in range(len(SOCKS)):
        sock(w, k)
    for k in range(6):
        cups(w, k)
    gusts(w)
    roofs(w)
    land.first(w, "vane", "arrow", "arm", "sock", "cup", "mast", "bridle", "spire", "ridge", "gust")


def by(d, p, q, r, tr, fov=88):
    f = wind(d)
    s = np.cross(d, f)
    return {"pos": (d * r + f * p + s * q).tolist(), "target": (d * tr).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 900, "distance": 0.95, "centreOrigin": True, "fov": 52},
    "vane": by(STEEPLES[5], -60, 300, 900, 860, 86),
    "ship": by(STEEPLES[2], 40, -290, 890, 850, 88),
    "sock": by(SOCKS[3], -190, 150, 840, 700, 92),
    "town": by(STEEPLES[4], 330, 330, 860, 740, 92),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Veins", "cytoplasm": ("Pappus", "streams"), "sky": "River"}
FLORA = [
    {"species": "Ivy", "element": "Mass", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Blowball", "element": "Time", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 8), ("Silkmoth", "Time", 5), ("Hummingbird", "Charge", 5), ("Beetle", "Mass", 5), ("Crane", "Space", 3))]
HIVES = []
