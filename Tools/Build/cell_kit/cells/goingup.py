"""Seven buildings on the same morning, each a few floors further on than the last, and a tower crane beside every one.

A frame is all it takes: posts, beams between the posts, a brace wherever a square would lean. The floors come after, and the glass long after,
so for a while a building is mostly the air it is going to hold.
"""
import math

import numpy as np

import land
import world as W

KEY = "goingup"
SEED = 1019
NAME = "Going Up"
DESCRIPTION = "Seven towers half built, with cranes swinging steel over the top of them. Fly in where a wall has not been fitted yet, climb through the floors that are still only beams, and leave along the arm of a crane."
ORIGIN = {
    "maker": "a reef that raises its frame first and its skin last",
    "today": "a plant here grows prism by prism along its spindles (ECOSYSTEM 7)",
    "needs": "a colony that builds in storeys",
}
H = W.frame([0.27, 0.64, 0.72], [0.9, -0.1, -0.3])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(7)]
BAY, FLOOR = 68.0, 47.0
FLOORS = (9, 5, 7, 3, 8, 6, 4)


def axes(k):
    d = SPOTS[k]
    a0, b0 = W.tangent_pair(d)
    t = 0.7 * k
    return d, a0 * math.cos(t) + b0 * math.sin(t), -a0 * math.sin(t) + b0 * math.cos(t)


def frame(w, k):
    d, a, b = axes(k)
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    at = lambda x, y, h: d * (G0 - 14 + h) + a * x + b * y
    n = FLOORS[k]
    m = 3                                                        # bays each way
    X = [(i - m / 2) * BAY for i in range(m + 1)]
    tall = lambda i, j: n + (1 if (i + 2 * j + k) % 5 < 2 else 0) - (2 if i == 3 and j > 1 else 0)
    for i, x in enumerate(X):
        for j, y in enumerate(X):
            for f in range(tall(i, j)):
                w.part = "post"
                w.plate(at(x, y, FLOOR * (f + 0.5)), a, d, (11, 11, FLOOR * 0.90), W.BLUE)
            w.part = "bolt"
            w.plate(at(x, y, FLOOR * tall(i, j) + 5), d, a, (16, 7, 16), other)
    for f in range(1, n + 1):
        for i in range(m + 1):
            for j in range(m):
                if min(tall(i, j), tall(i, j + 1)) >= f:
                    w.part = "beam"
                    w.plate(at(X[i], X[j] + BAY / 2, FLOOR * f - 4), d, b, (9, 11, BAY - 14), W.BLUE if f % 3 else team)
                if min(tall(j, i), tall(j + 1, i)) >= f:
                    w.part = "beam"
                    w.plate(at(X[j] + BAY / 2, X[i], FLOOR * f - 4), d, a, (9, 11, BAY - 14), W.BLUE if f % 3 else team)
        for i in range(m):                                       # floors: whole low down, a few boards higher up
            for j in range(m):
                if f < n - 2 and not (i == 1 and j == 1) or f == n - 2 and (i + j + k) % 3 == 0:
                    w.part = "floor"
                    w.plate(at(X[i] + BAY / 2, X[j] + BAY / 2, FLOOR * f + 5), d, a, (BAY - 15, 5, BAY - 15), W.BLUE)
    for f in range(n):                                           # one braced face, corner to corner, one way and then the other
        z = 1 if f % 2 else -1
        p, q = at(X[1] - BAY / 2 * z + BAY / 2, X[0] - 11, FLOOR * f + 6), at(X[1] + BAY / 2 * z + BAY / 2, X[0] - 11, FLOOR * (f + 1) - 6)
        w.part = "brace"
        w.rod([p, q], 7, 7, 36, team, normal=b, fill=0.93)
    for f in range(max(0, n - 4)):                               # glass, as far up as it has got, a gap left on every floor
        for i in range(m):
            for s, (o, along) in enumerate(((a, b), (-a, b), (b, a), (-b, a))):
                if (i + s + f) % 4 == 0:
                    continue
                w.part = "glass"
                w.plate(d * (G0 - 14 + FLOOR * (f + 0.5)) + o * (BAY * 1.5 + 11) + along * (X[i] + BAY / 2), o, d, (BAY - 18, 4, FLOOR - 15), other)
    w.part = "scaffold"                                          # a stair of poles and planks up the fourth side
    off = -BAY * 1.5 - 34
    for i in range(4):
        x = (i - 1.5) * 50
        w.rod([at(off - 9, x, -8), at(off - 9, x, FLOOR * (n - 1))], 4, 4, 47, W.BLUE, normal=a, fill=0.95)
    for f in range(1, n):
        for i in range(3):
            if (i + f) % 3:
                w.plate(at(off, (i - 1) * 50, FLOOR * f - 9), d, b, (24, 4, 42), team)
    w.sow(at(BAY * 1.5 + 70, 0, 16), d, (W.BED, W.CLIMB, W.WATER)[k % 3])
    w.sow(at(0, 0, FLOOR * 1 + 14), d, W.LEDGE)


def lattice(w, p, q, x, y, half, bay, team, sides=4):
    """A square or three-sided truss from p to q: a rod at each corner and a brace across every face, turn about."""
    go = W.unit(q - p)
    long = float(np.linalg.norm(q - p))
    n = max(1, round(long / bay))
    C = [(1, 1), (1, -1), (-1, -1), (-1, 1)] if sides == 4 else [(0, 1.15), (1, -0.7), (-1, -0.7)]
    for i in range(n):
        c0, c1 = p + go * long * i / n, p + go * long * (i + 1) / n
        for s in range(sides):
            u0, v0 = C[s]
            u1, v1 = C[(s + 1) % sides]
            w.part = "truss"
            r = (x * u0 + y * v0) * half
            w.plate((c0 + c1) / 2 + r, W.unit(r), go, (7, 7, long / n * 0.93), team)
            r2 = (x * u1 + y * v1) * half
            e0, e1 = (c0 + r, c1 + r2) if i % 2 else (c1 + r, c0 + r2)
            w.part = "lace"
            g = e1 - e0
            w.plate((e0 + e1) / 2, np.cross(g, go) if np.linalg.norm(np.cross(g, go)) > 1 else x, g, (4, 4, np.linalg.norm(g) * 0.60), W.BLUE)


def crane(w, k):
    d, a, b = axes(k)
    team, other = W.TEAMS[(k + 2) % 3], W.TEAMS[(k + 1) % 3]
    foot = d * (G0 - 24) + a * (BAY * 1.5 + 88) * 1.0 + b * 96
    h = 24 + FLOOR * FLOORS[k] + 118
    top = foot + d * h
    lattice(w, foot, top, a, b, 15, 44, team)
    t = 2.3 + 0.55 * math.sin(2.1 * k)                           # the arm is swung over the frame
    g = W.unit(a * math.cos(t) - b * math.sin(t) * 0.6)
    s = np.cross(d, g)
    root = top + d * 24
    w.part = "cab"
    for o, u in ((g, d), (-g, d), (s, d), (-s, d)):
        w.plate(top + d * 8 + s * 34 + o * 15, o, u, (26, 5, 28), other)
    w.plate(top + d * 26 + s * 34, d, g, (34, 5, 34), team)
    w.plate(top + d * 6, d, g, (50, 11, 50), W.BLUE)
    lattice(w, root + g * 22, root + g * 305, s, d, 12, 40, team, 3)
    lattice(w, root - g * 22, root - g * 112, s, d, 12, 45, team, 3)
    w.part = "weight"
    for i in range(3):
        w.plate(root - g * (84 + 17 * i) - d * 36, g, d, (30, 13, 46), other)
    peak = root + d * 66
    w.part = "peak"
    for z in (1, -1):
        w.rod([root + s * 12 * z + d * 12, peak], 6, 6, 32, W.BLUE, normal=g, fill=0.95)
    for e in (root + g * 210 + d * 18, root - g * 104 + d * 18):
        w.rod([peak, e], 4, 4, 40, W.BLUE, normal=s, fill=0.9)
    out = 130 + 120 * abs(math.sin(1.3 * k + 0.4))               # the trolley, its rope and what hangs on it
    drop = 62 + 26 * math.sin(2 * k)
    p = root + g * out - d * 16
    w.part = "load"
    w.plate(p, d, g, (28, 8, 26), other)
    w.rod([p - d * 8, p - d * drop], 4, 4, 26, W.BLUE, normal=g, fill=0.93)
    w.plate(p - d * (drop + 8), g, d, (13, 13, 15), other)
    turn = W.unit(g * math.cos(0.8 + k) + s * math.sin(0.8 + k))
    side = np.cross(d, turn)
    c = p - d * (drop + 40)
    for z in (1, -1):
        w.rod([p - d * (drop + 16), c + turn * 44 * z + d * 10], 3, 3, 26, W.BLUE, normal=side, fill=0.92)
    for i in range(3):
        w.rod([c + side * (i - 1) * 14 - turn * 76, c + side * (i - 1) * 14 + turn * 76], 9, 11, 50, other, normal=d, fill=0.95)


def flyer(w, c, go, k):
    """A small helicopter with one more beam slung under it."""
    d = W.unit(c)
    go = W.unit(go - d * (go @ d))
    s = np.cross(d, go)
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = "flyer"
    for o, u, x in ((s, 13, d), (-s, 13, d), (d, 15, go), (-d, 15, go)):
        w.plate(c + o * u, o, go, (24, 4, 46), W.BLUE if abs(o @ s) > 0.5 else team)
    w.plate(c + go * 28 + d * 2, go + 0.5 * d, s, (22, 4, 24), other)
    w.plate(c - go * 58 + d * 7, d, go, (7, 7, 62), team)
    w.plate(c - go * 92 + d * 17, s, d, (15, 4, 26), team)
    w.plate(c + d * 21, d, go, (6, 7, 6), W.BLUE)
    for i in range(4):
        e = math.tau * i / 4 + k
        o = go * math.cos(e) + s * math.sin(e)
        w.plate(c + d * 27 + o * 40, d + 0.1 * np.cross(d, o), o, (9, 3, 68), other)
    w.part = "load"
    w.rod([c - d * 20, c - d * 96], 3.5, 3.5, 37, W.BLUE, normal=go, fill=0.95)
    turn = W.unit(go * math.cos(1.1 * k) + s * math.sin(1.1 * k))
    w.rod([c - d * 104 - turn * 78, c - d * 104 + turn * 78], 12, 12, 52, team, normal=d, fill=0.95)


def flyers(w):
    n = 0
    for m, d in enumerate(W.fibonacci(30) @ H.T):
        if max(d @ s for s in SPOTS) > math.cos(0.50) or n > 13:
            continue
        a, b = W.tangent_pair(d)
        flyer(w, d * (690 + 330 * ((m * 0.618) % 1.0)), a * math.cos(2.4 * m) + b * math.sin(2.4 * m), m)
        n += 1


def digger(w, d, k):
    """Tracks, a cab that turns on them, and an arm with a bucket at the end."""
    a0, b0 = W.tangent_pair(d)
    a = a0 * math.cos(1.9 * k) + b0 * math.sin(1.9 * k)
    b = np.cross(d, a)
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    c = d * (G0 + 4)
    w.part = "digger"
    for z in (1, -1):
        loop = [c + b * 27 * z + a * (34 * math.cos(e) + 14 * np.sign(math.cos(e))) + d * (15 + 13 * math.sin(e)) for e in np.linspace(0, math.tau, 40)]
        w.rod(loop, 17, 5, 13, W.BLUE, normal=lambda q, m=c + b * 27 * z + d * 15: q - m, fill=0.86)
    w.plate(c + d * 34, d, a, (54, 9, 66), team)
    for o, u, x in ((a, 17, 34), (-a, 17, 34), (b, 17, 34), (-b, 17, 34)):
        w.plate(c + d * 57 + b * 10 + a * 6 + o * u, o, d, (x - 5, 5, 34), W.BLUE if o is not a else other)
    w.plate(c + d * 78 + b * 10 + a * 6, d, a, (40, 5, 40), team)
    w.plate(c + d * 50 - a * 27 - b * 12, d, b, (24, 24, 26), team)
    p0, p1, p2 = c + d * 44 + a * 30 - b * 16, c + d * 122 + a * 84 - b * 16, c + d * 60 + a * 144 - b * 16
    w.part = "arm"
    w.rod([p0, p1], 13, 14, 32, team, normal=b, fill=0.95)
    w.rod([p1, p2], 10, 11, 29, team, normal=b, fill=0.95)
    w.part = "scoop"
    for i in range(4):
        e = 0.2 + 0.62 * i
        o = a * math.cos(e) - d * math.sin(e)
        w.plate(p2 - d * 16 - a * 6 + o * 20, o, b, (15, 5, 36), other)


def ground(w):
    """Mud that has been driven on: slabs where the road is, ruts elsewhere, and what the lorries left."""
    base = np.array(SPOTS)
    f = land.noise(SEED, 3.0)
    for i, d in enumerate(W.fibonacci(1350) @ H.T):
        near = math.acos(min(1, (base @ d).max())) * G0
        a = W.tangent_pair(d)[0]
        w.part = "mud"
        w.plate(d * (G0 - 9 + 5 * float(f(d[None])[0])), d, W.unit(a + 0.5 * np.cross(d, a) * math.sin(3 * i)), (34, 7, 34), W.BLUE)
    others = [d for d in W.fibonacci(60) @ H.T if math.acos(min(1, (base @ d).max())) * G0 > 255]
    for k, d in enumerate(others):
        a, b = W.tangent_pair(d)
        team = W.TEAMS[k % 3]
        if k % 4 == 0:
            digger(w, d, k)
        elif k % 4 == 1:                                         # pipes in a pile
            w.part = "pipes"
            for x, h in ((-32, 16), (0, 16), (32, 16), (-16, 43), (16, 43), (0, 70)):
                c = d * (G0 + h) + a * x
                for s in range(7):
                    e = math.tau * s / 7
                    o = a * math.cos(e) + d * math.sin(e)
                    for z in (-1, 1):
                        w.plate(c + o * 12.5 + b * 23 * z, o, b, (10, 3.5, 42), team if x == 0 else W.BLUE)
        elif k % 4 == 2:                                         # boards with sticks between
            w.part = "boards"
            for j in range(5):
                for i in range(4):
                    w.plate(d * (G0 + 6 + 13 * j) + (a if j % 2 else b) * (i - 1.5) * 19, d, b if j % 2 else a, (15, 7, 80), team if j == 4 else W.BLUE)
        w.sow(d * (G0 + 2) + a * 74, d, (W.BED, W.WATER, W.CLIMB)[k % 3])


def build(w):
    for k in range(7):
        frame(w, k)
        crane(w, k)
    flyers(w)
    ground(w)
    land.first(w, "flyer", "load", "weight", "cab", "truss", "peak", "post", "beam", "bolt", "brace", "glass", "floor", "scaffold", "lace", "digger", "arm", "scoop", "pipes", "boards")


def by(k, x, y, h, th, fov=88):
    d, a, b = axes(k)
    return {"pos": (d * (G0 + h) + a * x + b * y).tolist(), "target": (d * (G0 + th)).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 960, "distance": 0.95, "centreOrigin": True, "fov": 56},
    "tower": by(2, 330, -260, 260, 200),
    "crane": by(0, -330, 250, 560, 420),
    "inside": by(4, 10, 20, 70, 330, 100),
    "low": by(3, 300, 260, 110, 150),
}
PARTS = {"nucleus": "Balloons", "membrane": "Balloonmorning", "cytoplasm": ("Chimneys", "streams"), "sky": "Dockside"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Cattail", "element": "Space", "count": 3, "cap": 6, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 9), ("Swallow", "Time", 6), ("Beetle", "Mass", 6), ("Crane", "Space", 3))]
HIVES = []
