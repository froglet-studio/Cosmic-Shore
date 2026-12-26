"""Things that cannot be made, and the one place from which each of them has been.

A picture of a thing says where its edges fall and nothing about how far off they are. So a beam may stop short in front of another and, from one
place in all the world, meet it exactly. A ring hangs at each such place. A wing's width to either side the whole thing comes apart.
"""
import math

import numpy as np

import land
import world as W

KEY = "fromhere"
SEED = 1223
NAME = "Only From Here"
DESCRIPTION = "Nine things that cannot exist, and a ring hung in the air in front of each. Look through the ring and the triangle closes, the stairs climb for ever and the frame is all in front of itself. Fly on, and watch it fall apart."
ORIGIN = {
    "maker": "a mimic that only has to fool one pair of eyes, in one place",
    "today": "disguises here work from every side (Orchid, Not a Flower)",
    "needs": "a likeness with a right place to stand",
}
H = W.frame([0.36, 0.54, 0.76], [0.9, 0.2, -0.4])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(9)]
KINDS = ("three", "stairs", "four", "three", "five", "stairs", "four", "three", "stairs")
FAR = 470.0


def place(k):
    """The middle of the thing, the way to the ring, and a right-handed set of axes with the last one toward the eye."""
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.9 * k + 0.7
    f = a * math.cos(t) + b * math.sin(t)
    v = W.unit(f * 0.90 + d * 0.42)
    up = W.unit(d - v * (d @ v))
    return d * 775, v, np.cross(up, v), up


def eye(k):
    c, v, x, y = place(k)
    return c + v * FAR


def bar(w, p, q, n, thick, sp, sq, skin):
    """A square beam from p to q that thins or swells from one end to the other, n courses long, a colour to each side."""
    g = W.unit(q - p)
    L = np.linalg.norm(q - p)
    A, B = skin["axes"]
    a = W.unit(A - g * (A @ g))
    b = np.cross(g, a)
    if b @ B < 0:
        b = -b
    w.part = "beam"
    for i in range(n):
        t = (i + 0.5) / n
        s = (sp + (sq - sp) * t) * thick
        m = p + (q - p) * t
        for o, u, team in ((a, b, skin["a"]), (-a, b, skin["a"]), (b, a, skin["b"]), (-b, a, skin["b"])):
            w.plate(m + o * s * 0.42, o, g, (s * 0.92 if u is a else s * 0.70, s * 0.15, L / n * 0.95), team)


def three(w, k):
    """Three beams, each square to the next. The end hangs far in front of the start, on the line from the ring."""
    c, v, x, y = place(k)
    e = eye(k)
    r = math.sqrt(2 / 3)
    X = [W.unit(v * math.sqrt(1 / 3) + (x * math.cos(q) + y * math.sin(q)) * r) for q in (math.pi / 2 + m * math.tau / 3 for m in range(3))]
    L = 232.0
    pts = [np.zeros(3)]
    for m in range(3):
        pts.append(pts[-1] + X[m] * L)
    mid = sum(pts[:3]) / 3
    mid = mid - v * (mid @ v)
    P = [c - v * 150 + q - mid for q in pts]
    # the start is moved on to the line from the eye to the end, so that the two meet
    ray = W.unit(P[3] - e)
    P[0] = e + ray * np.linalg.norm(P[0] - e)
    size = [np.linalg.norm(q - e) / FAR for q in P]
    for m in range(3):
        bar(w, P[m], P[m + 1], 6, 48, size[m], size[m + 1], {"axes": (X[(m + 1) % 3], X[(m + 2) % 3]), "a": W.TEAMS[(k + m + 1) % 3], "b": W.TEAMS[(k + m + 2) % 3] if m % 2 else W.BLUE})


def ring_of(w, k, n):
    """A frame of n beams. Each lies over the next one all the way round, which cannot be, and is not: it is a coil."""
    c, v, x, y = place(k)
    e = eye(k)
    R = 158.0
    coil = 62.0
    Q = []
    for m in range(n + 1):
        q = math.tau * (m + 0.5) / n + math.pi / 2
        depth = coil * (m - n / 2)
        flat = c + (x * math.cos(q) + y * math.sin(q)) * R
        g = W.unit(flat - e)
        Q.append(e + g * (np.linalg.norm(flat - e) - depth))
    size = [np.linalg.norm(q - e) / FAR for q in Q]
    for m in range(n):
        g = W.unit(Q[m + 1] - Q[m])
        p, q = Q[m] - g * 13 * size[m], Q[m + 1] + g * 13 * size[m + 1]
        bar(w, p, q, 6 if n == 4 else 5, 44, size[m], size[m + 1], {"axes": (np.cross(g, v), v), "a": W.TEAMS[(k + m) % 3], "b": W.BLUE if m % 2 else W.TEAMS[(k + m + 1) % 3]})


def stairs(w, k):
    """Four flights round a court, up all the way, and the top step stands on the bottom one."""
    c, v, x, y = place(k)
    e = eye(k)
    # up, for these stairs, leans back from the eye, so that a rise can hide in the depth
    up = W.unit(y * math.cos(0.95) + v * math.sin(0.95))
    back = np.cross(x, up)
    a = W.unit(x + back)
    b = W.unit(back - x)
    N = (8, 7, 5, 4)
    S, rise = 47.0, 11.0
    pts, dirs = [np.zeros(3)], []
    for g, n in zip((a, b, -a, -b), N):
        for _ in range(n):
            pts.append(pts[-1] + g * S + up * rise)
            dirs.append(g)
    pts = np.array(pts)
    net = pts[-1] - pts[0]
    want = v * (net @ v)
    T = np.linspace(0, 1, len(pts))
    pts = pts + np.outer(T, want - net)                          # shear away what is left over, so it closes on the line to the eye
    pts = pts - pts.mean(0) + c
    ray = W.unit(pts[-1] - e)
    fix = e + ray * np.linalg.norm(pts[0] - e) - pts[0]
    pts = pts + np.outer(1 - T, fix)
    for i in range(len(pts) - 1):
        g = dirs[i]
        s = np.linalg.norm(pts[i] - e) / FAR
        side = np.cross(up, g)
        corner = i and dirs[i - 1] is not g
        w.part = "step"
        w.plate(pts[i] + up * 3 * s, up, g, (52 * s, 7 * s, 44 * s), W.TEAMS[k % 3] if not corner else W.TEAMS[(k + 2) % 3])
        w.plate(pts[i] - up * 9 * s - g * 21 * s, g, side, (13 * s, 4 * s, 52 * s), W.BLUE)
        w.part = "wall"
        for z in (1, -1):
            w.plate(pts[i] - up * 31 * s + side * z * 24 * s, side, up, (43 * s, 5 * s, 46 * s), W.TEAMS[(k + 1) % 3] if i % 2 else W.BLUE)
        if i % 3 == 1:                                           # somebody going up, or perhaps down
            w.part = "walker"
            for h, wide in ((16, 12), (29, 15), (43, 10)):
                w.plate(pts[i] + up * h * s, g, up, (wide * s, 8 * s, 12 * s), W.TEAMS[(k + 2) % 3])


def ring(w, k):
    """Where to look from: a hoop with four marks on it, and a line of small lamps leading in."""
    c, v, x, y = place(k)
    e = eye(k)
    R = 58.0
    for i in range(20):
        q = math.tau * i / 20
        o = x * math.cos(q) + y * math.sin(q)
        w.part = "hoop"
        w.plate(e + o * R, o, np.cross(v, o), (17, 8, math.tau * R / 20 * 0.92), W.TEAMS[(k + 1) % 3] if i % 5 else W.BLUE)
        if i % 5 == 0:
            w.plate(e + o * (R + 21), v, o, (9, 7, 27), W.TEAMS[(k + 1) % 3])


def ground(w):
    """Blocks piled in corners, or a wall of hollow corners, whichever it was the last time you looked."""
    for i, d in enumerate(W.fibonacci(700) @ H.T):
        a, b = W.tangent_pair(d)
        if abs(d @ SPOTS[0]) < 0.98:
            a = W.unit(np.cross(d, SPOTS[0]))
            b = np.cross(d, a)
        for m in range(3):
            q = math.tau * m / 3 + math.pi / 6
            o = a * math.cos(q) + b * math.sin(q)
            w.part = "block"
            w.plate(d * (G0 - 6) + o * 17, W.unit(d + 0.38 * o), np.cross(d, o), (24, 6, 27), (W.BLUE, W.TEAMS[int(3 * i / 700)], W.BLUE)[m] if m != 2 else W.TEAMS[(int(3 * i / 700) + 1) % 3] if i % 3 == 0 else W.BLUE)
        if i % 13 == 0:
            w.sow(d * (G0 + 9), d, (W.BED, W.CLIMB, W.WATER)[(i // 13) % 3])


def build(w):
    for k, kind in enumerate(KINDS):
        if kind == "three":
            three(w, k)
        elif kind == "stairs":
            stairs(w, k)
        else:
            ring_of(w, k, 4 if kind == "four" else 5)
        ring(w, k)
    for m, d in enumerate(W.fibonacci(70) @ H.T):                # small open boxes, near side and far side the same
        r = 640 + 420 * ((m * 0.618) % 1.0)
        c = d * r
        if any(np.linalg.norm(c - place(k)[0]) < 265 or np.linalg.norm(np.cross(c - place(k)[0], place(k)[1])) < 190 and 0 < (c - place(k)[0]) @ place(k)[1] < 560 for k in range(9)):
            continue
        rng = np.random.default_rng(SEED + m)
        g = W.unit(rng.normal(size=3))
        u = W.unit(np.cross(g, rng.normal(size=3)))
        A = np.array([g, u, np.cross(g, u)])
        s = 27.0
        w.part = "box"
        for ax in range(3):
            for p in (-1, 1):
                for q in (-1, 1):
                    w.plate(c + (A[(ax + 1) % 3] * p + A[(ax + 2) % 3] * q) * s, A[(ax + 1) % 3], A[ax], (7, 7, 1.68 * s), W.TEAMS[(m + ax) % 3])
    ground(w)
    land.first(w, "walker", "step", "beam", "hoop", "wall", "box", "block")


def through(k, fov=62):
    c, v, x, y = place(k)
    e = eye(k)
    return {"pos": eye(k).tolist(), "target": c.tolist(), "fov": fov, "up": y.tolist()}


def aside(k, turn=1.1, far=430, fov=70):
    c, v, x, y = place(k)
    o = v * math.cos(turn) + x * math.sin(turn) + y * 0.25
    return {"pos": (c + W.unit(o) * far).tolist(), "target": c.tolist(), "fov": fov, "up": y.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "three": through(0),
    "undone": aside(0),
    "stairs": through(1, fov=70),
    "four": through(2),
    "five": through(4),
    "beside": aside(1, -0.9),
}
PARTS = {"nucleus": "Armillary", "membrane": "Rigging", "cytoplasm": ("Splinter", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Lotus", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 7), ("Silkmoth", "Time", 5), ("Swallow", "Space", 5), ("Beetle", "Mass", 4))]
HIVES = []
