"""It goes at the speed that she used to.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "atherownspeed"
SEED = 2990
NAME = "She Waves at Everybody on the Way Up"
DESCRIPTION = "My nan has got a chair, and it goes up the stairs. There is a rail, and it goes round the bend. She does the belt up, and she puts her feet on the little shelf, and she puts her cup of tea on her knee. And then she holds the button down. And it goes mmmmmm. It is very slow. She goes past the picture of the boat, and she goes past Auntie Jean's wedding, and past the window, and she says hello to every one of them. I can go up and down six times before she gets there. We raced. The cat always gets on at the bottom, and he sits on her, and he looks at me. When you get to the top it turns round on its own so that you do not fall out. She said that when she was little she used to go down on a tray. She said that this is the same thing, but the other way."
SUBJECT = "Stairlift: an old lady in a chair climbing a curved rail up a winding staircase, a cat on her lap, family pictures on the wall, banister"
ORIGIN = {
    "maker": "my nan, and she used to do it on a tray",
    "today": "she has got as far as the window",
    "needs": "to hold the button down",
}
STAIR, CARPET, NAN = W.TEAMS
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

STEPS = 46
G0 = -math.pi / 2 - 2.35                                                     # so that she is in front, going past


def on(u, r, up=0.0):
    g = G0 + 7.3 * u
    return np.array([r * math.cos(g), -760 + 1130 * u + up, r * math.sin(g)])


def frame(u):
    g = G0 + 7.3 * u
    return np.array([math.cos(g), 0, math.sin(g)]), np.array([-math.sin(g), 0, math.cos(g)])


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    for k in range(STEPS):
        u = (k + 0.5) / STEPS
        o, t = frame(u)
        for m in range(7):                                                   # the stairs, with a carpet up the middle
            r = 492 + 52.0 * m
            deep = 7.3 / STEPS * r * 0.96
            run = 2 <= m <= 4
            fill(w, on(u, r), UP, t, (48, 17, deep), CARPET if run else STAIR, "stairs", 424, 1172)
        for r in (474,):                                                     # the banister
            if k % 2 == 0:
                for i in range(3):
                    fill(w, on(u, r, 30 + 40 * i), o, UP, (17, 17, 37), STAIR, "banister", 424, 1172)
            fill(w, on(u, r, 160), o, t + UP * 0.33, (26, 24, 7.3 / STEPS * r * 0.98), CARPET, "banister", 424, 1172)
        for e in range(2):                                                   # and there is a rail, and it goes round the bend
            v = (k + 0.25 + 0.5 * e) / STEPS
            o2, t2 = frame(v)
            fill(w, on(v, 850, 62), o2, t2 + UP * 0.183, (40, 40, 7.3 / STEPS * 850 * 0.47), NAN if (k + e) % 6 else W.BLUE, "rail", 424, 1172)
            if e and k % 3 == 0:
                fill(w, on(v, 850, 24), o2, UP, (22, 22, 30), NAN, "rail", 424, 1172)
    for u in (0.322,):                                                       # she is only half way
        o, t = frame(u)
        s = t
        K = 1.75
        c = on(u, 716, 118)
        q = lambda f, y, z=0.0: c + (o * f + UP * y + s * z) * K
        for i in range(-2, 3):
            for j in range(-2, 3):
                fill(w, q(17 * j + 4, 0, 18 * i), UP, o, (28, 22, 27), STAIR, "chair", 424, 1172)
            for j in range(6):
                fill(w, q(-42, 14 + 18 * j, 18 * i), o, UP, (28, 20, 28), STAIR, "chair", 424, 1172)
        for e in (-1, 1):
            for j in range(3):
                fill(w, q(-24 + 22 * j, 34, 52 * e), UP, o, (18, 16, 34), W.BLUE, "chair", 424, 1172)
        for i in range(-1, 2):
            fill(w, q(66, -48, 22 * i), UP, o, (34, 14, 44), STAIR, "chair", 424, 1172)
        tube(w, [q(-14, 12), q(-14, 52), q(-12, 88)], [44, 50, 34], NAN, "nan", 11, 32)
        for i, d in enumerate(W.fibonacci(46)):
            face = d @ o > 0.35 and d[1] < 0.6
            fill(w, q(-8, 122) + d * 27 * K, d, W.tangent_pair(d)[0], (25, 13, 25), NAN if face else W.BLUE, "nan", 424, 1172)
        for d in W.fibonacci(12):
            fill(w, q(-16, 156) + d * 12 * K, d, W.tangent_pair(d)[0], (20, 10, 20), W.BLUE, "nan", 424, 1172)
        for e in (-1, 1):
            fill(w, q(21, 126, 10 * e), o, UP, (13, 10, 15), CARPET, "her eyes", 424, 1172)
            tube(w, [q(-4, 16, 15 * e), q(46, 16, 15 * e), q(56, -40, 15 * e)], [24, 20, 16], NAN, "nan", 7, 30, lambda a, g: NAN if a < 1.1 else W.BLUE)
        tube(w, [q(-10, 86, 26), q(6, 104, 56), q(10, 150, 72)], [16, 14, 12], NAN, "waving", 6, 26)
        for i in range(4):
            fill(w, q(11, 170, 66 + 8 * i - 4), o, UP + s * 0.2 * (i - 1.5), (11, 11, 32), W.BLUE, "waving", 424, 1172)
        beast(w, q(24, 26), UP, s, CARPET, 0.62, 26, (26, 34), 30, 14, ((-18, 20), (-20, 62)), trim=W.BLUE, part="cat", head_turn=-0.8)
    pics = ("boat", "wedding", "sun", "house", "tree", "face")
    ART = {"boat": ("0001000", "0001100", "0001110", "0001000", "1111111", "0111110"), "wedding": ("0100010", "1110111", "0100010", "0101110", "0111111", "0101111"),
           "sun": ("1001001", "0011100", "1111111", "0011100", "1001001", "0000000"), "house": ("0001000", "0011100", "0111110", "0110110", "0111110", "0110110"),
           "tree": ("0011100", "0111110", "0111110", "0011100", "0001000", "0001000"), "face": ("0111110", "0101010", "0111110", "0100010", "0111110", "0011100")}
    for k in range(8):                                                       # she says hello to every one of them
        u = 0.06 + 0.118 * k
        if k == 2:
            continue
        o, t = frame(u)
        c = on(u, 985, 250)
        spare = 1140 - np.linalg.norm(c)
        if spare < 20:
            c = c * (1120 / np.linalg.norm(c))
        for a in range(-1, 7):
            for b in range(-1, 8):
                edge = a in (-1, 6) or b in (-1, 7)
                on_ = not edge and ART[pics[k % 6]][a][b] == "1"
                fill(w, c + UP * (2.5 - a) * 25 - t * (b - 3) * 25, -o, UP, (23, 22 if edge else (17 if on_ else 9), 23), NAN if edge else (CARPET if on_ else W.BLUE), "pictures", 440, 1174)
    for k in range(6):                                                       # I can go up and down six times
        u = (0.08, 0.20, 0.47, 0.62, 0.77, 0.92)[k]
        o, t = frame(u)
        man(w, on(u, 620, 10), UP, t * (-1) ** k, CARPET if k % 2 else NAN, 0.82, ((0.6, 0.3), (-0.6, 0.2)), 0.8, part="me")
    G = -905.0
    for i in range(-10, 11):
        for j in range(-10, 11):
            fill(w, P(56 * i, G, 56 * j), UP, X, (51, 14, 51), CARPET if (abs(i) + abs(j)) % 4 == 0 else (STAIR if (i + j) % 2 else W.BLUE), "hall", 600, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "her eyes", "nan", "waving", "cat", "limb", "chair", "me", "pictures", "rail", "banister", "stairs", "hall")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([150, 120, -1130], [0, -110, 0], 112),
    "nan": eye([250, -60, -1110], [-20, -190, -600], 88),
    "up": eye([-560, 420, -900], [60, -120, 0], 108),
    "down": eye([240, 860, -640], [-60, -200, 0], 108),
}
PARTS = {"nucleus": "Armchair", "membrane": "Lace", "cytoplasm": ("Button", "even"), "sky": "Ithoughtitwasfifty"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Kitten", "Mass", 2), ("Beetle", "Time", 3))]
HIVES = []
