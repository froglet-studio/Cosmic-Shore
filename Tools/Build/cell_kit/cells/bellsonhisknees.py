"""He is dressed all in white, and he has got bells on his knees.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "bellsonhisknees"
SEED = 3001
NAME = "They Do It at Five in the Morning in a Field"
DESCRIPTION = "There are eight of them, and they have all got beards. And they have got white trousers, and a hat with flowers on, and there are bells all the way up their legs. You can hear them coming. And they have got a hanky in each hand. A man does the accordion, and they all go up in the air at the same time, and they wave the hankies, and they all come down again. And then they get some sticks. And they hit the other one's stick, clack, and then they go round, and then clack. If you get it wrong then it is your fingers. My uncle has got one that goes a funny way. There is always one who is a horse, and there is always one who is a fool with a bladder on a stick, and he hits everybody. And I said, what is it for? And he said, it is to make the sun come up. And I said, but it comes up anyway. And he said, well then. It has never once not worked."
SUBJECT = "Morris dancing: Cotswold morris men in white with bell pads on their shins, handkerchiefs and clashing sticks, hobby horse, fool, May morning at dawn, accordion"
ORIGIN = {
    "maker": "my uncle, and seven more with beards",
    "today": "it is five in the morning, and here it comes",
    "needs": "somebody to do it, just in case",
}
GRASS, MEN, SUN = W.TEAMS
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
    for k in range(17):                                                      # it is to make the sun come up
        g = math.pi * (k + 0.0) / 16
        d = P(math.cos(g), math.sin(g), 0)
        s = P(-math.sin(g), math.cos(g), 0)
        n = 11 if k % 2 == 0 else 7
        for i in range(n):
            wide = (74 if k % 2 == 0 else 48) * (1 - 0.55 * i / n)
            for e in (-1, 1):
                fill(w, d * (450 + 60 * i) + s * e * wide * 0.52 + Z * (60 + 16 * i), Z, d, (wide * 0.96, 24, 55), W.BLUE if i == n - 1 else SUN, "sun", 424, 1168)
    G = -720.0
    H = lambda x, z: G + 34 * math.sin(x / 260 + 0.6) + 26 * math.cos(z / 230)
    for i in range(-17, 18):                                                 # in a field
        for j in range(-17, 18):
            x, z = 56.0 * i, 56.0 * j
            fill(w, P(x, H(x, z) - 16, z), P(-0.13 * math.cos(x / 260 + 0.6), 1, 0.11 * math.sin(z / 230)), X, (51, 9, 51), GRASS, "field", 600, 1172)
    LEAP = ("..h......h..", ".hh......hh.", "hhh.ffff.hhh", ".hm.ffff.mh.", "..m.wwww.m..", "..mmwbbwmm..", "...mmbbmm...", "....msmm....", "....mmsm....", "....wwww....", "...ww..ww...", "bbww....wwbb", "bbb......bbb")
    STAND = ("...ffff.....", "...ffff..hhh", "...wwww.hhh.", "...wbbw.mh..", "..mmbbmmm...", ".mmmmmmm....", ".m.msmm.....", ".m.mmsm.....", "hh.wwww.....", "hhhw..w.....", "h..w..w.....", "..bb..bb....", "..bb..bb....")
    KIND = {"h": (W.BLUE, "hankies"), "f": (GRASS, "flowers"), "w": (MEN, "whites"), "m": (MEN, "morris men"), "s": (SUN, "ribbons"), "b": (SUN, "bells")}
    for k in range(8):                                                       # they all go up in the air at the same time
        g = -math.pi / 2 + math.tau * (k + 0.5) / 8
        o = P(math.cos(g), 0, math.sin(g))
        s = P(-math.sin(g), 0, math.cos(g))
        rows = LEAP if k % 2 == 0 else STAND
        foot = H(690 * o[0], 690 * o[2]) + (130 if k % 2 == 0 else 14)
        for a, row in enumerate(rows):
            for b, ch in enumerate(row):
                if ch != ".":
                    dom, part = KIND[ch]
                    if ch == "b" and a < 9:
                        dom, part = W.BLUE, "beards"
                    out = 690 + (34 if ch in "hbs" else 0)
                    fill(w, o * out + s * 37 * (b - 5.5) + UP * (foot + 37 * (12 - a) + 18), o, UP, (33.5, 24 if ch != "h" else 12, 33.5), dom, part, 440, 1172)
    beast(w, P(0, H(0, -430) + 8, -430), UP, P(1, 0, -0.2), MEN, 1.5, 66, (44, 88), 34, 52, ((-24, -8), (-34, -52)), trim=SUN, part="hobby horse")
    a0 = P(0, H(0, 480) + 6, 480)                                            # a man does the accordion
    man(w, a0, UP, -Z, GRASS, 1.35, ((0.7, 0.2), (0.7, 0.2)), part="music")
    for i in range(-5, 6):
        fill(w, a0 + P(20 * i, 150, -84 - 2 * abs(i)), X, UP, (72, 13, 110 - 14 * (i % 2)), W.BLUE if i % 2 else SUN, "music", 424, 1172)
    for k in range(34):                                                      # there is a mist, and there are some trees
        g = math.pi * (k + 0.5) / 34 * 1.2 - 0.1 * math.pi
        q = P(1010 * math.cos(g), 0, 1010 * math.sin(g))
        for m in range(3):
            ring(w, q + UP * (G + 40 + 50 * m), UP, 44 - 11 * m, 7 - m, (14, 46), GRASS if k % 4 else W.BLUE, "hedge", 0.5)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bells", "ribbons", "beards", "hankies", "flowers", "whites", "morris men", "hobby horse", "music", "limb", "sun", "hedge", "field")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, -120, -1130], [0, -60, 0], 112),
    "jump": eye([-660, -420, -800], [0, -180, 0], 104),
    "above": eye([-420, 420, -940], [0, -160, 0], 108),
    "horse": eye([460, -380, -900], [0, -420, -100], 92),
}
PARTS = {"nucleus": "Bandstand", "membrane": "Weddingday", "cytoplasm": ("Redskirts", "even"), "sky": "Shecomesdowneventually"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Ladybird", "Mass", 3), ("Hare", "Time", 2))]
HIVES = []
