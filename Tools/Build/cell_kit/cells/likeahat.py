"""It is a boat, and he has got it on like a hat.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "likeahat"
SEED = 2994
NAME = "It Only Wants to Go Round"
DESCRIPTION = "There is a beetle coming up the lane, and it has got two legs, and it is a man. He has got his boat on his back. It is only a basket. It is a basket with a cow on it, and tar, so that it does not come in. And he puts it in the river and he gets in the middle, very carefully, and he sits down. It is round, so it has not got a front. It does not mind which way it goes. If you do it like a normal boat then you just go round and round in the same place, and all of the ducks look at you. You have to do an eight with the paddle, over the front. Like stirring. And there are two of them, one on each side of the river, and there is a net in between, and they both go down in the dark and they do not say anything. That is how they get the salmon. They are only allowed twelve of those, now. When he has finished he puts it back on."
SUBJECT = "Coracle: a small round basket boat of woven ash and hide and tar, carried on a man's back like a shell, two coracles with a salmon net between them, River Teifi, figure of eight paddle"
ORIGIN = {
    "maker": "somebody with a hedge, a cow and some tar",
    "today": "he has finished, and he has put it back on",
    "needs": "to be stirred",
}
RIVER, HIDE, ASH = W.TEAMS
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


def bowl(w, c, D, r, n, part, inside):
    """Half a basket, with its middle at c and its outside pointing along D."""
    x, y = W.tangent_pair(D)
    rows = max(4, round(r * 1.7 / n))
    for m in range(rows):
        g = math.pi / 2 * 1.08 * (m + 0.35) / rows
        s = r * math.sin(g) ** 0.72
        h = r * 0.86 * max(-0.1, math.cos(g))
        k = max(5, round(math.tau * s / n))
        for i in range(k):
            a = math.tau * (i + 0.5 * (m % 2)) / k
            o = x * math.cos(a) + y * math.sin(a)
            q = c + o * s + D * h
            lath = round(a / math.tau * 16 * 4) % 4 == 0
            fill(w, q, o * math.sin(g) + D * math.cos(g) * 1.2, o * math.cos(g) - D * math.sin(g), (math.tau * s / k * 0.9, 18, n * 0.92), W.BLUE if lath and inside else HIDE, part, 424, 1172)


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    D = W.unit(P(0.10, 0.80, 0.60))                                          # it is a boat, and he has got it on like a hat
    x, y = W.tangent_pair(D)
    bowl(w, D * 40, D, 690, 52, "boat", True)
    for m in range(3):                                                       # the edge of it is a plait
        for i in range(84):
            a = math.tau * (i + m / 3) / 84
            o = x * math.cos(a) + y * math.sin(a)
            t = -x * math.sin(a) + y * math.cos(a)
            b = 2 * math.pi * (i * 0.25 + m / 3)
            fill(w, o * (712 + 26 * math.cos(b)) - D * (20 - 26 * math.sin(b)), o, t + 0.4 * D * math.cos(b), (24, 24, 50), ASH if m else W.BLUE, "edge", 424, 1172)
    for i in range(-14, 15):                                                 # the plank that he sits on, and the strap
        v = 46.0 * i
        if abs(v) > 380:
            fill(w, x * v + D * 10, D, x, (120, 22, 43), ASH, "seat", 424, 1172)
    for e in (-1, 1):                                                        # it has got two legs, and it is a man
        tube(w, [P(190 * e, -400, 20), P(220 * e, -560, -40 * e), P(200 * e, -740, -110 * e), P(200 * e, -880, -130 * e)], [104, 96, 76, 66], RIVER, "legs", 12, 46)
        for i in range(4):
            fill(w, P(200 * e, -912, -130 * e - 70 + 44 * i), UP, Z, (96 - 8 * (3 - i), 44, 41), ASH, "boots", 424, 1172)
        tube(w, [P(330 * e, -330, 0), P(520 * e, -400, -140), P(600 * e, -200, -260), P(610 * e, -20, -300)], [80, 66, 54, 46], RIVER, "arms", 10, 44, lambda u, g: RIVER if u < 2.4 else W.BLUE)
    for i in range(9):                                                       # the paddle. He has got it under his arm
        fill(w, P(690, -560 + 92.0 * i * 0.9, -330 + 12 * i), Z, UP, (30, 30, 78), ASH, "paddle", 424, 1172)
    for i in range(-1, 2):
        for j in range(4):
            fill(w, P(690 + 40 * i, -620 - 44.0 * j, -336), Z, UP, (37, 20, 41), ASH if i else W.BLUE, "paddle", 424, 1172)
    G = -930.0
    R = lambda x: 120 * math.sin(x / 260.0) + 430
    for i in range(-13, 14):                                                 # the lane, and then the river, and it has not got a front either
        for j in range(-13, 14):
            px, pz = 54.0 * i, 54.0 * j
            wet = pz > R(px) - 230 if px > 0 else pz > R(px) - 120
            lane = abs(px + 60 * math.sin(pz / 200.0)) < 150 and not wet
            q = P(px, G - 10 - (24 - 12 * math.sin(px / 60.0 + pz / 90.0)) * wet, pz)
            fill(w, q, UP + (0.18 * X * math.cos(px / 60.0) if wet else 0 * X), X, (49, 14, 49), RIVER if wet else (W.BLUE if lane else (ASH if (i + j) % 3 else HIDE)), "ground", 600, 1172)
    for k, (cx, cz) in enumerate(((-560, 560), (480, 640))):                 # there are two of them, one on each side, and there is a net
        c = P(cx, -735, cz)
        bowl(w, c, -UP, 128, 36, "the two of them", False)
        ring(w, c + UP * 12, UP, 150, 26, (22, 24), ASH, "the two of them")
        man(w, c - UP * 60, UP, P(0, 0, -1), ASH if k else RIVER, 0.92, ((0.8, 0.1), (0.8, 0.1)), part="the two of them")
        fill(w, c + P(0, 40, -90), Z, UP, (18, 18, 190), W.BLUE, "the two of them", 440, 1172)
    for i in range(17):
        for j in range(6):
            t = (i + 0.5) / 17
            q = P(-430 + 780 * t, -780 - 26 * j - 60 * math.sin(math.pi * t), 590 + 60 * t + 130 * math.sin(math.pi * t))
            if (i + j) % 2 == 0:
                fill(w, q, Z, P(1, 0.9, 0), (8, 8, 52), HIDE, "net", 440, 1172)
                fill(w, q + X * 4, Z, P(1, -0.9, 0), (8, 8, 24), HIDE, "net", 440, 1172)
    for k, (px, pz, h) in enumerate(((-330, 430, 250), (0, 560, 330), (300, 420, 210))):    # a salmon does not mind either
        c = P(px, G + h, pz)
        for i in range(-4, 5):
            a = 0.24 * i
            r = 52 * (1 - (i / 4.8) ** 2) ** 0.6 + 6
            q = c + P(210 * math.sin(a), 210 * (math.cos(a) - 1), 0)
            ring(w, q, P(math.cos(a), -math.sin(a), 0), r, max(5, round(r / 6)), (12, 42), W.BLUE if i % 3 == 0 else ASH, "salmon")
        for e in (-1, 1):
            fill(w, c + P(-210, -90 + 40 * e, 0), Z, P(-1, 0.9 * e, 0), (32, 12, 66), ASH, "salmon", 440, 1172)
    for k in range(6):                                                       # and all of the ducks look at you
        c = P(-330 + 130.0 * k, G + 26, 250 + 60 * math.sin(2.2 * k) - (60 if k > 2 else 0))
        for (a, b, r) in ((0, 0, 30), (-26, 38, 18)):
            for q in W.fibonacci(12 if b == 0 else 8):
                fill(w, c + P(0, b, a) + q * r, q, W.tangent_pair(q)[0], (r * 0.8, 9, r * 0.8), HIDE if b else W.BLUE, "ducks", 440, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "ducks", "salmon", "net", "the two of them", "limb", "edge", "paddle", "arms", "legs", "boots", "seat", "boat", "ground")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-120, -160, -1130], [0, -60, 0], 116),
    "hat": eye([-900, 420, -520], [0, 40, 60], 108),
    "river": eye([-560, -500, 900], [100, -560, 200], 108),
    "ducks": eye([660, -660, -640], [-60, -420, 200], 112),
}
PARTS = {"nucleus": "Bessiewentfirst", "membrane": "Thisisyourcard", "cytoplasm": ("Allfools", "even"), "sky": "Notwhereitwasput"}
FLORA = [
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Paddlefish", "Charge", 4), ("Clawfish", "Time", 4), ("Calopteryx", "Mass", 4), ("Otter", "Mass", 2), ("Symphysodon", "Space", 4))]
HIVES = []
