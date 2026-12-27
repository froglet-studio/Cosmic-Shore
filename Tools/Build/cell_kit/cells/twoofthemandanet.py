"""It has got two hulls and a trampoline.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "twoofthemandanet"
SEED = 3015
NAME = "One of Them Is in the Air"
DESCRIPTION = "It is two boats, and they are very thin, and they are holding hands. And in between them there is only a net. You can lie on it, and look down through the holes at the sea going past your nose. And when the wind gets under it, one of the boats comes right up out of the water, and it is dripping, and all of the people run and hang off that side on wires with their bottoms over the sea. And it is best when it is only just up. That is what my cousin says. You want it to be up, because then there is only one boat to drag along, and you do not want it to be any more up than that. She calls it kissing. And if it goes too far then it is a table. It is ever so good at being upside down, it likes it, and it does not want to go back. People went all over the whole sea in two canoes tied together, with pigs, and they did not have a map. They had a man who lay down in the bottom and he felt the waves in his back."
SUBJECT = "a catamaran flying one hull, crew out on trapeze wires, trampoline net between the hulls, Polynesian voyaging canoe"
ORIGIN = {
    "maker": "two boats that liked one another",
    "today": "it is only just up, and that is the best",
    "needs": "three people with their bottoms over the sea",
}
HULLS, SAIL, CREW = W.TEAMS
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


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    T = 0.34                                                                 # one of them is in the air
    f = W.unit(P(-0.90, 0.04, 0.42))                                        # the way they are going
    s0 = W.unit(np.cross(UP, f))
    s = s0 * math.cos(T) + UP * math.sin(T) * (1 if s0[0] > 0 else -1)
    s = s if s[0] > 0 else -s                                                # out to the right, and up
    if s[1] < 0:
        s = s - 2 * UP * s[1]
    s = W.unit(s - f * (s @ f))
    u = np.cross(f, s)
    u = u if u[1] > 0 else -u
    L = lambda a, b, c: f * a + u * b + s * c                                # along, up, across
    for e in (-1, 1):                                                        # they are very thin, and they are holding hands
        n = 34
        for m in range(n):
            t = (m + 0.5) / n
            a = -760 + 1540 * t
            fat = 104 * min(1, ((1 - t) / 0.45)) ** 0.6 * (0.72 + 0.28 * min(1, t / 0.2))
            deep = 176 * (1 - 0.35 * max(0, t - 0.6) / 0.4)
            top = -250 + 60 * max(0, t - 0.6)
            for j in range(13):
                g = math.pi * j / 12
                q = L(a, top - deep * math.sin(g) ** 0.8, 560 * e + fat * math.cos(g))
                fill(w, q, u * -math.sin(g) + s * math.cos(g) * 1.2, f, ((math.pi * fat + deep) / 13 * 0.8, 8, 1540 / n * 0.93), W.BLUE if j in (0, 12) or j == 6 and e > 0 else HULLS, "hulls", 424, 1172)
            for c in (-1, 0, 1):
                fill(w, L(a, top + 8, 560 * e + fat * 0.62 * c), u, f, (fat * 0.56, 9, 1540 / n * 0.93), W.BLUE if c else HULLS, "decks", 424, 1172)
        for i in range(6):                                                   # a rudder, and a board
            for j in range(2):
                fill(w, L(-800 - 30 * j, -330 - 46 * i, 560 * e), s, u, (28, 16, 43), CREW, "rudders", 424, 1172)
                fill(w, L(60 - 34 * j, -430 - 44 * i, 560 * e), s, u, (32, 14, 41), CREW, "boards", 424, 1172)
    for a in (-440, 440):
        for i in range(-10, 11):
            fill(w, L(a, -236 if abs(i) > 8 else -300 + 60 * (abs(i) / 9) ** 4, 51 * i), u, s, (43, 40, 48), HULLS, "beams", 424, 1172)
    for i in range(-8, 9):                                                   # and in between them there is only a net
        for j in range(26):
            c, a = 54.0 * i, -400 + 32.0 * j
            y = -430 - 40 * (1 - (i / 8.5) ** 2)
            if j % 2 == 0:
                fill(w, L(a, y, c), u, s, (10, 8, 51), SAIL, "net", 420, 1172)
            if i % 1 == 0:
                fill(w, L(a, y, c + 27), u, f, (9, 8, 30), W.BLUE, "net", 420, 1172)
    for i in range(17):                                                      # the stick in the middle
        q = L(330, 330 + 47 * i, 0)
        ring(w, q, u, 21, 6, (20, 44), W.BLUE if i % 6 == 0 else HULLS, "mast")
    for i in range(18):                                                      # that is what the wind is pushing
        for j in range(16):
            b = 440 + 44 * j
            wide = 860 * (1 - 0.72 * (j / 15) ** 1.4)
            x = (i + 0.5) / 18
            q = L(300 - wide * x, b, -115 * math.sin(math.pi * x) * (1 - 0.3 * j / 15))
            n_ = s + f * -0.42 * math.cos(math.pi * x)
            fill(w, q, n_, f, (41, 4.8, wide / 18 * 0.93), W.BLUE if j % 5 == 4 else SAIL, "sail", 424, 1172)
    for j in range(17):                                                      # and a little one at the front
        for i in range(8):
            b = -160 + 66 * j
            wide = 330 * (1 - j / 17)
            x = (i + 0.5) / 8
            q = L(760 - 400 * j / 17 - wide * x, b, -60 * math.sin(math.pi * x))
            fill(w, q, s, f, (62, 9, wide / 8 * 0.9), SAIL if (j // 2) % 3 else W.BLUE, "jib", 424, 1172)
    for k in range(3):                                                       # they all run and hang off that side on wires
        a = 200 - 230 * k
        feet = L(a, -210, 668)
        d = W.unit(s * 0.93 + u * 0.36)
        K = 1.55
        man(w, feet, d, u - d * (u @ d), CREW, K, ((0.6, 0.5), (0.7, 0.3)), hat=HULLS if k == 1 else None, part="cousins")
        ring(w, feet + d * 100 * K, d, 50, 9, (13, 30), W.BLUE, "cousins")
        a0, b0 = feet + d * 100 * K + u * 46, L(330, 900, 10)
        m = 24
        for i in range(m):
            fill(w, a0 + (b0 - a0) * (i + 0.5) / m, f, b0 - a0, (9, 9, np.linalg.norm(b0 - a0) / m * 0.9), W.BLUE, "wires", 424, 1172)
    low = L(0, -400, -560)[1]
    for i in range(-18, 19):                                                 # the sea is going past your nose
        for j in range(-18, 19):
            x, z = 60.0 * i, 60.0 * j
            q = P(x, 0, z)
            a = q @ W.unit(f * P(1, 0, 1))
            y = -590 + 34 * math.sin(a / 120 + 0.4 * math.sin(x / 200)) + 16 * math.sin(z / 110)
            if (i * 5 + j * 3) % 8 == 0:
                continue
            fill(w, P(x, y, z), P(0.1 * math.sin(a), 1, 0.05), f * P(1, 0, 1), (55, 5, 55), W.BLUE if y > -560 else SAIL, "sea", 424, 1172)
    for k in range(90):                                                      # it is dripping
        t = (k * 0.7549) % 1
        v = (k * 0.5698) % 1
        q = L(-700 + 1300 * t, -430, 560) - UP * (20 + 300 * v)
        fill(w, q, Z, UP, (13, 13, 30), W.BLUE if k % 3 else CREW, "drips", 424, 1172)
        c = L(-560 - 500 * t, -330, -560 + 200 * (v - 0.5)) + UP * 170 * math.sin(math.pi * t) * v
        fill(w, c, UP, f, (26, 17, 34), W.BLUE if k % 4 else CREW, "wake", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "cousins", "rudders", "boards", "wires", "hulls", "decks", "beams", "limb", "mast", "sail", "jib", "net", "drips", "wake", "sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-120, 60, -1150], [0, 20, 0], 116),
    "cousins": eye([640, 760, 720], [160, 120, 220], 98),
    "under": eye([-620, -300, -900], [0, -120, 0], 108),
    "sail": eye([-1040, 260, -240], [0, 160, 0], 108),
}
PARTS = {"nucleus": "Gondolier", "membrane": "Submarinecut", "cytoplasm": ("Drop", "streams"), "sky": "Shallows"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 5), ("Crab", "Mass", 3), ("Hare", "Time", 2))]
HIVES = []
