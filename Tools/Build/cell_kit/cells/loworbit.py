"""A whole world seen from just above its air, and everything that has been thrown up there to look back at it.

Each satellite is falling all the time and has been aimed so well that it keeps missing. The lower ones must go round fastest, so on the lowest
road they are strung close together and on the highest there is only one now and then.
"""
import math

import numpy as np

import land
import world as W

KEY = "loworbit"
SEED = 1013
NAME = "Always Missing"
DESCRIPTION = "Coastlines, cloud and the lights of cities go by underneath, and satellites with gold wings keep falling past. Match speed with one, thread the gap between its panels, and look down at the storm that is coming ashore."
ORIGIN = {
    "maker": "seeds thrown so hard that they never came down again",
    "today": "seeds here drift and then settle (ECOSYSTEM 8)",
    "needs": "a body that keeps one distance from the core for good",
}
H = W.frame([0.38, 0.29, 0.88], [0.9, 0.3, -0.4])
G0 = 454.0
f1, f2 = land.noise(SEED, 2.3), land.noise(SEED + 1, 6.0)
height = lambda d: f1(d) + 0.34 * f2(d) - 0.10
STORM = W.unit(H @ np.array([0.75, 0.55, 0.36]))
# axis of the road, its distance from the core, how many go round on it
ROADS = [((0.1, 0.2, 1.0), 640, 9), ((0.9, 0.3, 0.35), 745, 8), ((-0.5, 0.85, 0.3), 850, 8), ((0.35, -0.8, 0.6), 955, 7), ((0.0, 1.0, 0.05), 1060, 6)]


def world_below(w):
    V, _ = land.ball(6)
    z = height(V)
    lat = V @ H[:, 2]
    for at, wide, tall, part in ((0.0, 13, 16, "coast"), (0.55, 9, 9, "rise"), (1.05, 8, 9, "rise")):
        for run in land.lines(np.asarray(z), at, where=np.abs(lat) < 0.93):
            if land.span(run) * G0 < 70:
                continue
            w.part = part
            r = G0 + (4 if part == "coast" else 13 + 12 * at)
            w.rod(run * r, wide, tall, 24, W.BLUE, normal=lambda q: q, fill=0.94)
    for i, d in enumerate(W.fibonacci(1500) @ H.T):              # the land in one colour to a country, the sea left bare
        h = float(height(d[None])[0])
        a = W.tangent_pair(d)[0]
        cold = abs(d @ H[:, 2]) > 0.90
        if cold:
            w.part = "ice"
            w.plate(d * (G0 + 8), d, a, (34, 9, 34), W.BLUE)
        elif h > 0.13:
            w.part = "ground"
            country = int(np.floor(1.5 + 1.2 * f1(d[None] @ H.T)[0])) % 3
            w.plate(d * (G0 + 2 + 13 * min(h, 1.4)), d, a, (30, 7, 30), W.TEAMS[country])
            if i % 21 == 0:
                w.sow(d * (G0 + 8 + 13 * h), d, (W.BED, W.CLIMB)[(i // 21) % 2])
        elif h < -0.10:
            w.part = "sea"
            w.plate(d * (G0 - 6), d, W.unit(np.cross(d, H[:, 2])), (31, 5, 31), W.BLUE)
            if i % 29 == 0:
                w.sow(d * G0, d, W.WATER)


def clouds(w):
    """Weather: one great storm with its eye open, and streets of cloud drawn out along the wind."""
    a, b = W.tangent_pair(STORM)
    w.part = "cloud"
    for arm in range(6):
        pts = []
        for t in np.linspace(0, 1, 60):
            q = 34 + 215 * t ** 1.15
            e = math.tau * arm / 6 + 3.9 * t ** 0.75
            o = a * math.cos(e) + b * math.sin(e)
            pts.append((STORM * math.cos(q / 500) + o * math.sin(q / 500)) * (522 - 14 * t))
        w.rod(pts, 34, 7, 25, W.TEAMS[2] if arm % 2 == 0 else W.BLUE, normal=lambda q: q, fill=0.9, taper=lambda t: 0.45 + 0.9 * math.sin(math.pi * min(1, 0.12 + t)))
    for k in range(15):
        la = -0.95 + 1.9 * ((k * 0.618) % 1.0)
        e0 = 2.4 * k
        pts = []
        for t in np.linspace(0, 1, 40):
            e = e0 + (0.75 + 0.3 * math.sin(k)) * t
            y = la + 0.09 * math.sin(7 * t + k)
            pts.append(H @ np.array([math.cos(y) * math.cos(e), math.cos(y) * math.sin(e), math.sin(y)]))
        pts = np.array(pts)
        if (pts @ STORM).max() > math.cos(0.60):
            continue
        for z in (-1, 0, 1):
            w.rod(W.unit(pts + z * 0.052 * H[:, 2]) * (512 + 5 * z), 19 if z == 0 else 12, 7, 31, W.BLUE, normal=lambda q: q, fill=0.72, taper=lambda t: 0.4 + 0.75 * math.sin(math.pi * t))


def wing(w, root, s, n, go, team, long, wide, cells):
    """A solar wing: a spar and a double row of panels."""
    w.part = "spar"
    w.rod([root, root + s * (long + 16)], 5, 5, 42, W.BLUE, normal=n, fill=0.95)
    w.part = "wing"
    for i in range(cells):
        for z in (1, -1):
            w.plate(root + s * (18 + (long - 6) * (i + 0.5) / cells) + go * z * (wide / 4 + 2.5), n, s, (wide / 2 - 1.5, 4, long / cells * 0.88), team)


def drum(w, c, ax, r, long, n, rows, team, part="body", trim=None):
    x, y = W.tangent_pair(ax)
    w.part = part
    for j in range(rows):
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(c + ax * long * ((j + 0.5) / rows - 0.5) + o * r, o, ax, (math.tau * r / n * 0.88, 6, long / rows * 0.92), trim if trim is not None and j == rows - 1 else team)


def bowl(w, c, look, r, team):
    """A dish: two rings of petals and the horn on its three legs."""
    x, y = W.tangent_pair(look)
    w.part = "dish"
    for q0, q1, n in ((0.12, 0.55, 8), (0.57, 1.0, 14)):
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            o = x * math.cos(e) + y * math.sin(e)
            p, q = c + o * r * q0 + look * r * 0.42 * q0 ** 2, c + o * r * q1 + look * r * 0.42 * q1 ** 2
            g = q - p
            w.plate((p + q) / 2, np.cross(g, np.cross(look, o)), g, (math.tau * r * (q0 + q1) / 2 / n * 0.86, 4, np.linalg.norm(g) * 0.93), team if q1 == 1.0 else W.BLUE)
    w.part = "horn"
    w.plate(c + look * r * 0.95, look, x, (r * 0.2, r * 0.22, r * 0.2), team)
    for i in range(3):
        e = math.tau * i / 3
        o = x * math.cos(e) + y * math.sin(e)
        w.rod([c + o * r * 0.8 + look * r * 0.30, c + o * r * 0.12 + look * r * 0.88], 4, 4, 34, W.BLUE, normal=look, fill=0.95)


def satellite(w, c, go, kind, k, f):
    d = W.unit(c)
    s = np.cross(d, go)
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    tip = 0.5 * math.sin(1.9 * k)
    n = W.unit(d * math.cos(tip) + go * math.sin(tip))
    g = np.cross(s, n)
    if kind == 0:                                                # a talker: a box, two long wings and a dish to the ground
        w.part = "body"
        for o, x in ((d, go), (-d, go), (go, d), (-go, d), (s, go), (-s, go)):
            w.plate(c + o * 21 * f, o, x, (34 * f, 6, 34 * f), W.BLUE)
        for z in (1, -1):
            wing(w, c + s * z * 26 * f, s * z, n, g, team, 138 * f, 58 * f, 5)
        bowl(w, c - d * 34 * f, -d, 40 * f, other)
    elif kind == 1:                                              # a telescope with its lid open
        ax = W.unit(d + 0.8 * go)
        drum(w, c, ax, 31 * f, 150 * f, 10, 5, W.BLUE, trim=other)
        x = W.unit(np.cross(ax, s))
        w.part = "lid"
        w.plate(c + ax * 97 * f + x * 50 * f, W.unit(x - ax * 0.4), ax, (54 * f, 5, 58 * f), team)
        for z in (1, -1):
            wing(w, c + s * z * 38 * f, s * z, W.unit(np.cross(s, ax)), ax, team, 74 * f, 92 * f, 3)
    elif kind == 2:                                              # an old one: a ball with four whiskers, swept back
        w.part = "ball"
        for m, o in enumerate(W.fibonacci(34)):
            w.plate(c + o * 34 * f, o, W.tangent_pair(o)[0], (16 * f, 6, 16 * f), team if m % 4 == 0 else W.BLUE)
        w.part = "whisker"
        for i in range(4):
            e = math.tau * (i + 0.5) / 4
            o = d * math.cos(e) + s * math.sin(e)
            w.rod([c + (o * 0.7 - go * 0.5) * 40 * f, c + (o * 0.55 - go) * 205 * f], 6, 6, 33, other, normal=o, fill=0.95)
    elif kind == 3:                                              # a listener: a great dish looking away, one wing behind it
        look = W.unit(d * 0.7 + s * 0.6 + go * 0.3)
        bowl(w, c, look, 88 * f, team)
        drum(w, c - look * 38 * f, look, 20 * f, 52 * f, 7, 2, W.BLUE)
        q = W.unit(np.cross(look, go))
        for z in (1, -1):
            wing(w, c - look * 44 * f + q * z * 26 * f, q * z, look, np.cross(look, q), other, 92 * f, 40 * f, 4)
    else:                                                        # a mapper: a flat radar plank along its road, a wing on top
        w.part = "radar"
        for i in range(6):
            for z in (1, -1):
                w.plate(c + go * (i - 2.5) * 34 * f - d * 14 * f + s * z * 19 * f, -d + 0.25 * s, go, (34 * f, 6, 31 * f), other if (i + (z > 0)) % 2 else W.BLUE)
        drum(w, c + d * 16 * f, go, 17 * f, 100 * f, 7, 3, W.BLUE)
        wing(w, c + d * 38 * f, d, s, go, team, 104 * f, 66 * f, 4)


def roads(w):
    for j, (ax, r, n) in enumerate(ROADS):
        ax = W.unit(H @ np.array(ax))
        a, b = W.tangent_pair(ax)
        team = W.TEAMS[j % 3]
        w.part = "road"
        for i in range(n):
            e = math.tau * (i + 0.37 * j) / n
            d = a * math.cos(e) + b * math.sin(e)
            satellite(w, d * r, np.cross(ax, d), (i + 2 * j) % 5, i + j, (0.95, 1.0, 1.12, 1.25, 1.35)[j])
            # where it has been: dashes that fade back along the road
            for m in range(9):
                q = e - (235 + 34 * m) / r
                o = a * math.cos(q) + b * math.sin(q)
                w.part = "road"
                w.plate(o * r, o, np.cross(ax, o), (9 - 0.8 * m, 5, 24 - 1.4 * m), team)


def build(w):
    roads(w)
    clouds(w)
    world_below(w)
    land.first(w, "wing", "dish", "horn", "lid", "body", "ball", "radar", "whisker", "spar", "road", "cloud", "coast", "rise", "ground")


def by(j, i, out, side, up, fov=88):
    ax, r, n = ROADS[j]
    ax = W.unit(H @ np.array(ax))
    a, b = W.tangent_pair(ax)
    e = math.tau * (i + 0.37 * j) / n
    d = a * math.cos(e) + b * math.sin(e)
    c = d * r
    return {"pos": (c + np.cross(ax, d) * out + ax * side + d * up).tolist(), "target": (c - d * 20).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 28, "elevation": 22, "radius": 940, "distance": 0.95, "centreOrigin": True, "fov": 56},
    "storm": {"pos": (STORM * 900 - W.tangent_pair(STORM)[0] * 230).tolist(), "target": (STORM * 470).tolist(), "fov": 76},
    "talker": by(0, 0, 210, 110, 150),
    "telescope": by(3, 0, -230, 150, 80),
    "listener": by(4, 0, 230, 170, 110),
}
PARTS = {"nucleus": "Satellites", "membrane": "Skyislands", "cytoplasm": ("Skyrocket", "streams"), "sky": "Launchpads"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ray", "Space", 5), ("Swallow", "Time", 6), ("Firefly", "Charge", 6), ("Beetle", "Mass", 5))]
HIVES = []
