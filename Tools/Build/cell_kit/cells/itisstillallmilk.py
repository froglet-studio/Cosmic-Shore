"""It is still all milk, and her arms hurt.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisstillallmilk"
SEED = 2999
NAME = "You Are Not Allowed to Stop Now"
DESCRIPTION = "You put the cream in there, and you put the lid on, and there is a stick coming out of the lid with a cross on the bottom. And you go up and down. Up and down. And nothing happens. You do it for the whole of a song and you look, and it is still all cream. You do it for all of the songs that you know. And then just when you can not do it any more, it goes heavy. And then it goes flop. And you look in there, and there are some yellow bits, and they are all holding on to each other. It was in there all the time! It was only that it was all in tiny drops, with a coat on, and you have knocked their coats off. And if you stop too soon then you have got nothing, only a wet cat. They used to say that it was a witch when it would not come. They put a hot poker in. My great gran put sixpence under it. She said it was mostly your arms, though."
SUBJECT = "Butter churn, dash churn or plunger churn: a dasher going up and down in a barrel of cream, fat globules breaking and clumping into butter, buttermilk, dairymaid, cat waiting"
ORIGIN = {
    "maker": "my great gran, and she said that it was mostly her arms",
    "today": "it has just gone heavy",
    "needs": "one more song",
}
MAID, BARREL, BUTTER = W.TEAMS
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
    n = 30
    gone = lambda g: abs((g + math.pi / 2 + 0.10 + math.pi) % math.tau - math.pi) < 0.80
    for m in range(23):                                                      # the barrel, with a piece left out so that you can look
        u = m / 22
        y = -640 + 1130 * u
        r = 690 - 130 * u + 40 * math.sin(math.pi * u)
        for i in range(n):
            g = math.tau * (i + 0.5) / n
            if gone(g):
                continue
            o = P(math.cos(g), 0, math.sin(g))
            hoop = m in (3, 11, 19)
            fill(w, o * (r + 14 * hoop) + UP * y, o, UP, (math.tau * r / n * 0.92, 36 if hoop else 17, 47), W.BLUE if hoop else BARREL, "barrel", 424, 1168)
        for e in (-1, 1):
            g = -math.pi / 2 - 0.10 + 0.83 * e
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, o * r + UP * y, P(-o[2], 0, o[0]), UP, (66, 20, 47), W.BLUE, "cut", 424, 1168)
    for k in range(2):                                                       # the bottom, and the lid
        for m in range(9):
            r = 90 + 66 * m
            if k and r > 560:
                continue
            c = round(math.tau * r / 70)
            for i in range(c):
                g = math.tau * i / c
                o = P(math.cos(g), 0, math.sin(g))
                fill(w, o * r + UP * (-662 if k == 0 else 520), UP, o, (math.tau * r / c * 0.9, 16, 60), BARREL if m % 3 else W.BLUE, "bottom" if k == 0 else "lid", 424, 1168)
    for i in range(12):                                                      # up and down. Up and down
        for q in range(4):
            g = math.pi / 2 * q
            o = P(math.cos(g), 0, math.sin(g))
            y = 446 + 56 * i
            fill(w, UP * y + o * 32, o, UP, (56, 16, 52), BUTTER if i % 3 else W.BLUE, "stick", 424, 1172)
    for q in range(4):
        g = math.pi / 2 * q + 0.5
        o = P(math.cos(g), 0, math.sin(g))
        for i in range(9):
            for e in (-1, 1):
                fill(w, o * (90 + 50 * i) + UP * (-452 - 0 * i) + P(-o[2], 0, o[0]) * 30 * e, UP, o, (54, 36, 46), BARREL if i == 8 else BUTTER, "cross", 424, 1168)
    for k in range(150):                                                     # some yellow bits, and they are all holding on to each other
        u = (k * 0.7549) % 1
        q = W.fibonacci(150)[k]
        r = 492 + 80 * u ** 2
        if gone(math.atan2(q[2], q[0])) and abs(q[1]) < 0.45 and u > 0.25:
            continue
        s = 34 + 22 * ((k * 0.5698) % 1)
        for p in W.fibonacci(6):
            fill(w, q * r * P(1, 0.97, 1) + p * s * 0.7, p, W.tangent_pair(p)[0], (s, 16, s), BUTTER, "butter", 424, 1168)
    for m in range(5):                                                       # and all the rest of it is going round
        for i in range(44):
            g = math.tau * i / 44 + 0.3 * m
            if gone(g) or (i // 4 + m) % 3 == 0:
                continue
            r = 610 - 14 * m
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, o * r + UP * (-330 + 130 * m + 34 * math.sin(3 * g + m)), o, P(-o[2], 0.3 * math.cos(3 * g + m), o[0]), (30, 15, math.tau * r / 44 * 0.9), W.BLUE, "milk", 424, 1168)
    for e in (-1, 1):                                                        # both of her arms, and they hurt
        hand = P(0, 800 + 74 * e, 0)
        for i in range(4):
            fill(w, hand + P(-54 * e, 24 - 26 * i + 20, -40 + 6 * i), P(-e, 0, -0.4), P(0.3, 0, 1), (23, 32, 82), W.BLUE, "hands", 424, 1172)
        tube(w, [hand + P(70 * e, 0, 30), P(330 * e, 760 + 40 * e, 60), P(620 * e, 690, 120), P(740 * e, 560, 420)], [44, 62, 88, 110], MAID, "arms", 12, 44, lambda u, g: W.BLUE if u < 1.0 else MAID)
    G = -880.0
    for i in range(-10, 11):
        for j in range(-10, 11):
            fill(w, P(58 * i, G - 14, 58 * j), UP, X, (53, 14, 53), MAID, "stone floor", 600, 1172)
    beast(w, P(-360, G + 8, -470), UP, P(0.6, 0, 1), MAID, 1.7, 48, (30, 66), 46, 20, ((-22, 44), (-14, 96)), trim=BUTTER, part="wet cat", head_turn=-0.4)
    for m in range(5):                                                       # and that one is for what is left over
        r = 96 + 9 * m
        ring(w, P(420, G + 20 + 38 * m, -470), UP, r, 16, (16, 36), W.BLUE if m == 3 else BUTTER, "pail", 0.2)
    for i in range(9):
        g = math.pi * i / 8
        fill(w, P(420 + 136 * math.cos(g), G + 200 + 120 * math.sin(g), -470), P(math.cos(g), math.sin(g), 0), P(-math.sin(g), math.cos(g), 0), (15, 13, 48), BARREL, "pail", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "stick", "cross", "hands", "arms", "butter", "wet cat", "pail", "cut", "barrel", "milk", "lid", "bottom", "stone floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 160, -1060], [0, 20, 0], 112),
    "arms": eye([640, 860, -330], [0, 420, 0], 104),
    "cat": eye([-120, -660, -920], [-60, -330, 0], 104),
    "side": eye([-1060, 40, -330], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Saucers", "membrane": "Shallibemother", "cytoplasm": ("Milking", "even"), "sky": "Justcameinformilk"}
FLORA = [
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kangaroo", "Space", 2), ("Lion", "Mass", 2), ("Heloderma", "Time", 4), ("Caprella", "Charge", 4), ("Zebra", "Space", 2))]
HIVES = []
