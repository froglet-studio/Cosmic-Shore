"""There are two of them, and they are not quite the same.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onetoeacheye"
SEED = 2962
NAME = "It Is Two Flat Ones"
DESCRIPTION = "They are both flat. You can look at them all you like. And they are nearly the same, but they are not, that one was took from a bit further over. And you put them in the holder, and you put your nose in, and one eye gets that one and the other eye gets the other one, and they have a talk about it. And then it goes in. It goes right in, you could put your arm in it. There is a man on a bridge and he is in front of the bridge. The Queen had a go on it at the Exhibition, and then everybody wanted one, there were a quarter of a million of them in three months. If you shut one eye he goes flat again. Nobody has touched him."
SUBJECT = "The stereoscope: two flat photographs from slightly different viewpoints fused into one deep picture, Wheatstone and Brewster, binocular vision, Victorian stereo cards"
ORIGIN = {
    "maker": "a man with two cameras, one next to the other",
    "today": "both of your eyes have been talking about it, and it has gone in",
    "needs": "you not to shut one",
}
WATER, BRIDGE, WOODEN = W.TEAMS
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

WIDE, TALL = 27, 31                                                          # how many bits there are in one of the flat ones


def flat(i, j, slide):
    """What colour a bit of the picture is. Things that are close move over more than things that are far off."""
    u, v = (i + 0.5) / WIDE * 2 - 1, (j + 0.5) / TALL * 2 - 1
    a = u - 0.20 * slide                                                     # him. He is the closest
    if (a / 0.13) ** 2 + ((v + 0.02) / 0.115) ** 2 < 1 or (abs(a) < 0.17 and -0.62 < v < -0.13) or (0.035 < abs(a) < 0.16 and -0.95 < v < -0.6):
        return "man"
    if abs(a) < 0.24 and 0.06 < v < 0.13 or abs(a) < 0.14 and 0.06 < v < 0.27:
        return "hat"
    a = u - 0.07 * slide                                                     # and that is the bridge
    deck = 0.12 - 0.34 * a * a
    if deck - 0.09 < v < deck + 0.13:
        return "bridge"
    if v < deck and (a / 0.68) ** 2 + ((v + 0.72) / 0.62) ** 2 > 1 and v > -0.72:
        return "bridge"
    a = u + 0.10 * slide                                                     # and that is a church, a long way off
    if (abs(a + 0.52) < 0.10 and v < 0.58) or (0.58 <= v < 0.90 and abs(a + 0.52) < 0.11 * (0.92 - v) / 0.34):
        return "church"
    return "water" if v < -0.55 else "sky"


def build(w):
    look = {"man": WOODEN, "hat": W.BLUE, "bridge": BRIDGE, "church": WATER, "water": WATER, "sky": None}
    for e in (-1, 1):                                                        # the two flat ones, side by side in the holder
        c = np.array([765.0 * e, 40.0, 30.0])
        n = W.unit(np.array([-0.32 * e, 0, -1.0]))
        x = W.unit(np.cross(UP, -n))
        x = x if x[0] > 0 else -x
        for i in range(WIDE):
            for j in range(TALL):
                what = flat(i, j, e)
                if look[what] is None:
                    continue
                p = c + x * (i - (WIDE - 1) / 2) * 24.0 + UP * (j - (TALL - 1) / 2) * 24.0
                fill(w, p, n, x, (21.5, 18, 21.5), look[what], "picture", 440, 1165)
        for k in range(-7, 8):
            for s in (-1, 1):
                fill(w, c + x * 48.0 * k + UP * s * 392, n, x, (30, 30, 44), WOODEN, "frame", 440, 1165)
                fill(w, c + UP * 50.0 * k + x * s * 346, n, UP, (30, 30, 46), WOODEN, "frame", 440, 1165)
    for k in range(-14, 9):                                                  # the stick that it is all on
        for s in (-1, 1):
            fill(w, np.array([31.0 * s, -505.0, 52.0 * k]), UP, Z, (56, 40, 49), WOODEN, "rail", 440, 1165)
    for k in range(-15, 16):
        fill(w, np.array([54.0 * k, -455.0, 60.0]), UP, X, (74, 46, 51), WOODEN, "bar", 440, 1165)
    tube(w, [(0, -540, -380), (0, -700, -395), (0, -860, -420)], (40, 52, 44), WOODEN, "handle", 10, 38.0, lambda u, g: W.BLUE if abs(u - 1) < 0.12 else WOODEN)
    for e in (-1, 1):                                                        # where you put your nose, and the two bits of glass
        c = np.array([135.0 * e, -400.0, -830.0])
        for r, d in ((104, WOODEN), (78, W.BLUE)):
            ring(w, c, Z, r, round(math.tau * r / 30), (22, 60 if r > 90 else 30), d, "lens")
    for i in range(24):
        g = math.pi * (i + 0.5) / 24
        for m in range(3):
            fill(w, np.array([300 * math.cos(g), -420 + 175 * math.sin(g), -870.0 - 44 * m]), X * math.cos(g) + UP * math.sin(g), Z, (36, 16, 40), BRIDGE, "hood", 440, 1165)
    # and that is what you get. It is on the other side, and you could put your arm in it
    for i in range(-15, 16):
        for m in range(9):
            x, z = 56.0 * i, 560 + 46.0 * m
            y = 20 - 0.00045 * x * x
            if m < 5:
                fill(w, np.array([x, y, z]), UP + X * 0.0009 * x, Z, (50, 26, 42), BRIDGE, "deep", 455, 1165)
        for z in (548.0, 756.0):
            x = 56.0 * i
            y = 20 - 0.00045 * x * x
            fill(w, np.array([x, y + 42, z]), Z, X, (46, 20, 52), BRIDGE if i % 3 else W.BLUE, "deep", 455, 1165)
            for m in range(11):
                v = y - 34 - 42.0 * m
                if v > -480 and ((x / 470) ** 2 + ((v + 490) / 420) ** 2 > 1):
                    fill(w, np.array([x + (14 if m % 2 else -14), v, z]), Z, X, (38, 26, 51), BRIDGE, "deep", 455, 1165)
    man(w, np.array([-330.0, -330.0, 1020.0]), UP, Z, WOODEN, 1.5, ((0.1, 0.0), (0.7, 0.9)), hat=WATER, part="him")
    for m in range(4):
        ring(w, np.array([-330.0, -350.0 - 40 * m, 1020.0]) * (1 - 0.03 * m), UP, 72 + 9 * m, 14, (16, 36), W.BLUE if m == 0 else WOODEN, "post")
    for i in range(-18, 19):
        for j in range(-4, 19):
            p = np.array([58.0 * i, -530 + 12 * math.sin(i * 0.8 + j * 0.5), 58.0 * j + 40])
            if p[2] > 210:
                fill(w, p, UP + 0.16 * X * math.cos(i * 0.8 + j * 0.5), X, (50, 14, 52), WATER if (i + 2 * j) % 7 else W.BLUE, "river", 480, 1140)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hat", "him", "limb", "post", "lens", "hood", "frame", "picture", "handle", "rail", "bar", "deep", "river")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1172], [0, -20, 0], 114),
    "left": eye([-560, 60, -960], [-740, 20, 0], 88),
    "deep": eye([180, 130, 1160], [-120, -120, 560], 108),
    "nose": eye([420, -120, -1080], [-60, -420, -300], 96),
}
PARTS = {"nucleus": "Betterorworse", "membrane": "Watchers", "cytoplasm": ("Ladybird", "even"), "sky": "Tenpaces"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Lotus", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Crane", "Space", 2), ("Butterfly", "Time", 3))]
HIVES = []
