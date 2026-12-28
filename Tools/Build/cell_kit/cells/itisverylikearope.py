"""It is an elephant and there are six men and they have all got a bit.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisverylikearope"
SEED = 3093
NAME = "I Have Got Hold of It"
DESCRIPTION = "They cannot see. And somebody has brought an elephant, and they have never had one before. And one of them has got the leg and he says it is a tree. And one has got the tail and he says it is a rope. And there is one with the ear, and he says it is a fan, and one with the side says that it is a wall. And one has got the tusk and he says that it is a spear. And one of them has got the trunk, and he let go. And then they had a fight. And they were all right! They were all right about the bit that they had got. And my mum says that people tell it as if they are the one who can see the elephant. And nobody ever says, I am the one with the tail. And in science they did it on purpose. There is a thing that is a wave if you do it like this, and it is a lot of little bits if you do it like that. And it is not that it changes. It is that we have only got hands. And you could walk round. That is what I would do. I would say to the man with the rope, swap. And the elephant has got its eye open. And it has got six men on it, and they all smell different, and it knows exactly what they are."
SUBJECT = "The blind men and the elephant parable, touching trunk tusk ear leg tail, partial knowledge, wave particle duality"
ORIGIN = {
    "maker": "somebody who brought an elephant",
    "today": "they are all right",
    "needs": "swapping",
}
ELEPHANT, THEM, BLANKET = W.TEAMS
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
    R = P(700, 545, 480)                                                     # it is an elephant
    for k, q in enumerate(W.fibonacci(640)):
        o = q * R
        if o[2] < -90 and (o[0] / 440) ** 2 + ((o[1] + 10) / 385) ** 2 < 1:
            continue
        n = W.unit(q / R)
        cover = o[1] > 250 and abs(o[0]) < 330
        fill(w, o, n, X - n * n[0], (65, 4, 60), (BLANKET if int((o[0] + 700) / 66) % 3 else W.BLUE) if cover else (W.BLUE if k % 9 == 0 else ELEPHANT), "an elephant", 446, 1130)
    for i in range(12):                                                      # with a fringe
        x = -330 + 60 * i
        for m in range(2):
            fill(w, P(x, 236 - 40 * m, -(455 - 0.0002 * x * x)), -Z, UP, (36 - 10 * m, 14, 37), BLANKET if (i + m) % 2 else W.BLUE, "an elephant", 446, 1130)
    for (x, z) in ((-390, -300), (-330, 290), (400, -300), (360, 290)):
        tube(w, [P(x, -330, z), P(x + 6, -520, z * 1.06), P(x, -770, z * 1.06)], [138, 116, 112], ELEPHANT, "its legs", 14, 50, lambda t, g: W.BLUE if t > 1.86 or int(t * 9) % 3 == 0 else ELEPHANT)
        for i in range(-2, 3):
            fill(w, P(x + 42 * i, -770, z * 1.06 - 126), -Z, UP, (34, 14, 34), W.BLUE, "its legs", 446, 1130)
    h = P(-700, 250, -330)
    f = W.unit(P(-0.62, -0.05, -0.78))
    s = np.cross(UP, f)
    for k, q in enumerate(W.fibonacci(210)):
        o = f * q[0] * 190 + UP * q[1] * 215 + s * q[2] * 180
        fill(w, h + o, f * q[0] / 190 + UP * q[1] / 215 + s * q[2] / 180, UP, (47, 8, 47), W.BLUE if k % 9 == 0 else ELEPHANT, "its face", 446, 1130)
    for e in (-1, 1):
        n = W.unit(f * 0.75 + s * e * 0.66 + UP * 0.12)                      # and the elephant has got its eye open
        for m in range(2):
            fill(w, h + n * (198 + 12 * m) - UP * 4, n, UP, ((46, 20)[m], 12, (36, 20)[m]), (W.BLUE, BLANKET)[m], "its eye", 446, 1130)
        for j in range(8):                                                   # and one with the ear, and he says it is a fan
            for i in range(-4, 5):
                u, v = i / 4, j / 7
                wd = 170 * math.sin(math.pi * (0.16 + 0.76 * v) ** 0.8)
                q = h - f * 70 + s * e * (165 + 300 * v * 0.86) + UP * (60 + u * wd) - f * 50 * v * v
                fill(w, q, f + s * e * 0.25, UP, (45, 6, wd / 4 * 0.94), W.BLUE if j == 7 or abs(i) == 4 else ELEPHANT, "its ears", 446, 1130)
        tube(w, [h + f * 140 + s * 84 * e - UP * 110, h + f * 210 + s * 100 * e - UP * 210, h + f * 330 + s * 104 * e - UP * 230], [30, 25, 13], W.BLUE, "its tusks", 7, 34, None)
    tr = [h + f * 170 - UP * 70, h + f * 250 - UP * 260, h + f * 230 - UP * 470, h + f * 260 - UP * 640, h + f * 340 - UP * 690]
    tr = [P(*p) * (1.0 if np.linalg.norm(p) < 1060 else 1060 / np.linalg.norm(p)) for p in tr]
    tube(w, tr, [92, 72, 54, 42, 36], ELEPHANT, "its trunk", 11, 40, lambda t, g: W.BLUE if int(t * 6) % 3 == 0 else ELEPHANT)
    tl = [P(690, 180, -60), P(790, 60, -110), P(810, -140, -130), P(790, -300, -140)]
    tube(w, tl, [26, 20, 17, 15], ELEPHANT, "its tail", 6, 34, None)
    for i in range(7):
        d = W.unit(P(0.14 * (i - 3), -1, 0.1 * (i % 3 - 1)))
        fill(w, tl[-1] + d * 50, Z, d, (11, 12, 90), BLANKET, "its tail", 446, 1130)
    def one(c, f, k, arms, stride=0.2, lean=0.0):
        f = W.unit(P(*f))
        man(w, P(*c), UP + f * lean, f, THEM, k, arms, stride, part="six men")
        s = np.cross(UP, f)
        hd = P(*c) + W.unit(UP + f * lean) * k * 184
        for i in range(-2, 3):                                               # they cannot see
            n = W.unit(f + s * 0.42 * i)
            fill(w, hd + n * 36 * k + UP * 5, n, s, (15 * k, 11, 15 * k), BLANKET, "six men", 446, 1130)
        for m in range(4):
            r = (38, 40, 34, 20)[m] * k
            for i in range(9):
                g = math.tau * i / 9
                v = f * math.cos(g) + s * math.sin(g)
                fill(w, hd + UP * (18 + 9 * m) * k + v * r, v + UP * 0.35 * m, W.unit(v * 0.3 + np.cross(UP, v)), (13 * k, 11, math.tau * r / 9 * 0.95), W.BLUE if m % 2 else THEM, "six men", 446, 1130)
    one((-190, -770, -620), (-0.72, 0, 0.7), 1.75, ((1.0, 0.7), (1.0, 0.3)))           # and he says it is a tree
    one((830, -700, -330), (-0.35, 0, 0.94), 1.75, ((0.8, 1.35), (0.9, 0.9)))           # and he says it is a rope
    one((300, -770, -680), (0.1, 0, 1), 1.9, ((0.9, 0.8), (0.9, 1.1)))                  # and one with the side says that it is a wall
    one((-560, -740, -560), (-0.6, 0, -0.5), 1.5, ((1.0, 1.4), (0.6, 0.9)))             # it is a spear
    one((-300, -200, -900) if False else (-420, -770, -110), (-1, 0, -0.4), 1.4, ((1.0, 1.2), (0.6, 0.4)))
    one((60, 545, -120), (-1, 0, -0.2), 1.35, ((0.8, -0.2), (0.8, 0.0)), 0.9)           # and one of them has got on top
    for i in range(-18, 19):
        for j in range(-18, 19):
            x, z = 56 * i + (28 if j % 2 else 0), 56 * j
            q = P(x, -800, z)
            if np.linalg.norm(q) > 1100:
                continue
            fill(w, q, UP, X, (53, 10, 53), W.BLUE if (i + 2 * j) % 4 < 2 else (THEM if j % 2 else BLANKET), "the ground", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "its eye", "six men", "limb", "its tusks", "its trunk", "its tail", "its face", "its ears", "its legs", "an elephant", "the ground")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -40, 0], 124),
    "face": eye([-560, 60, -1040], [-640, 40, -400], 96),
    "tail": eye([860, -60, -820], [640, -240, -200], 96),
    "back": eye([-500, 420, 960], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Seesaw", "membrane": "Hehasgotthebottom", "cytoplasm": ("Trunkcall", "even"), "sky": "Warmerbynow"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Delphinapterus", "Mass", 2), ("Stingray", "Charge", 2), ("Guitarfish", "Space", 4), ("Aurelia", "Time", 4), ("HorseshoeCrab", "Mass", 4))]
HIVES = []
