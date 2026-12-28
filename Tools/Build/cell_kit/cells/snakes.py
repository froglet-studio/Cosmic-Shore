"""A board game with no edge to it: ladders that arch from square to square, and four snakes to slide down.

A ladder is a way up and a snake is a way down, and that is the whole game. The snakes are hollow from the jaws to the tip of the tail, so the
way down is on the inside.
"""
import math

import numpy as np

import land
import world as W

KEY = "snakes"
SEED = 877
NAME = "Snakes and Ladders"
DESCRIPTION = "A board that wraps round the whole world. Climb the ladders rung by rung from square to square, then fly in at a snake's open jaws and ride it all the way down to the tail."
ORIGIN = {
    "maker": "long hollow bodies that let small ones pass through them",
    "today": "nothing that lives here can be gone into and come out of again (ECOSYSTEM 41.3)",
    "needs": "a body that is also a road",
}
H = W.frame([0.40, 0.45, 0.80], [0.85, -0.35, -0.2])
AXES = [(np.eye(3)[i] * s, np.eye(3)[(i + 1) % 3]) for i in range(3) for s in (1, -1)]
M = 7
G0 = 456.0


def spot(f, i, j):
    n, u = AXES[f]
    v = np.cross(n, u)
    a, b = (math.tan((t / M - 0.5) * math.pi / 2) for t in (i, j))
    return H @ W.unit(n + u * a + v * b)


def between(a, b, q):
    ang = math.acos(np.clip(a @ b, -1, 1))
    return (a * math.sin((1 - q) * ang) + b * math.sin(q * ang)) / math.sin(ang)


def board(w):
    for f in range(6):
        for i in range(M):
            for j in range(M):
                d = spot(f, i + 0.5, j + 0.5)
                c = [spot(f, i + a, j + b) * G0 for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
                along = c[1] + c[2] - c[0] - c[3]
                over = c[2] + c[3] - c[0] - c[1]
                n = f * M * M + i * M + j
                dark = (i + j) % 2 == 0
                w.part = "square"
                for q in (-1, 1):
                    w.plate(d * (G0 - 8) + over * q / 8, d, along, (np.linalg.norm(over) / 4 * 0.90, 7, np.linalg.norm(along) / 2 * 0.90), W.TEAMS[(f // 2) % 3] if dark else W.BLUE)
                if n % 4 == 1:                                   # a pip on some squares, as on a real board
                    w.part = "mark"
                    for k in range(6):
                        e = math.tau * k / 6
                        a = W.unit(along - d * (along @ d))
                        o = a * math.cos(e) + np.cross(d, a) * math.sin(e)
                        w.plate(d * (G0 + 3) + o * 19, d, np.cross(d, o), (7, 6, 18), W.TEAMS[(f // 2 + 1) % 3])
                elif n % 9 in (4, 7):
                    w.sow(d * G0, d, (W.BED, W.CLIMB, W.WATER)[(n // 3) % 7 % 3])


LADDERS = [((0, 1, 1), (2, 5, 2), 230), ((0, 5, 5), (4, 1, 3), 270), ((1, 2, 4), (3, 4, 1), 250), ((1, 6, 0), (5, 2, 5), 220), ((2, 1, 6), (1, 5, 5), 300),
           ((3, 1, 1), (0, 3, 6), 280), ((4, 5, 0), (3, 6, 5), 240), ((5, 5, 2), (2, 2, 0), 260)]
SNAKES = [((0, 3, 3), (3, 1, 4), 1), ((2, 3, 3), (5, 1, 1), -1), ((4, 3, 3), (0, 1, 5), 1), ((1, 3, 1), (4, 5, 5), -1)]


def ladder(w, k):
    a, b = (spot(f, i + 0.5, j + 0.5) for f, i, j in LADDERS[k][:2])
    lift = LADDERS[k][2]
    team = W.TEAMS[k % 3]
    qs = np.linspace(0, 1, 90)
    mid = np.array([between(a, b, q) * (G0 + 6 + lift * math.sin(math.pi * q) ** 0.8) for q in qs])
    side = W.unit(np.cross(a, b))
    w.part = "rail"
    for g in (-1, 1):
        w.rod(mid + side * g * 56, 17, 15, 46, team, normal=lambda _c: side)
    p = W.resample(mid, 52)
    w.part = "rung"
    for i in range(1, len(p) - 1):
        w.plate(p[i], p[i], side, (13, 11, 92), W.BLUE if i % 2 else W.TEAMS[(k + 1) % 3])
    w.sow(mid[45] + W.unit(mid[45]) * 20, W.unit(mid[45]), W.BASKET)


def snake(w, k):
    (hf, tf, turn) = SNAKES[k]
    a, b = spot(hf[0], hf[1] + 0.5, hf[2] + 0.5), spot(tf[0], tf[1] + 0.5, tf[2] + 0.5)
    side = W.unit(np.cross(a, b)) * turn
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    pts = []
    for q in np.linspace(0, 1, 220):
        wave = 0.27 * math.sin(math.tau * 2.4 * q) * min(1, 5 * q)
        d = W.unit(between(a, b, q) + side * wave)
        r = 850 - (850 - 500) * q ** 0.75 + 38 * math.sin(math.tau * 3.1 * q + k)
        pts.append(d * r)
    pts = np.array(pts)

    def fat(f):
        return 47 + 8 * math.sin(math.pi * min(1, 1.6 * f)) - 27 * max(0.0, (f - 0.55) / 0.45) ** 1.4

    def coat(j, i, n):                                           # a zigzag down the back, and a pale belly
        zig = abs((j % 6) - 3)
        back = min((i - 2) % 9, (2 - i) % 9)
        return trim if back <= (1 if zig > 1 else 0) else team if (i + j) % 9 != 6 else W.BLUE
    w.part = "snake"
    land.tube(w, pts, fat, 9, 33, coat, thick=7, wrap=0.86)
    # the head: a swelling behind the eyes, then two jaws that are each half a pipe, held open
    go = W.unit(pts[0] - pts[4])
    up = W.unit(pts[0] - go * (pts[0] @ go))
    s = np.cross(up, go)
    c = pts[0] + go * 4
    w.part = "head"

    def hoop(m, axis, over, r, long, angles, colour):
        t = np.cross(over, axis)
        for i, e in enumerate(angles):
            o = over * math.cos(e) + t * math.sin(e)
            w.plate(m + over * r * 0.82 * math.cos(e) + t * r * 1.18 * math.sin(e), o, axis, (r * colour[1], 9, long), colour[0](i))
    for j in range(3):
        r = (62, 74, 74)[j]
        hoop(c + go * (17 + 34 * j), go, up, r, 31, [math.tau * i / 10 for i in range(10)], (lambda i, j=j: trim if i == 0 or (j == 1 and i in (1, 9)) else team, 0.58))
    hinge = c + go * 104
    for jaw in (1, -1):
        axis = W.unit(go + up * jaw * (0.42 if jaw > 0 else 0.50))
        over = W.unit(up * jaw - axis * (up @ axis) * jaw)
        for j in range(4):
            r = (72, 68, 58, 40)[j]
            hoop(hinge + axis * (18 + 34 * j) + over * -4, axis, over, r, 31, [-1.35, -0.68, 0.0, 0.68, 1.35], (lambda i, jaw=jaw: trim if i == 2 and jaw > 0 else team, 0.62))
        if jaw > 0:
            w.part = "fang"
            for g in (-1, 1):
                root = hinge + axis * 112 + np.cross(over, axis) * g * 26 + over * 20
                w.rod([root, root - over * 34 - axis * 6, root - over * 62 - axis * 20], 12, 9, 30, W.BLUE)
            w.part = "head"
    w.part = "eye"
    for g in (-1, 1):
        n = W.unit(up * 0.75 + s * g)
        e = c + go * 88 + up * 57 + s * g * 66
        for i in range(6):                                       # a ring you can see through, with a slit in it
            f = math.tau * i / 6
            o = go * math.cos(f) + np.cross(n, go) * math.sin(f)
            w.plate(e + n * 8 + o * 19, n, np.cross(n, o), (10, 9, 18), trim)
        w.plate(e + n * 10, n, np.cross(n, go), (7, 9, 24), W.BLUE)
    w.part = "tongue"
    root = c + go * 70 - up * 30
    fork = c + go * 235 - up * 12
    w.rod(np.array([root, root + go * 70 + up * 4, fork]), 13, 6, 30, trim, normal=lambda _c: up)
    for g in (-1, 1):
        w.rod(np.array([fork + s * g * 8, fork + go * 34 + s * g * 22 + up * 8, fork + go * 56 + s * g * 46 + up * 24]), 8, 5, 26, trim, normal=lambda _c: up)


def counter(w, f, i, j, team, trim):
    """A turned pawn: skirt, waist, collar and an open ball for a head."""
    d = spot(f, i + 0.5, j + 0.5)
    a, b = W.tangent_pair(d)
    w.part = "pawn"
    shape = ((0, 44), (12, 46), (34, 27), (84, 15), (96, 25), (106, 17), (124, 33), (150, 33), (168, 15))
    for q, ((h0, r0), (h1, r1)) in enumerate(zip(shape[:-1], shape[1:])):
        for k in range(8):
            e = math.tau * (k + 0.5) / 8
            o = a * math.cos(e) + b * math.sin(e)
            u = o * (r1 - r0) + d * (h1 - h0)
            t = np.cross(d, o)
            w.plate(d * (G0 + 4 + (h0 + h1) / 2) + o * (r0 + r1) / 2, np.cross(t, u), u, ((r0 + r1) * 0.414 * 0.9, 6, np.linalg.norm(u) * 0.86), trim if q in (3, 4) else team)


def build(w):
    for k in range(len(SNAKES)):
        snake(w, k)
    for k in range(len(LADDERS)):
        ladder(w, k)
    for q, (f, i, j) in enumerate(((0, 2, 5), (1, 4, 3), (2, 6, 5), (3, 5, 3), (4, 0, 1), (5, 3, 6), (0, 4, 0), (3, 2, 6), (5, 6, 0))):
        counter(w, f, i, j, W.TEAMS[q % 3], W.TEAMS[(q + 1) % 3])
    board(w)
    land.first(w, "eye", "fang", "tongue", "head", "rung", "rail", "snake", "pawn", "mark")


def by(k, along, off, up, look, fov=90):
    a = spot(SNAKES[k][0][0], SNAKES[k][0][1] + 0.5, SNAKES[k][0][2] + 0.5)
    b = spot(SNAKES[k][1][0], SNAKES[k][1][1] + 0.5, SNAKES[k][1][2] + 0.5)
    s = W.unit(np.cross(a, b)) * SNAKES[k][2]
    f = W.unit(a - b * (a @ b))
    p = a * 850
    return {"pos": (p + f * along + s * off + a * up).tolist(), "target": (p + f * look).tolist(), "fov": fov, "up": a.tolist()}


SHOTS = {
    "whole": {"azimuth": 215, "elevation": 12, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 52},
    "head": by(0, 330, 250, 60, 60),
    "jaws": by(1, 430, 40, 20, 0, 80),
    "body": by(2, -120, 420, 130, -260, 92),
    "board": by(3, -150, 330, -120, -700, 96),
}
PARTS = {"nucleus": "Knot", "membrane": "Matsatthebottom", "cytoplasm": ("Scrumping", "streams"), "sky": "Highboard"}
FLORA = [
    {"species": "Allium", "element": "Space", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 3, "cap": 5, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jerboa", "Time", 6), ("Hare", "Time", 4), ("Beetle", "Mass", 6), ("Hummingbird", "Charge", 5), ("Firefly", "Charge", 4), ("Swallow", "Space", 5))]
HIVES = []
