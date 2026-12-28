"""Everybody has gone except for that one, in the middle.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onlyoneleft"
SEED = 2960
NAME = "You Have Got to Finish in the Middle"
DESCRIPTION = "There are thirty-two of them and there is one hole. You jump over somebody, and then they are out. That is all it is. You can do it on your own, that is what it is for, it is for when nobody will play. At the start there are far too many of them, and then for a bit it goes very well, and then there are four, and they are all in different corners and they can not reach each other. That is what always happens. You are supposed to have one left. And it is supposed to be in the middle, where the hole was. My grandad can do it. He does it without looking and he does not say anything, he just puts the last one in and goes and puts the kettle on."
SUBJECT = "Peg solitaire on the English cross board, thirty-three holes and thirty-two marbles, jumping and removing until one is left in the centre"
ORIGIN = {
    "maker": "somebody that nobody would play with",
    "today": "there is only the one left, and he is just putting it down",
    "needs": "one hole with nobody in it, or you can not start",
}
HOLES, HAND, BOARD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
    P = [np.array(p, float) for p in pts]
    q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            q.append((0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), i + t))
    q.append((P[-1], len(P) - 1.0))
    L = [0.0]
    for (a, _), (b, _) in zip(q, q[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = max(1, round(L[-1] / step))
    for k in range(m):
        s = L[-1] * (k + 0.5) / m
        i = min(len(q) - 2, int(np.searchsorted(L, s)) - 1)
        i = max(0, i)
        f = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        p = q[i][0] * (1 - f) + q[i + 1][0] * f
        u = q[i][1] * (1 - f) + q[i + 1][1] * f
        ax = W.unit(q[i + 1][0] - q[i][0])
        r = float(np.interp(u, range(len(radii)), radii))
        x = W.unit(np.cross(ax, np.array([0.35, 0.1, -0.93])))
        y = np.cross(ax, x)
        for e in range(n):
            g = math.tau * (e + 0.5 * (k % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)

STEP = 272.0                                                                 # from one hole to the next one
TOP = -520.0
CROSS = [(i, j) for i in range(-3, 4) for j in range(-3, 4) if abs(i) < 2 or abs(j) < 2]


def marble(w, c, r, dom, stripe):
    for q in W.fibonacci(round(4 * math.pi * r * r / 1150)):
        fill(w, c + q * r, q, W.tangent_pair(q)[0], (31, 13, 31), stripe if abs(q @ W.unit(np.array([0.5, 0.7, 0.3])) - 0.15) < 0.22 else dom, "marble", 440, 1168)


def build(w):
    for k in range(32):                                                      # everybody who is out. They have to go round the edge
        g = math.tau * (k + 0.5) / 32
        c = np.array([1010 * math.sin(g), TOP + 28, -1010 * math.cos(g)])
        marble(w, c, 62.0, (HAND, HOLES, BOARD)[k % 3], W.BLUE)
    for i, j in CROSS:                                                       # the holes. A hole is a little cup, with a ring round it
        c = X * STEP * 0.88 * i + Z * STEP * 0.88 * j + UP * TOP
        for m, (r, y, tall, tilt) in enumerate(((94, 6, 26, 2.2), (70, -20, 40, 1.0), (40, -48, 40, 2.6))):
            n = max(6, round(math.tau * r / 36))
            for e in range(n):
                g = math.tau * (e + 0.5 * m) / n
                o = np.array([math.cos(g), 0, math.sin(g)])
                fill(w, c + o * r + UP * y, UP * tilt - o * (1 if m else -0.6), o, (math.tau * r / n * 0.88, 13, tall), HOLES if m else W.BLUE if not (i or j) else HOLES, "hole", 440, 1165)
    for q in range(5):                                                       # the lines, so that you know who you are allowed to jump
        pass
    for m in range(19):                                                      # the board. It has been turned, it is all one piece of wood
        r = 46.0 + 57.0 * m
        if 930 < r < 1085:
            y = TOP - 62
        else:
            y = TOP - 8 if r < 930 else TOP - 6
        n = max(6, round(math.tau * r / 62))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = o * r
            if any(math.hypot(p[0] - STEP * 0.88 * a, p[2] - STEP * 0.88 * b) < 122 for a, b in CROSS):
                continue
            fill(w, p + UP * y, UP, o, (math.tau * r / n * 0.9, 20, 51), BOARD, "board", 440, 1168)
    for m in range(4):
        for i in range(56):
            g = math.tau * (i + 0.5 * (m % 2)) / 56
            o = np.array([math.cos(g), 0, math.sin(g)])
            fill(w, o * (980 - 34 * m) + UP * (TOP - 100 - 34 * m), o - UP * 0.8, np.cross(o, UP), (36, 20, math.tau * 980 / 56 * 0.9), BOARD if m % 2 == 0 else HOLES, "edge", 440, 1168)
    # his hand. It has done this before
    P = lambda a, b, c: np.array([a, b, c], float)
    tube(w, [P(560, 780, 560), P(470, 740, 440), P(390, 690, 330)], (150, 150, 158), HOLES, "cuff", 20, 44.0, lambda u, g: W.BLUE if u > 1.55 else HOLES)
    tube(w, [P(400, 720, 330), P(300, 720, 210), P(170, 690, 90)], (118, 168, 150), HAND, "palm", 20, 42.0)
    for pts, r in ((((190, 700, 40), (-80, 700, -80), (-330, 520, -190), (-440, 250, -240)), (66, 62, 56, 38)),
                   (((230, 690, -20), (90, 640, -290), (-60, 430, -470), (-130, 190, -540)), (66, 62, 56, 38)),
                   (((330, 640, 20), (440, 500, -210), (440, 260, -380), (400, 60, -440)), (74, 70, 62, 44)),
                   (((200, 740, 130), (-90, 760, 90), (-380, 640, 60), (-560, 440, 40)), (60, 58, 52, 36))):
        tube(w, [P(*p) for p in pts], r, HAND, "finger", 10, 34.0, lambda u, g: W.BLUE if u > 2.6 and math.sin(g) > 0.45 else HAND)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "marble", "finger", "palm", "cuff", "hole", "edge", "board")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 330, -1120], [0, 0, 0], 112),
    "holes": eye([-760, 120, -780], [60, -560, 0], 96),
    "hand": eye([-900, 640, -330], [80, 420, 0], 100),
    "edge": eye([520, -330, -960], [-300, -480, -300], 96),
}
PARTS = {"nucleus": "Falseteeth", "membrane": "Suits", "cytoplasm": ("Bubbles", "even"), "sky": "Hearth"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Lotus", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Time", 4), ("Moth", "Space", 3), ("Ant", "Mass", 3))]
HIVES = []
