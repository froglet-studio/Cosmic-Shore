"""Three great tents with their sides rolled up, a ring under each, and everything that happens in the air left hanging there.

Between the tents a tightrope runs right round, one long loop from mast to mast. Under each canvas are hoops to jump, swings at different
points of their swing, and a tower of seats to see it from.
"""
import math

import numpy as np

import land
import world as W

KEY = "circus"
SEED = 751
NAME = "The Big Top"
DESCRIPTION = "Three striped tents with their sides rolled up and the show still in the air. Come in under the canvas, take the hoops and the swings, and leave by the hole where the mast goes out."
ORIGIN = {
    "maker": "a kind that only gathers when there is something to watch",
    "today": "creatures flock to feed and to hide, and never to look (ECOSYSTEM 41.3)",
    "needs": "a crowd that turns to face the same thing",
}
B = W.frame([0.5, 0.2, 0.84], [0.8, 0.3, -0.5])
SITES = [B[:, 0], W.unit(-0.5 * B[:, 0] + 0.866 * B[:, 1]), W.unit(-0.5 * B[:, 0] - 0.866 * B[:, 1])]
POLES = [B[:, 2], -B[:, 2]]
WIDE = 300.0


def place(k):
    d = SITES[k]
    y = B[:, 2]
    return d * 470, np.cross(y, d), d, y


def ringed(c, x, y, r, m, start=0.5):
    for i in range(m):
        e = math.tau * (i + start) / m
        o = x * math.cos(e) + y * math.sin(e)
        yield i, c + o * r, o, 2 * r * math.tan(math.pi / m) * 0.94


def tent(w, k):
    c, x, up, y = place(k)
    team, trim, third = W.TEAMS[k], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    n = 24
    w.part = "canvas"                                            # sags from the crown to the eaves, one stripe to a gore
    line = [(46, 500), (96, 432), (152, 376), (212, 334), (WIDE, 296)]
    for (r0, h0), (r1, h1) in zip(line[:-1], line[1:]):
        m = n if r0 > 90 else n // 2
        for i, p, o, wide in ringed(c, x, y, (r0 + r1) / 2, m):
            run = o * (r1 - r0) + up * (h1 - h0)
            col = (team if (i if m == n else 2 * i + 1) // 2 % 2 else W.BLUE)
            w.plate(p + up * (h0 + h1) / 2, np.cross(run, np.cross(up, o)), run, (min(wide, math.tau * (r0 + 4) / m * 0.97 + 6), 7, np.linalg.norm(run) * 0.94), col)
    w.part = "eave"                                              # the scalloped edge
    for i, p, o, wide in ringed(c, x, y, WIDE + 4, n):
        w.plate(p + up * (274 - 6 * (i % 2)), o, np.cross(up, o), (30, 6, wide * 0.94), trim if i % 2 else team)
    w.part = "pole"
    for i, p, o, wide in ringed(c, x, y, WIDE - 22, 12, 0.25):
        foot = W.unit(p + o * 26) * 460
        w.rod([foot, p + up * 270], 11, 11, 56, trim)
        far = W.unit(p + o * 128) * 458
        w.rod([p + o * 34 + up * 268, far], 5, 5, 54, W.BLUE)    # the guy ropes
    w.part = "crown"
    for h, r in ((512, 44), (548, 34), (584, 25)):
        for i, p, o, wide in ringed(c, x, y, r, 8):
            w.plate(p + up * h, o, np.cross(up, o), (30, 6, wide), third)
    w.part = "ring"
    for j, r in enumerate((118, 134)):
        for i, p, o, wide in ringed(c, x, y, r, 26, 0.5 * j):
            g = W.unit(p)
            w.plate(g * (464 + 13 * j), g if j == 0 else o, np.cross(up, o), (14 if j == 0 else 24, 9, wide), third if i % 2 else trim)
    w.part = "seat"
    for t in range(4):
        r = 172 + 27 * t
        for i, p, o, wide in ringed(c, x, y, r, 30, 0.5):
            if i % 10 in (4, 5) or (t == 3 and i % 5 == 2):
                continue                                         # the ways in
            g = p - up * (math.sqrt(max(0, 470 ** 2 - 0)) - math.sqrt(470 ** 2 - r * r)) * 0.9
            w.plate(g + up * (4 + 19 * t), up, np.cross(up, o), (24, 8, wide), W.BLUE if t % 2 else team)
    w.part = "hoop"                                              # hoops to jump, in a curve across the ring
    for j in range(4):
        f = (j - 1.5) * 0.62
        at = c + x * 112 * math.sin(f) + y * 30 * (j - 1.5) + up * (86 + 46 * math.cos(1.4 * f))
        face = W.unit(x * math.cos(f) - up * 0.5 * math.sin(1.4 * f) + y * 0.24)
        a = W.unit(np.cross(face, up))
        for i, p, o, wide in ringed(at, a, np.cross(a, face), 41, 12):
            w.plate(p, o, np.cross(face, o), (13, 9, wide), W.TEAMS[(k + 1 + j) % 3])
    for s in (-1, 1):                                            # the swings
        top = c + y * s * 74 + up * 384
        t = 0.62 * s + 0.12 * k
        down = -up * math.cos(t) + x * math.sin(t)
        w.part = "swing"
        for g in (-1, 1):
            w.rod([top + y * g * 17, top + y * g * 17 + down * 150], 5, 5, 38, W.BLUE)
        w.plate(top + down * 158, down, y, (12, 9, 58), third)
    w.sow(c + up * 604, up, W.BASKET)
    for i, p, o, wide in ringed(c, x, y, WIDE + 40, 6):
        g = W.unit(p)
        w.sow(g * 460, g, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def rope(w):
    """The tightrope from crown to crown, all the way round, with a net under it."""
    w.part = "rope"
    top = 1000.0
    for k in range(3):
        a, b = SITES[k], SITES[(k + 1) % 3]
        pts, net = [], []
        for f in np.linspace(0, 1, 49):
            d = W.unit(a * math.sin((1 - f) * 2.0944) + b * math.sin(f * 2.0944))
            r = top - 330 * f * (1 - f)
            if 0.03 < f < 0.97:
                pts.append(d * r)
            if 0.3 < f < 0.7:
                net.append((d, r - 150))
        w.rod(np.array(pts), 9, 9, 44, W.TEAMS[(k + 2) % 3], normal=lambda c: c)
        y = B[:, 2]
        for i, (d, r) in enumerate(net):
            go = np.cross(y, d)
            for g in (-2, 0, 2):
                w.plate(d * r + y * g * 34 + d * abs(g) * 9, d, go, (5, 5, 30), W.BLUE)
            if i % 2 == 0:
                for g in (-1, 1):
                    w.plate(d * r + y * g * 34 + go * 21 + d * 9, W.unit(d - y * g * 0.26), W.unit(y + d * g * 0.26), (5, 5, 54), W.BLUE)


def ground(w):
    """At each pole a round stage of drums, and trodden rings of ground between."""
    w.part = "stage"
    for q, d in enumerate(POLES):
        a, b = W.tangent_pair(d)
        for j in range(4):
            r = 150 - 38 * j
            for i, p, o, wide in ringed(d * (0), a, b, r, max(6, round(math.tau * r / 46))):
                h = 474 + 46 * j
                w.plate(d * h + p, o, np.cross(d, o), (38, 8, wide), W.TEAMS[(j + q) % 3])
                w.plate(d * (h + 24) + o * (r - 17), d, np.cross(d, o), (28, 7, wide * 0.86), W.BLUE)
        w.sow(d * 660, d, W.BASKET)
    w.part = "ground"
    H = np.array(B)
    rows = 27
    for j in range(rows):
        t = math.pi * (j + 0.5) / rows
        m = max(4, round(math.tau * 450 * math.sin(t) / 60))
        if t < 0.42 or t > math.pi - 0.42:
            continue
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            c = H @ np.array([math.sin(t) * math.cos(e), math.sin(t) * math.sin(e), math.cos(t)])
            near = max(c @ s for s in SITES)
            w.plate(c * 449, c, np.cross(H[:, 2], c), (44, 6, math.tau * 450 * math.sin(t) / m * 0.92), W.TEAMS[1] if near < 0.72 and (i + j) % 4 == 0 else W.BLUE)
            if near < 0.6 and (i + 3 * j) % 11 == 0:
                w.sow(c * 455, c, (W.WATER, W.BED)[j % 2])


def build(w):
    for k in range(3):
        tent(w, k)
    rope(w)
    ground(w)
    land.first(w, "swing", "hoop", "canvas", "eave", "ring")


def by(k, a, h, b, ta, th, tb, fov=88):
    c, x, up, y = place(k)
    return {"pos": (c + x * a + up * h + y * b).tolist(), "target": (c + x * ta + up * th + y * tb).tolist(), "fov": fov, "up": up.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "tent": by(0, 330, 330, 540, 0, 230, 0, 86),
    "inside": by(1, 235, 170, 40, -60, 190, 0, 104),
    "up": by(2, 60, 60, -60, 0, 460, 0, 104),
    "rope": by(0, 470, 540, 160, -200, 330, 0, 92),
}
PARTS = {"nucleus": "Marquees", "membrane": "Nobodysneeze", "cytoplasm": ("Matinee", "streams"), "sky": "Backbackhesaid"}
FLORA = [
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Foxglove", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Hummingbird", "Charge", 4), ("Hippo", "Mass", 2), ("Firefly", "Charge", 5), ("Crane", "Space", 3), ("Jerboa", "Time", 5))]
HIVES = []
