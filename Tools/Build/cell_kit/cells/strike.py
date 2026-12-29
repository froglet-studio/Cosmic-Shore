"""Four lanes on one round world, and ten pins at the end of each at four moments: before, at the hit, after it, and the one that will not fall.

A pin is a hollow turned shape, heavy low down, so when it is struck it spins about its belly and not its foot.
"""
import math

import numpy as np

import land
import world as W

KEY = "strike"
SEED = 839
NAME = "Strike!"
DESCRIPTION = "Four bowling lanes, and forty pins as tall as houses. Follow a ball down the boards, burst through the pins as they fly, and circle the last one while it makes up its mind."
ORIGIN = {
    "maker": "a crowd that stands in good order until one of them is pushed",
    "today": "knock one plant over here and its neighbours never notice (ECOSYSTEM 41.3)",
    "needs": "a push that is passed on",
}
H = W.frame([0.38, 0.30, 0.87], [0.85, 0.2, -0.45])
G0 = 456.0
TALL = 320.0
PITCH = 186.0
SHAPE = ((0.0, 0.070), (0.10, 0.112), (0.24, 0.158), (0.38, 0.160), (0.52, 0.112), (0.65, 0.064), (0.75, 0.064), (0.86, 0.088), (0.96, 0.070), (1.0, 0.034))
SITES = [W.unit(H @ np.array(v, float)) for v in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]


def lane(k):
    """(up, down the lane, across) at the head pin of lane k."""
    d = SITES[k]
    a, b = W.tangent_pair(d)
    e = 0.7 + 1.9 * k
    f = a * math.cos(e) + b * math.sin(e)
    return d, f, np.cross(d, f)


def ground(k, x, y):
    """The up of a place x down the lane and y across it, with the lane's own directions there."""
    d, f, s = lane(k)
    a = x / G0
    o = d * math.cos(a) + f * math.sin(a)
    g = f * math.cos(a) - d * math.sin(a)
    b = y / G0
    return W.unit(o * math.cos(b) + s * math.sin(b)), g


def pin(w, foot, axis, team, trim, sides=10):
    a, b = W.tangent_pair(axis)
    for j, ((h0, r0), (h1, r1)) in enumerate(zip(SHAPE[:-1], SHAPE[1:])):
        r0, r1, h0, h1 = r0 * TALL, r1 * TALL, h0 * TALL, h1 * TALL
        m = sides if max(r0, r1) > 16 else 6
        w.part = "collar" if j == 5 else "pin"
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            o = a * math.cos(e) + b * math.sin(e)
            u = o * (r1 - r0) + axis * (h1 - h0)
            t = np.cross(axis, o)
            w.plate(foot + axis * (h0 + h1) / 2 + o * (r0 + r1) / 2, np.cross(t, u), u, ((r0 + r1) * math.tan(math.pi / m) * 0.90, 6, np.linalg.norm(u) * 0.87), trim if j in (1, 5) else W.BLUE if j == 4 else team)


def ball(w, c, team, trim, turn, holes):
    """A hollow ball in a cube's six faces of tiles, with three finger holes you can see into."""
    w.part = "ball"
    r = 92
    P = W.frame(turn, W.tangent_pair(W.unit(np.array(turn)))[0])
    for p in W.fibonacci(150):
        q = W.unit(P @ p)
        if any(math.acos(np.clip(q @ h, -1, 1)) < 0.24 for h in holes):
            continue
        band = abs((P.T @ q)[2])
        w.plate(c + q * r, q, W.tangent_pair(q)[0], (21, 7, 21), trim if band < 0.16 else team)


def turned(v, axis, a):
    return v * math.cos(a) + np.cross(axis, v) * math.sin(a) + axis * (axis @ v) * (1 - math.cos(a))


def rack(w, k):
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    n = 0
    for row in range(4):
        for i in range(row + 1):
            x, y = row * PITCH * 0.87, (i - row / 2) * PITCH
            d, f = ground(k, x, y)
            s = np.cross(d, f)
            foot = d * (G0 + 12)
            if k == 0 or (k == 3 and n == 6):                    # standing, or the last one, which leans and thinks
                axis = d if k == 0 else W.unit(d + 0.26 * f + 0.2 * s)
                pin(w, foot + (d * 5 if k == 3 else 0), axis, team, trim)
            elif k == 1:                                         # the hit: the front ones go first
                late = max(0.0, 1.0 - 0.34 * row)
                v = W.unit(f + s * (0.9 * (i - row / 2) + 0.35 * (1 if i % 2 else -1)))
                axis = turned(d, np.cross(d, v), 0.95 * late * (1 + 0.2 * i))
                pin(w, foot + v * 110 * late + d * (100 * late + 20 * i * late), axis, team, trim)
            elif k == 2:                                         # after it: they are all in the air
                v = W.unit(f * (0.55 + 0.2 * row) + s * (i - row / 2) * 1.15 + d * (0.55 + 0.35 * ((n * 7) % 5) / 4))
                centre = foot + d * 150 + v * (150 + 62 * ((n * 3) % 4))
                spin = W.unit(np.cross(d, v) + 0.5 * f * math.sin(n))
                axis = turned(d, spin, 1.1 + 0.83 * n)
                pin(w, centre - axis * TALL * 0.4, axis, team, trim)
            elif k == 3 and n in (3, 9):                         # lying where they rolled
                v = W.unit(s * (1 if n == 9 else -1) + 0.5 * f)
                pin(w, d * (G0 + 68) - v * 90, v, team, trim)
            n += 1
    x, y, up = ((-420, 26, 0), (-150, -60, 0), (560, -60, 10), (640, 130, -10))[k]
    d, f = ground(k, x, y)
    c = d * (G0 + 108 + up)
    s = np.cross(d, f)
    finger = [W.unit(d + 0.75 * f * u + 0.75 * s * v) for u, v in ((-0.55, 0), (0.25, -0.42), (0.25, 0.42))]
    ball(w, c, W.TEAMS[(k + 2) % 3], trim, W.unit(s + 0.3 * f).tolist(), finger)
    w.part = "roll"                                              # the way the ball has come, with the hook in it
    pts = []
    x1 = x - 90
    for q in np.linspace(0, 1, 60):
        xx = -820 + (x1 + 820) * q
        yy = y + 95 * math.sin(math.pi * q) * (1 if k % 2 else -1)
        p, _g = ground(k, xx, yy)
        pts.append(p * (G0 + 17))
    if k != 0:
        w.rod(np.array(pts), 11, 6, 38, W.TEAMS[(k + 2) % 3], normal=lambda q: q, fill=0.7)
    for i in range(4):
        d, f = ground(k, -120 - 130 * i, 300 * (1 if i % 2 else -1))
        w.sow(d * (G0 + 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + k) % 3])
    d, f = ground(k, 470, 0)
    w.sow(d * (G0 + 4), d, W.BASKET)


def floor(w):
    """Boards along each lane, arrows let into them, a gutter down each side, and rings of boards where nobody bowls."""
    taken = []
    for k in range(4):
        for col in range(-6, 7):
            y = col * 41.0
            edge = abs(col) == 6
            run = 0
            for x in np.arange(-640, 500, 62.0):
                x += 31 * (col % 2)
                d, f = ground(k, x, y)
                if any(math.acos(np.clip(d @ q, -1, 1)) * G0 < 42 for q in taken):
                    continue
                taken.append(d)
                arrow = abs(x + 330 + 24 * abs(col)) < 31 and abs(col) < 6 and col % 2 == 0
                w.part = "gutter" if edge else "board"
                w.plate(d * (G0 + (6 if edge else -4)), d, f, (30 if edge else 36, 15 if edge else 7, 57), W.TEAMS[(k + 1) % 3] if arrow else W.TEAMS[k % 3] if edge else W.BLUE)
                run += 1
    w.part = "surround"
    T = np.array(taken)
    for p in W.fibonacci(1500):
        if math.acos(np.clip((T @ p).max(), -1, 1)) * G0 < 39:
            continue
        w.plate(p * (G0 - 6), p, W.tangent_pair(p)[0], (30, 6, 30), W.BLUE)
        if int(p[0] * 5003) % 11 == 0:
            w.sow(p * G0, p, W.WATER)


def build(w):
    for k in range(4):
        rack(w, k)
    floor(w)
    land.first(w, "ball", "collar", "pin", "roll", "gutter", "board")


def by(k, x, y, r, tx, ty, tr, fov=88):
    return {"pos": (ground(k, x, y)[0] * r).tolist(), "target": (ground(k, tx, ty)[0] * tr).tolist(), "fov": fov, "up": ground(k, x, y)[0].tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "before": by(0, -330, 330, 860, 200, 0, 640),
    "hit": by(1, -330, 330, 860, 160, 0, 660),
    "after": by(2, -330, -160, 800, 260, 0, 760, 96),
    "last": by(3, 60, 430, 800, 260, 0, 600),
}
PARTS = {"nucleus": "Knot", "membrane": "Highdive", "cytoplasm": ("Ring", "streams"), "sky": "Horizon"}
FLORA = [
    {"species": "Trumpet", "element": "Charge", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.6},
    {"species": "Allium", "element": "Space", "count": 3, "cap": 5, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jerboa", "Time", 5), ("Beetle", "Mass", 6), ("Hare", "Time", 4), ("Hummingbird", "Charge", 5), ("Firefly", "Charge", 5), ("Swallow", "Space", 5))]
HIVES = []
