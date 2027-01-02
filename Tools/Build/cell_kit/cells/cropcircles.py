"""Crop circles, on the night they are made, with whoever makes them still overhead.

Every figure is circles and nothing else. Nothing is cut: each stalk is bent flat at the foot and laid round with its neighbours, so the
floor of a circle is combed one way, and the wall of it is the corn that was left standing.
"""
import math

import numpy as np

import land
import world as W

KEY = "cropcircles"
SEED = 983
NAME = "Nobody Saw"
DESCRIPTION = "Midnight over a field of corn, and something is drawing in it. Skim the combed rings, climb a beam of light to the ship that is making it, and be gone before the farmer wakes."
ORIGIN = {
    "maker": "travellers from another cell, leaving a note",
    "today": "plants here fall only when they are eaten or starve (ECOSYSTEM 30)",
    "needs": "a visitor from the next cell along",
}
H = W.frame([0.57, -0.31, 0.76], [0.8, 0.5, 0.1])
G0 = 458.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(7)]


def three(r0, r1, n, turn=0.0):
    return [(r0 * math.cos(turn + math.tau * i / n), r0 * math.sin(turn + math.tau * i / n), r1) for i in range(n)]


# circles (x, y, radius) in units about the middle; a radius under 24 is laid as a solid disc
FIGURES = [
    [(0, 0, 210), (0, 0, 60)] + three(135, 75, 3),
    [(0, 0, 40), (0, 0, 90), (0, 0, 140), (0, 0, 205)] + three(205, 22, 8),
    [(0, 0, 200)] + three(100, 100, 6),
    [(170 * 0.86 ** i * math.cos(0.62 * i), 170 * 0.86 ** i * math.sin(0.62 * i), 58 * 0.87 ** i) for i in range(11)] + [(0, 0, 230)],
    [(0, 0, 70), (0, 0, 120)] + three(182, 46, 6) + three(182, 20, 6),
    [(0, 0, 205), (68, 0, 137), (-137, 0, 62), (68, 0, 60), (68, 0, 20), (-137, 0, 20)],
    [(0, 0, 215), (0, 0, 22)] + three(118, 90, 4, 0.4),
]


def place(k, x, y, h=0.0):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = math.hypot(x, y)
    if t < 1e-6:
        return d * (G0 + h)
    o = (a * x + b * y) / t
    return (d * math.cos(t / G0) + o * math.sin(t / G0)) * (G0 + h)


def runs(ring, free):
    """The stretches of a closed ring that are free, the one across its seam joined up."""
    if free.all():
        return [ring[:-1]]
    first = int(np.argmin(free))
    q, ok = np.roll(ring[:-1], -first, axis=0), np.roll(free[:-1], -first)
    out, now = [], []
    for p, f in zip(q, ok):
        if f:
            now.append(p)
        elif now:
            out.append(np.array(now))
            now = []
    if now:
        out.append(np.array(now))
    return [o for o in out if len(o) > 3 and np.linalg.norm(np.diff(o, axis=0), axis=1).sum() > 14]


def figures(w):
    marks = []
    for k, circles in enumerate(FIGURES):
        team, laid = W.TEAMS[k % 3], []
        for j, (x, y, r) in enumerate(circles):
            if r < 24:
                pts = [place(k, x + q * math.cos(e), y + q * math.sin(e)) for q in (10,) for e in np.linspace(0, math.tau, 4)]
                w.part = "flat"
                c = place(k, x, y)
                a, b = W.tangent_pair(W.unit(c))
                for i in range(6):
                    e = math.tau * i / 6
                    o = a * math.cos(e) + b * math.sin(e)
                    w.plate(c + o * 13, c, o + 0.5 * np.cross(W.unit(c), o), (14, 6, 24), team)
                marks += [W.unit(p) for p in pts] + [W.unit(c)]
                continue
            n = max(48, int(2 * r))
            ring = np.array([place(k, x + r * math.cos(e), y + r * math.sin(e)) for e in np.linspace(0, math.tau, n + 1)])
            wide = 30 if r > 110 else 24 if r > 50 else 17
            free = np.ones(n + 1, bool)                          # a later swathe stops short of one already laid
            for q, half in laid:
                free &= np.linalg.norm(ring[:, None] - q[None], axis=2).min(1) > half + wide / 2 + 3
            w.part = "flat"
            for run in runs(ring, free):
                w.rod(run, wide, 7, 25 if r > 50 else 15, team, normal=lambda c: c, fill=0.92, closed=free.all())
            laid.append((ring, wide / 2))
            marks += list(W.unit(W.resample(ring, 9)))
    return np.array(marks)


def corn(w, marks):
    """What is left standing: stalks in rows, their ears bowed one way."""
    rows = 62
    for j in range(rows):
        la = math.pi * ((j + 0.5) / rows - 0.5)
        n = max(3, round(math.tau * math.cos(la) * G0 / 33))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            p = H @ np.array([math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), math.sin(la)])
            if (marks @ p).max() > math.cos(27 / G0):
                continue
            t = H @ np.array([-math.sin(e), math.cos(e), 0.0])
            # inside a figure it is trodden low, so that the rings stand out from the cockpit too
            trodden = any(np.linalg.norm(p - d) * G0 < 222 for d in SPOTS)
            tall = 13.0 if trodden else 34 + 9 * math.sin(3 * i + j)
            lean = W.unit(p + 0.14 * t * math.sin(0.4 * j) + 0.10 * np.cross(p, t) * math.cos(0.3 * i))
            w.part = "corn"
            w.plate(p * (G0 - 2) + lean * tall / 2, np.cross(p, t), lean, (25, 6, tall), W.BLUE)
            if (i + 2 * j) % 4 == 0 and not trodden:
                w.part = "ear"
                w.plate(p * (G0 - 2) + lean * (tall + 7) + t * 5, np.cross(p, t), lean + 0.7 * t, (9, 8, 15), W.BLUE)
            if (i * 7 + j * 5) % 53 == 0:
                w.sow(p * G0, p, (W.BED, W.CLIMB, W.WATER)[(i + j) % 3])


def saucer(w, k):
    ground = SPOTS[k]
    aside, _ = W.tangent_pair(ground)
    d = W.unit(ground + 0.46 * aside)                           # it stands off, so that its work can be seen from above
    a0, b0 = W.tangent_pair(d)
    lean = 0.20 * math.sin(1.9 * k + 1)
    u = W.unit(d + a0 * lean)
    a = W.unit(a0 - u * (a0 @ u))
    b = np.cross(u, a)
    team, trim = W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    c = d * (815 + 45 * math.sin(2.3 * k))
    R = 128.0
    w.part = "ship"
    for r0, h0, r1, h1, n, colour in ((R, 0, 88, 24, 18, W.BLUE), (88, 24, 52, 36, 12, team), (R, -5, 84, -22, 18, W.BLUE), (84, -22, 46, -28, 12, team)):
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            o = a * math.cos(e) + b * math.sin(e)
            p, q = c + o * r0 + u * h0, c + o * r1 + u * h1
            go = q - p
            w.plate((p + q) / 2, np.cross(go, np.cross(u, o)), go, (math.tau * (r0 + r1) / 2 / n * 0.90, 7, np.linalg.norm(go) * 0.93), colour)
    w.part = "dome"
    for th, n in ((0.42, 10), (0.95, 7)):
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            o = a * math.cos(e) + b * math.sin(e)
            nn = o * math.cos(th) + u * math.sin(th)
            w.plate(c + u * 30 + nn * 47, nn, u - nn * (u @ nn), (math.tau * 47 * math.cos(th) / n * 0.84, 6, 24), trim)
    w.part = "light"
    for i in range(12):
        e = math.tau * i / 12
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(c + o * (R + 11) - u * 2, o, u, (15, 11, 15), trim if i % 2 else team)
    w.part = "beam"                                              # a pencil of light, open between its rays, still drawing the outer ring
    foot = max(r + math.hypot(x, y) for x, y, r in FIGURES[k])
    top = c - u * 36
    nib = place(k, foot, 0, 40)
    for i in range(7):
        e = math.tau * i / 7
        p = top + (a * math.cos(e) + b * math.sin(e)) * 40
        q = nib + (a * math.cos(e) + b * math.sin(e)) * 27
        w.rod([p, q], 9, 7, 52, trim, normal=lambda _c: d, fill=0.62)
    for i in range(3):                                           # a bale or two on the way up, turning
        f = 0.28 + 0.22 * i
        m = top * (1 - f) + nib * f + (a * math.cos(2 * i + k) + b * math.sin(2 * i + k)) * 8
        ax = W.unit(a * math.cos(i + k) + b * math.sin(i) + u * 0.5 * math.cos(2 * i))
        x, y = W.tangent_pair(ax)
        w.part = "bale"
        for s in range(8):
            e = math.tau * s / 8
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(m + o * 22, o, ax, (15, 7, 36), team if s % 4 == 0 else W.BLUE)


def scouts(w):
    """Small craft out looking for the farmer, each trailing its own lights."""
    for m, d in enumerate(W.fibonacci(46)):
        d = W.unit(H @ d)
        c = d * (600 + 470 * ((m * 0.618) % 1.0))
        if any(np.linalg.norm(c - W.unit(s + 0.46 * W.tangent_pair(s)[0]) * 815) < 230 for s in SPOTS):
            continue
        if abs(d @ H[:, 0]) > 0.86 and np.linalg.norm(c) > 830:
            continue
        a0, b0 = W.tangent_pair(d)
        go = a0 * math.cos(2.4 * m) + b0 * math.sin(2.4 * m)
        u = W.unit(d + 0.45 * go)
        a = W.unit(go - u * (go @ u))
        b = np.cross(u, a)
        team = W.TEAMS[m % 3]
        w.part = "scout"
        for i in range(8):
            e = math.tau * (i + 0.5) / 8
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(c + o * 29, u + 0.45 * o, o - 0.45 * u, (14, 6, 26), W.BLUE if i % 2 else team)
        for i in range(5):
            e = math.tau * i / 5
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(c + u * 25 + o * 11, o + 0.4 * u, u - 0.4 * o, (9, 4, 15), team)
        w.part = "wake"
        for i in range(5):                                       # where it has just been: a turn, then away
            g = 0.16 * (i + 1)
            p = c - a * (70 + 34 * i) + b * 190 * g * g
            w.plate(p, u, a - b * 0.9 * g, (13 - 1.6 * i, 5, 22 - 2 * i), team if i % 2 == 0 else W.BLUE)


def mother(w):
    """The ship they came in: a ring so wide that a pilot can fly through it and take it for part of the sky."""
    for z in (1, -1):
        n0 = H[:, 0] * z
        a, b = W.tangent_pair(n0)
        c = n0 * 985
        R = 285.0
        w.part = "mother"
        for i in range(40):
            e = math.tau * (i + 0.5) / 40
            o = a * math.cos(e) + b * math.sin(e)
            t = np.cross(n0, o)
            for j in range(7):
                f = math.tau * j / 7
                n = o * math.cos(f) + n0 * math.sin(f)
                if (i + 3 * j) % 11 == 0:
                    continue
                w.plate(c + o * R + n * 44 - n0 * 0.00055 * R * R, n, t, (34, 7, math.tau * (R + 44 * math.cos(f)) / 40 * 0.92), W.TEAMS[(i // 5) % 3] if j == 5 else W.BLUE)
        w.part = "light"
        for i in range(20):
            e = math.tau * i / 20
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(c + o * (R - 58) - n0 * 45, o, n0, (17, 10, 24), W.TEAMS[i % 3])
        w.part = "spoke"
        for i in range(5):
            e = math.tau * i / 5
            o = a * math.cos(e) + b * math.sin(e)
            w.rod([c + o * 60 - n0 * 45, c + o * 212 - n0 * 45], 15, 9, 50, W.BLUE, normal=lambda _c: n0, fill=0.95)
        w.rod([c - n0 * 45 + (a * math.cos(e) + b * math.sin(e)) * 52 for e in np.linspace(0, math.tau, 25)], 17, 10, 31, W.TEAMS[0 if z > 0 else 1], normal=lambda _c: n0, fill=0.92)


def build(w):
    marks = figures(w)
    for k in range(7):
        saucer(w, k)
    mother(w)
    scouts(w)
    corn(w, marks)
    land.first(w, "flat", "ship", "dome", "light", "bale", "beam", "mother", "ear", "scout", "wake")


def by(k, p, q, r, tr, fov=88):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    return {"pos": (d * r + a * p + b * q).tolist(), "target": (d * tr).tolist(), "fov": fov, "up": (a if abs(p) + abs(q) < 90 else d).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 900, "distance": 0.95, "centreOrigin": True, "fov": 56},
    "above": by(0, -120, 20, 900, 460, 80),
    "saucer": by(1, 60, 330, 740, 660, 88),
    "ring": by(5, 280, -200, 640, 520, 90),
    "beam": by(3, -230, 60, 600, 560, 94),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Telegraph", "cytoplasm": ("Grain", "streams"), "sky": "Onemorefurrow"}
FLORA = [
    {"species": "Barley", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.6},
    {"species": "Lupin", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 7), ("Firefly", "Charge", 7), ("Silkmoth", "Space", 5), ("Beetle", "Mass", 5), ("Jerboa", "Time", 4))]
HIVES = []
