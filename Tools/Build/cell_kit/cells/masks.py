"""Eight masks with nobody behind them, looking in at the core.

A mask is a face with the two places left out that a face cannot do without. So these are thin shells, laid in rows across the brow and cheeks,
and the way through one is by the eyes.
"""
import math

import numpy as np

import land
import world as W

KEY = "masks"
SEED = 1051
NAME = "Until Midnight"
DESCRIPTION = "Carnival masks as big as houses hang in the dark with their feathers up and their ribbons loose. Fly in by one eye and out by the other, follow a paper streamer down to the harlequin floor, and never find out who was wearing them."
ORIGIN = {
    "maker": "a mimic that moults its face and keeps the good ones",
    "today": "a creature here that looks like another does it with its whole body (the mimic field)",
    "needs": "a face that can be put on and taken off",
}
H = W.frame([0.57, 0.40, 0.72], [0.8, -0.3, -0.5])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(8)]
KINDS = ("moon", "half", "beak", "sun", "cat", "fool", "half", "beak")
A, B = 124.0, 160.0                                              # half the width and half the height of a face


def seat(k):
    """The middle of mask k, and its right, up and forward."""
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 2.1 * k + 0.4
    f = W.unit(a * math.cos(t) + b * math.sin(t) - 0.42 * d)      # it looks along the ground and a little down
    up = W.unit(d - f * (d @ f))
    return d * (800 + 40 * math.sin(1.7 * k)), np.cross(up, f), up, f


def eye(kind, x, y):
    """Under one inside the hole for an eye."""
    q = abs(x) - 0.42
    r = y - 0.10 - (0.22 if kind == "cat" else 0.10 if kind != "moon" else -0.03) * q
    return math.hypot(q / 0.255, r / (0.105 if kind == "cat" else 0.125))


def depth(kind, x, y):
    """How far the shell stands forward at (x, y), both in halves of the face."""
    z = 74 * math.sqrt(max(0.0, 1 - 0.80 * x * x - 0.72 * y * y))
    ridge = math.exp(-(x / (0.13 + 0.05 * max(0, -y))) ** 2)
    if kind == "beak":
        z += 0.0                                                 # its beak is a pipe of its own, laid by crown()
    elif kind == "cat":
        z += 30 * math.exp(-(x / 0.22) ** 2 - ((y + 0.22) / 0.16) ** 2)
    else:
        z += 40 * ridge * math.exp(-((y + 0.18) / 0.27) ** 2)
    z += 15 * math.exp(-((y - 0.34) / 0.10) ** 2) * math.exp(-((abs(x) - 0.42) / 0.30) ** 2)       # the brow
    z += 13 * math.exp(-((y + 0.22) / 0.16) ** 2) * math.exp(-((abs(x) - 0.56) / 0.22) ** 2)       # the cheek
    if kind in ("moon", "sun", "fool"):
        z += 17 * math.exp(-((y + 0.56) / 0.085) ** 2 - (x / 0.24) ** 2)
    return z


def edge(kind, x):
    """The lowest and highest y of the face at x."""
    top = math.sqrt(max(0.0, 1 - x * x))
    if kind == "half":
        return -0.30 + 0.30 * (1 - min(1, abs(x) / 0.30)) ** 0.7 - 0.02 * abs(x), 0.30 + 0.34 * abs(x) ** 1.6 + 0.14 * (1 - abs(x))
    if kind == "cat":
        return -top * 0.74, top * 0.80
    return -top, top


def face(w, k):
    c, s, up, f = seat(k)
    kind = KINDS[k]
    team, other, third = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    at = lambda x, y, more=0.0: c + s * x * A + up * y * B + f * (depth(kind, x, y) + more)

    def lay(x, y, wide, tall, colour, more=0.0, thick=6, part="face"):
        e = 0.02
        g, h = at(x + e, y) - at(x - e, y), at(x, y + e) - at(x, y - e)
        n = np.cross(g, h)
        n = n if n @ f > 0 else -n
        w.part = part
        w.plate(at(x, y) + W.unit(n) * more, n, h, (wide * A * np.linalg.norm(g) / (2 * e * A), thick, tall * B * np.linalg.norm(h) / (2 * e * B)), colour)

    # the rim of each eye, drawn as a line, before anything can crowd it
    for z in (1, -1):
        ring = []
        for e in np.linspace(0, math.tau, 80):
            q, r = 0.255 * math.cos(e), 0.105 * math.sin(e) if kind == "cat" else 0.125 * math.sin(e)
            tilt = 0.22 if kind == "cat" else 0.10 if kind != "moon" else -0.03
            ring.append(at(z * (0.42 + q * 1.13), 0.10 + tilt * q + r * 1.2, 4))
        w.part = "rim"
        w.rod(ring, 9, 11, 17, other, normal=lambda q: f, fill=0.92)
    rows, step = 17, 0.145
    dy = 2.0 / rows
    for j in range(rows):
        y = -1 + dy * (j + 0.5)
        half = 1.0
        n = 14
        for i in range(n):
            x = -1 + 2 * (i + 0.5) / n
            lo, hi = edge(kind, x)
            if y < lo + dy * 0.45 or y > hi - dy * 0.35 or eye(kind, x, y) < 1.36:
                continue
            # colour: a painted side, a cheek, lips, or a pattern across the brow
            colour = W.BLUE
            if kind == "fool":
                colour = team if (x > 0) == (y > 0.1) else W.BLUE
            elif kind == "sun" and math.hypot(abs(x) - 0.56, (y + 0.30) * 1.1) < 0.20:
                colour = team
            elif kind == "beak" and abs(x) < 0.22 and y < 0.05:
                colour = team
            elif kind == "cat" and (abs(abs(x) - 0.12 - 0.5 * (y - 0.3)) < 0.075 and y > 0.32 or abs(x) < 0.14 and -0.36 < y < -0.12):
                colour = team
            elif kind == "half" and (abs(x) + y * 0.9 > 0.78 or abs(x) < 0.10):
                colour = team
            elif kind == "moon" and x > 0.24 + 0.5 * y * y:
                colour = team
            lay(x, y, 2 / n * 0.89, dy * 0.90, colour)
    if kind in ("moon", "sun", "fool"):                          # a mouth
        for i in range(7):
            q = (i - 3) / 3
            for z in (1, -1):
                lay(q * 0.25, -0.56 + z * 0.040 * (1.15 - q * q) + 0.035 * q * q, 0.075, 0.055, other, 7, 6, "lip")
    border(w, k, at, kind, other)
    crown(w, k, at, kind, team, other, third)


def border(w, k, at, kind, colour):
    """A cord sewn round the edge, and ribbons from the two sides."""
    c, s, up, f = seat(k)
    X = np.sin(np.linspace(-math.pi / 2, math.pi / 2, 50)) * 0.985
    top = [at(x, edge(kind, x)[1], 5) for x in X]
    low = [at(x, edge(kind, x)[0], 5) for x in X[::-1]]
    w.part = "cord"
    w.rod(np.array(top + low), 11, 12, 22, colour, normal=lambda q: f, fill=0.92, closed=True)
    for z in (1, -1):
        for m in range(2):
            p = []
            for t in np.linspace(0, 1, 50):
                p.append(at(z * 0.985, 0.1, 0) - f * (30 + 330 * t) + s * z * (16 + (34 + 30 * m) * math.sin(5 * t + 2 * m)) - up * (22 + 60 * m) * t ** 1.3 * 2 + up * 14 * math.sin(9 * t + k))
            w.part = "ribbon"
            w.rod(np.array(p), 17 - 5 * m, 4, 24, colour if m == 0 else W.BLUE, normal=lambda q: up, fill=0.92, taper=lambda t: 1.1 - 0.5 * t)


def feather(w, p, go, bend, wide, long, team, stem=W.BLUE):
    """A plume: a quill, and barbs that shorten to the tip and hang back from it."""
    go, bend = W.unit(go), W.unit(bend - go * (bend @ go) / (go @ go))
    pts = np.array([p + go * long * t + bend * long * 0.42 * t * t for t in np.linspace(0, 1, 40)])
    w.part = "quill"
    w.rod(pts, 5, 5, 26, stem, normal=np.cross(go, bend), fill=0.94)
    n = int(long / 15)
    side = np.cross(go, bend)
    w.part = "plume"
    for i in range(2, n):
        t = i / n
        q = p + go * long * t + bend * long * 0.42 * t * t
        tan = W.unit(go + bend * 0.84 * t)
        r = wide * math.sin(math.pi * (0.10 + 0.86 * t)) ** 0.7
        for z in (1, -1):
            v = W.unit(side * z + 0.62 * tan)
            w.plate(q + v * (r / 2 + 4), np.cross(v, tan), v, (11, 3.5, r), team)


def crown(w, k, at, kind, team, other, third):
    """What each one wears: plumes, rays, ears, bells or a hat."""
    c, s, up, f = seat(k)
    if kind == "half":
        for i in range(7):
            q = (i - 3) / 3
            p = at(q * 0.62, edge(kind, q * 0.62)[1], 0) + up * 8
            feather(w, p, up + s * q * 0.85 - f * 0.12, s * (q + 0.02) - f * 0.8, 38, 190 - 45 * q * q, (team, third, other)[(i + 1) % 3])
        jewel(w, at(0, 0.36, 15), f, 17, other)
    elif kind == "sun":
        for i in range(16):
            e = math.tau * (i + 0.5) / 16
            o = s * math.cos(e) + up * math.sin(e)
            p = c + s * math.cos(e) * A + up * math.sin(e) * B
            long = 96 if i % 2 else 62
            w.part = "ray"
            for j in range(3):
                t = (j + 0.5) / 3
                wave = np.cross(f, o) * (9 * math.sin(4.5 * t) if i % 2 else 0)
                w.plate(p + o * (15 + long * t) + wave, f, o, (33 * (1 - 0.72 * t), 7, long / 3 * 0.93), (team, third)[i % 2])
    elif kind == "cat":
        for z in (1, -1):
            for j in range(5):
                t = (j + 0.5) / 5
                w.part = "ear"
                w.plate(at(z * (0.58 + 0.05 * t), 0.62) + up * (26 + 128 * t) + s * z * 14 * t, f + 0.3 * s * z, up, (98 * (1 - t) + 5, 7, 23), team if j % 2 else W.BLUE)
            for j in range(3):
                p = at(z * 0.34, -0.36 + 0.07 * j, 8)
                w.part = "whisker"
                w.rod([p, p + s * z * 74 + up * (j - 1) * 22 + f * 22, p + s * z * 150 + up * (j - 1) * 52], 4, 4, 34, other, normal=f, fill=0.93)
    elif kind == "fool":
        for i, e in enumerate((0.42, 1.10, 2.04, 2.72)):
            o = s * math.cos(e) + up * math.sin(e)
            p0 = c + s * math.cos(e) * A * 0.86 + up * math.sin(e) * B * 0.86 - f * 4
            p = np.array([p0 + o * 210 * t + s * math.cos(e) * 78 * t * t - up * 105 * t ** 2.6 for t in np.linspace(0, 1, 30)])
            w.part = "horn"
            q = W.resample(p, 24)
            for j in range(len(q) - 1):
                t = j / (len(q) - 1)
                m, g = (q[j] + q[j + 1]) / 2, W.unit(q[j + 1] - q[j])
                x = np.cross(g, f)
                y = np.cross(x, g)
                r = 40 * (1 - 0.80 * t)
                for v in range(6):
                    a = math.tau * v / 6
                    n = x * math.cos(a) + y * math.sin(a)
                    w.plate(m + n * r, n, g, (r * 0.94, 5, 22), (team if i % 2 else third) if j % 3 else W.BLUE)
            ball(w, p[-1] - up * 17, 15, other, "bell")
    elif kind == "moon":
        for i in range(9):                                       # a lace of stars over the brow
            e = math.pi * (i + 0.5) / 9
            o = s * math.cos(e) + up * math.sin(e)
            p = c + s * math.cos(e) * (A + 40) + up * math.sin(e) * (B + 40)
            w.part = "star"
            for j in range(5):
                a = math.tau * j / 5 + e
                v = o * math.cos(a) + np.cross(f, o) * math.sin(a)
                w.plate(p + v * 14, f, v, (7, 6, 20), third if i % 2 else other)
            w.plate(p - o * 24, f, o, (4, 4, 16), W.BLUE)
    else:                                                        # a long beak, hung with herbs once, and a wide hat over it
        root = at(0, -0.16, -6)
        q = W.resample(np.array([root + f * 262 * t - up * (26 * t + 74 * t ** 2.4) for t in np.linspace(0, 1, 30)]), 26)
        for j in range(len(q) - 1):
            t = j / (len(q) - 1)
            m, g = (q[j] + q[j + 1]) / 2, W.unit(q[j + 1] - q[j])
            y = np.cross(g, s)
            r = 45 * (1 - t) ** 0.8 + 5
            for v in range(8 if t < 0.6 else 5):
                a = math.tau * v / (8 if t < 0.6 else 5)
                n = s * math.cos(a) + y * math.sin(a)
                w.part = "beak"
                w.plate(m + n * r, n, g, (math.tau * r / (8 if t < 0.6 else 5) * 0.86, 5, 24), team if j % 4 else other)
        m = c + up * (B * 0.74) - f * 6
        w.part = "hat"
        for r, h in ((104, 0), (134, -6), (162, -17)):
            w.rod([m + (s * math.cos(e) + f * math.sin(e)) * r + up * h for e in np.linspace(0, math.tau, 90)], 27, 6, 30, team if r == 162 else W.BLUE, normal=lambda q: up, fill=0.92)
        for j in range(4):
            for i in range(14):
                e = math.tau * (i + 0.5 * (j % 2)) / 14
                o = s * math.cos(e) + f * math.sin(e)
                w.plate(m + o * (88 - 3 * j) + up * (18 + 26 * j), o, up, (34, 6, 23), other if j == 0 else W.BLUE)
        w.rod([m + (s * math.cos(e) + f * math.sin(e)) * r for r in (30,) for e in np.linspace(0, math.tau, 30)] , 30, 6, 24, W.BLUE, normal=lambda q: up, fill=0.9)
        feather(w, m + s * 92 + up * 24, up * 0.8 + s * 0.5 - f * 0.4, -f * 1.0 - up * 0.2, 34, 190, third)


def jewel(w, p, f, r, team):
    x, y = W.tangent_pair(f)
    w.part = "jewel"
    w.plate(p, f, x, (r, 9, r), team)
    for i in range(6):
        e = math.tau * i / 6
        w.plate(p + (x * math.cos(e) + y * math.sin(e)) * r * 1.45, f, x * math.cos(e) + y * math.sin(e), (r * 0.55, 6, r * 0.8), W.BLUE)


def ball(w, c, r, team, part):
    w.part = part
    for i, d in enumerate(W.fibonacci(14)):
        w.plate(c + d * r, d, W.tangent_pair(d)[0], (r * 0.60, 4, r * 0.60), team if i % 4 else W.BLUE)


def streamers(w):
    """Paper streamers, still curled the way they were wound, and what was thrown after them."""
    for m, d in enumerate(W.fibonacci(30) @ H.T):
        if max(d @ s for s in SPOTS) > math.cos(0.42):
            continue
        a, b = W.tangent_pair(d)
        go = a * math.cos(2.4 * m) + b * math.sin(2.4 * m)
        x = np.cross(d, go)
        r0 = 700 + 260 * ((m * 0.618) % 1.0)
        p = []
        for t in np.linspace(0, 1, 260):
            q = W.unit(d + go * (t - 0.5) * 0.62)
            R = 17 + 26 * t
            e = math.tau * 5.0 * t
            p.append(q * (r0 + 120 * (0.5 - t) + R * math.cos(e)) + x * R * math.sin(e))
        w.part = "streamer"
        w.rod(np.array(p), 12, 3.5, 17, W.TEAMS[m % 3], normal=lambda c: x + 0.01 * c, fill=0.90)
    for i, d in enumerate(W.fibonacci(420) @ H.T):
        r = 520 + 560 * ((i * 0.618) % 1.0)
        if any(np.linalg.norm(d * r - seat(k)[0]) < 200 for k in range(8)):
            continue
        v = W.unit(d + 1.4 * math.sin(3 * i) * W.tangent_pair(d)[0])
        w.part = "paper"
        w.plate(d * r, v, W.tangent_pair(v)[1], (12, 3, 12), W.TEAMS[i % 3])


def floor(w):
    """The harlequin floor: long diamonds in three colours, each outlined."""
    rows, base = 26, 40
    for j in range(rows):
        la = math.pi * ((j + 0.5) / rows - 0.5) * 0.97
        n = 3 * max(1, round(base * math.cos(la) / 3))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            d = H @ np.array([math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), math.sin(la)])
            t = H @ np.array([-math.sin(e), math.cos(e), 0.0])
            o = np.cross(d, t)
            wide, tall = math.tau * math.cos(la) * G0 / n, math.pi * G0 / rows
            v = W.unit(t * wide + o * tall)
            u = W.unit(t * wide - o * tall)
            long = math.hypot(wide, tall)
            colour = (W.BLUE, W.TEAMS[(i // 2 + j) % 3])[(i + j) % 2]
            w.part = "floor"
            for z in (1, -1):                                    # a diamond is two leaning halves with the seam between
                w.plate(d * (G0 - 5) + u * z * long * 0.13, d, v + 0.0 * u, (long * 0.21, 7, long * 0.52), colour)
            if (i * 5 + j * 3) % 37 == 0:
                w.sow(d * G0 + o * tall * 0.5, d, (W.BED, W.CLIMB, W.WATER)[(i + j) % 3])


def build(w):
    for k in range(8):
        face(w, k)
    streamers(w)
    floor(w)
    land.first(w, "beak", "rim", "lip", "cord", "jewel", "face", "ear", "whisker", "ray", "star", "horn", "bell", "hat", "quill", "plume", "ribbon", "streamer", "floor", "paper")


def by(k, x, y, z, fov=80, tz=20):
    c, s, up, f = seat(k)
    return {"pos": (c + s * x + up * y + f * z).tolist(), "target": (c + f * tz).tolist(), "fov": fov, "up": up.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 22, "radius": 960, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "half": by(1, 120, 60, 400),
    "beak": by(2, 330, 60, 230, 84, 90),
    "sun": by(3, -90, 0, 430),
    "fool": by(5, 100, 30, 450),
    "cat": by(4, -110, 20, 400),
}
PARTS = {"nucleus": "Masks", "membrane": "Chandeliers", "cytoplasm": ("Petal", "streams"), "sky": "Storyontopofstory"}
FLORA = [
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 7), ("Firefly", "Charge", 7), ("Hummingbird", "Space", 5), ("Beetle", "Mass", 4))]
HIVES = []
