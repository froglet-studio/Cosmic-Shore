"""It is a goose, and she is going up the stairs, and there is an old man.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "whitherdoiwander"
SEED = 3073
NAME = "He Would Not Say What"
DESCRIPTION = "It is a goose. And she is going up the stairs, and then she is going down the stairs, and she is in my lady's chamber. And nobody stops her. And there is an old man in there, and he will not say his prayers. And she takes him by the left leg, and she throws him down all of the stairs! She is only a goose. And I said to my dad, what is it for? And he said nobody knows. He said that somebody told him it was about a priest who was hiding in the wall. There were some houses with a little room behind the chimney, and there was a priest in it, and you had to be ever so quiet. And there is one that they did not find for three hundred years. But he says that is probably not it. It is just a goose. And a goose is a very good thing to have at night. There were some asleep on a hill, in Rome, and there was an army coming up in the dark, and the dogs did not say anything. And the geese did. They shouted the whole place down. So she is not wandering at all. She is going round and looking in every room. She does it every night. And there was one person in it who should not have been there."
SUBJECT = "Goosey Goosey Gander on the stairs, old man thrown down by the left leg, priest hole, geese of the Capitol"
ORIGIN = {
    "maker": "nobody knows, and somebody told my dad that it was a priest",
    "today": "she is looking in every room",
    "needs": "you to say your prayers",
}
STAIR, GOOSE, HIM = W.TEAMS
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
    N = 46                                                                   # she is going up the stairs, and then she is going down the stairs
    st = lambda i: (-math.pi / 2 - 0.9 + math.tau * 1.75 * i / N, -720 + 1240 * i / N)
    for i in range(N):
        g, y = st(i)
        o = P(math.cos(g), 0, math.sin(g))
        t = P(-o[2], 0, o[0])
        for m in range(6):
            r = 450 + 66 * m
            wd = math.tau * 1.75 * r / N
            for h in (-1, 1):
                fill(w, o * r + UP * y + t * wd * 0.25 * h, UP, o, (wd * 0.47, 7.5, 62), W.BLUE if 2 <= m <= 3 else STAIR, "the stairs", 424, 1172)
        for m in range(3):
            fill(w, o * (480 + 130 * m) + UP * (y - 16) - t * math.tau * 1.75 * (480 + 130 * m) / N * 0.5, t, o, (24, 12, 122), W.BLUE, "the stairs", 424, 1172)
        if o[2] > -0.55 or i % 2 == 0:                                       # a rail with nobody holding it
            for j in range(3):
                fill(w, o * 800 + UP * (y + 34 + 42 * j), o, UP, (15, 15, 39), W.BLUE, "the banisters", 424, 1172)
        g2, y2 = st(i + 1)
        a, b = o * 800 + UP * (y + 165), P(math.cos(g2), 0, math.sin(g2)) * 800 + UP * (y2 + 165)
        fill(w, (a + b) / 2, UP, b - a, (16, 15, np.linalg.norm(b - a) * 0.94), STAIR, "the banisters", 424, 1172)
    c = P(-120, -10, -640)                                                   # it is a goose
    f = W.unit(P(0.88, 0.16, -0.42))
    s = np.cross(UP, f)
    for k, q in enumerate(W.fibonacci(230)):
        v = f * q[0] * 265 + UP * q[1] * 150 + s * q[2] * 150
        fill(w, P(-500, -330, -540) + v, f * q[0] / 265 + UP * q[1] / 150 + s * q[2] / 150, f, (44, 14, 52), W.BLUE if k % 9 == 0 or q[1] < -0.5 else GOOSE, "a goose", 424, 1172)
    b0 = P(-500, -330, -540)
    tube(w, [b0 + f * 190 + UP * 70, b0 + f * 290 + UP * 190, b0 + f * 280 + UP * 340, b0 + f * 330 + UP * 440], [82, 60, 48, 50], GOOSE, "her neck", 10, 40, None)
    h = b0 + f * 350 + UP * 470
    for q in W.fibonacci(60):
        fill(w, h + f * q[0] * 84 + UP * q[1] * 64 + s * q[2] * 62, f * q[0] + UP * q[1] + s * q[2], f, (33, 13, 33), GOOSE, "her face", 424, 1172)
    for i in range(4):
        for e in (-1, 1):
            fill(w, h + f * (86 + 24 * i) + UP * (e * (17 - 3 * i) - 6), UP * e, f, (52 - 8 * i, 14, 23), HIM, "her face", 424, 1172)
    for e in (-1, 1):
        fill(w, h + f * 30 + s * e * 62 + UP * 18, s * e, f, (24, 15, 24), HIM, "her face", 424, 1172)
        for r in range(3):
            for i in range(7 - r):
                fill(w, b0 + f * (110 - 58 * i - 14 * r) + UP * (80 - 50 * r + 16 * i) + s * e * (150 + 14 * (2 - r) + 6 * i), s * e + UP * 0.3, f - UP * 0.3, (46, 13, 74), W.BLUE if r == 2 else GOOSE, "her wings", 424, 1172)
        for i in range(3):
            fill(w, b0 - UP * (150 + 28 * i) + s * 60 * e + f * 20 * e, f, UP, (16, 16, 27), HIM, "her feet", 424, 1172)
        for i in range(3):
            fill(w, b0 - UP * 240 + s * 60 * e + f * (20 * e + 14 + 24 * i), UP, f, (28 + 16 * i, 12, 23), HIM, "her feet", 424, 1172)
    for i in range(4):
        fill(w, b0 - f * (255 + 40 * i) + UP * (40 + 34 * i), UP + f * 0.6, f - UP * 0.7, (90 - 14 * i, 13, 42), GOOSE, "her wings", 424, 1172)
    c = P(560, -150, -560)                                                   # and she throws him down all of the stairs
    u = W.unit(P(0.62, -0.72, 0.1))
    man(w, c, u, W.unit(P(-0.6, -0.5, -0.5)), HIM, 2.3, ((1.2, 0.9), (1.1, 0.3)), 1.0, part="an old man")
    a0, a1 = h + f * 120, c + W.unit(P(0.2, 0.5, 0)) * 10                     # by the left leg
    for i in range(6):
        r = 120 - 9 * i
        x, yy = W.tangent_pair(u)
        for j in range(12):
            g = math.tau * j / 12
            v = x * math.cos(g) + yy * math.sin(g)
            fill(w, c + u * (30 + 38 * i) + v * r, v - u * 0.2, u + v * 0.2, (math.tau * r / 12 * 0.92, 12, 36), W.BLUE if j % 3 == 0 else HIM, "his nightshirt", 424, 1172)
    for k in range(4):                                                       # and somebody's slippers
        q = P(700 - 40 * k, 180 + 90 * k, -420 - 90 * (k % 2))
        for i in range(4):
            d = W.unit(P(math.cos(k * 2), math.sin(k * 1.3), math.sin(k * 2)))
            fill(w, q + d * 26 * i, W.tangent_pair(d)[0], d, (46 - 5 * i, 20 if i else 40, 24), HIM if i else W.BLUE, "his slippers", 424, 1172)
    for k in range(5):                                                       # and she is looking in every room
        g = 0.2 + 0.62 * k
        o = P(math.cos(g), 0, math.sin(g))
        t = P(-o[2], 0, o[0])
        y0 = -520 + 235 * k
        for i in range(-2, 3):
            for j in range(6):
                q = o * 960 + t * 50 * i + UP * (y0 + 52 * j)
                if q @ q > 1130 ** 2:
                    continue
                fill(w, q, o, UP, (47, 15, 49), W.BLUE if abs(i) == 2 or j == 5 else GOOSE if (k + i + j) % 5 else HIM, "every room", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "her face", "her neck", "her feet", "limb", "an old man", "his nightshirt", "his slippers", "her wings", "a goose", "the banisters", "every room", "the stairs")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -40, 0], 124),
    "goose": eye([-160, 60, -1150], [-300, -150, -560], 88),
    "him": eye([860, 160, -800], [560, -220, -500], 92),
    "above": eye([180, 1080, -330], [0, -60, 0], 106),
}
PARTS = {"nucleus": "Rubberduck", "membrane": "Castlekeep", "cytoplasm": ("Swanlake", "even"), "sky": "Winterroom"}
FLORA = [
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Duskbat", "Mass", 4), ("Opabinia", "Space", 4), ("Owl", "Space", 2), ("Anglerfish", "Charge", 2), ("Flittermouse", "Space", 3))]
HIVES = []
