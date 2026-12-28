"""It is exactly as far to that one as it is to that one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "betweentwohaystacks"
SEED = 2835
NAME = "He Is Not Going to Be Hurried"
DESCRIPTION = "There is a donkey, and there is a heap of hay over there, and there is a heap of hay over there. They are just the same size. They are just as far away, and they smell the same, and it is a flat field. He is very hungry. He would like to go to that one, but why should he go to that one and not that one? He would need a reason, and he is a sensible donkey. So he is standing here, and he is thinking about it. It has been said that he will starve. They have been saying so for six hundred years, and they always say it was a man called Buridan who said it, and he never did, he only had a dog. But it does happen in computers. There is a little switch that has got to be a yes or a no, and now and again it gets asked at just the wrong moment, and it stands there in the middle for ages. A fly has landed on his left ear."
SUBJECT = "Buridan's ass, a donkey between two equal piles of hay, paradox of free will and indecision, Jean Buridan, metastability in electronics, symmetry"
ORIGIN = {
    "maker": "six hundred years of people saying that somebody else had said it",
    "today": "he is thinking about it, and a fly has landed on his left ear",
    "needs": "a reason",
}
DONKEY, HAY, FIELD = W.TEAMS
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


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)


R = 505.0                                       # the hill that he is standing on


def out(g):
    """So many degrees round from the top. It is the same to the left as it is to the right."""
    a = math.radians(g)
    return np.array([math.sin(a), math.cos(a), 0.0])


def stack(w, e, k):
    """A heap of hay. There is another one just like it."""
    u = out(66 * e)
    a = np.array([u[1], -u[0], 0]) * e
    c = u * R
    for m in range(13):
        y = 27 + 41 * m * k
        t = m / 12
        r = (205 * (1 - 0.10 * t) if t < 0.45 else 205 * 0.955 * math.sqrt(max(0.02, 1 - ((t - 0.45) / 0.58) ** 2))) * k
        n = max(5, int(math.tau * r / 40))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = a * math.cos(g) + Z * math.sin(g)
            v = np.cross(u, o) * math.cos(0.9) + u * math.sin(0.9) * (1 if (i + m) % 2 else -1)
            p = c + u * y + o * r
            if fits(p, 455, 1168):
                w.part = "hay"
                w.plate(p, o + u * 0.3 * (t > 0.45), v, (24, 12, 53), HAY if (i * 2 + m) % 5 else W.BLUE)
    for m in range(5):                                                       # a fork stuck in it
        p = c + u * (440 + 38 * m) * k + a * (30 + 26 * m)
        if fits(p, 455, 1168):
            w.part = "fork"
            w.plate(p, Z, u + a * 0.68, (15, 15, 41), FIELD)


def build(w):
    k = 2.35
    beast(w, UP * (R + 14) + X * 0, UP, X - Z * 0.22, DONKEY, k, legs=76, neck=(30, 66), ears=88, nose=46, tail=((-16, -20), (-20, -62)), part="donkey", head_turn=1.05)
    for e in (-1, 1):
        stack(w, e, 0.98)
    for g10 in range(-52, 53):                                               # a flat field, which has had to be bent to get it all in
        g = g10 * 2.0
        u = out(g)
        a = np.array([u[1], -u[0], 0])
        for j in range(-5, 6):
            p = u * (R - 8 - 1.2 * j * j) + Z * 50 * j
            if abs(g10) > 48 - abs(j) or not fits(p, 440, 1160):
                continue
            w.part = "field"
            w.plate(p, u - Z * 0.03 * j, a, (46, 12, 15.5), FIELD if (g10 % 6) and j % 4 else W.BLUE)
        if g10 % 2 == 0 and 5 < abs(g10) < 24:                               # how far it is. It is the same
            p = u * (R + 26) - Z * 218
            w.part = "far"
            w.plate(p, u, a, (17, 14, 24), DONKEY)
    for e in (-1, 1):                                                        # people who have come to see if he will
        for i, g in enumerate((104, 122)):
            u = out(g * e)
            dom = (FIELD, HAY)[i]
            man(w, u * (R + 6 + 30 * i) - Z * 130, u, -Z - np.array([u[1], -u[0], 0]) * 0.8 * e, dom, 1.35, ((0.8, 0.5 - i), (0.3, -0.5)), hat=DONKEY if i else None, part="man")
            for m in range(3):
                for j in range(-2, 3):
                    v = out((g + 5 * (m - 1)) * e)
                    w.part = "field"
                    w.plate(v * (R - 10 + 30 * i) + Z * (-130 + 50 * j), v, Z, (42, 12, 46), FIELD if j else W.BLUE)
    f = UP * (R + 14) + np.array([250.0, 560.0, -190.0])                     # the fly
    for q in W.fibonacci(9):
        w.part = "fly"
        w.plate(f + q * 14, q, W.tangent_pair(q)[0], (12, 7, 12), HAY)
    for e in (-1, 1):
        w.plate(f + X * 24 * e + UP * 17, UP + X * 0.4 * e, X, (15, 7, 34), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "donkey", "man", "fork", "hay", "fly", "far", "field")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 160, -1165], [0, 60, 0], 118),
    "donkey": eye([150, 620, -960], [0, 720, 0], 92),
    "hay": eye([620, 420, -900], [560, 260, 0], 92),
    "below": eye([-300, -420, -1060], [0, 60, 0], 112),
}
PARTS = {"nucleus": "Steamroller", "membrane": "Oneofeach", "cytoplasm": ("Bee", "even"), "sky": "Justtheonemore"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
