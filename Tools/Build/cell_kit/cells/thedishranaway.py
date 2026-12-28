"""It is a cow and she has gone right over it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thedishranaway"
SEED = 3048
NAME = "Nobody Asked the Cow"
DESCRIPTION = "It is the moon, and there is a cow going over it. She has got all four of her legs out. And she is not surprised at all, she is only chewing. And there is a cat, and he has got a fiddle, and it was him who started it. He played it faster. And there is a little dog, and he is laughing so much that he has had to sit down. And I asked my dad how high it is, and he said, it is a quarter of a million miles. And you would have to go at seven miles in one second. And I said, she had a run up. And he said, but there is not any air. And I said, she was holding her breath. And do you know what? If you were standing on the moon, and you were a cow, you could jump over a house. You could! Because it does not hold on to you so hard. It is only getting there. And they did send some people, and they went round the back of it, and it is the same thing as a jump. It is just a jump where you miss. And the dish has gone off with the spoon. That is them, down there, they have got a little suitcase. Everybody was looking at the cow. That is why they did it then."
SUBJECT = "hey diddle diddle, the cow jumping over the moon, cat and fiddle, dish and spoon, escape velocity"
ORIGIN = {
    "maker": "a cat, with a fiddle, who played it faster",
    "today": "she is over it, and she is chewing",
    "needs": "to come down somewhere soft",
}
COW, HILL, FIDDLE = W.TEAMS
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
    R = 446.0                                                                # it is the moon. The new bit of it is all lit up
    lit = W.unit(P(-0.75, -0.25, -0.55))
    for k, q in enumerate(W.fibonacci(620)):
        d = q @ lit
        if d < 0.30:
            continue
        crater = min(np.linalg.norm(q - W.unit(c)) - s for c, s in ((P(-0.8, 0.2, -0.5), 0.17), (P(-0.6, -0.65, -0.45), 0.15), (P(-0.9, -0.35, 0.2), 0.14), (P(-0.35, -0.2, -0.9), 0.12)))
        if crater < 0:
            continue
        fill(w, q * R, q, W.tangent_pair(q)[0], (52, 20 if crater > 0.05 else 46, 52), W.BLUE if crater < 0.05 else FIDDLE, "the moon", 420, 1172)
    c = P(-90, 440, 0)                                                        # there is a cow going over it
    A = W.unit(P(0.95, 0.20, -0.18))
    U = W.unit(P(-0.20, 0.95, 0) - A * (P(-0.20, 0.95, 0) @ A))
    S = np.cross(U, A)
    h = lambda a, b, e=0.0: c + A * a + U * b + S * e
    patch = lambda u, g: W.BLUE if math.sin(2.3 * g + 3.1 * u) + math.sin(3.1 * u - 1.7 * g + 1) > 0.75 else COW
    tube(w, [h(-330, 170), h(-180, 190), h(40, 180), h(230, 200), h(330, 220)], [120, 158, 172, 158, 116], COW, "a cow", 19, 42, patch)
    for q in W.fibonacci(26):
        for a0, r in ((-345, 112), (345, 108)):
            if q @ A * np.sign(a0) > 0.1:
                fill(w, h(a0, 172 if a0 < 0 else 222) + q * r, q, W.tangent_pair(q)[0], (52, 16, 52), COW, "a cow", 424, 1172)
    tube(w, [h(350, 260), h(440, 330), h(520, 345)], [92, 80, 84], COW, "a cow", 13, 38)
    tube(w, [h(520, 350), h(610, 310), h(690, 262)], [86, 72, 62], COW, "her face", 13, 34, lambda u, g: W.BLUE if u > 1.2 else COW)
    for e in (-1, 1):
        fill(w, h(560, 390, 74 * e), S * e, U, (26, 16, 26), FIDDLE, "her face", 424, 1172)
        fill(w, h(694, 262, 24 * e), A, U, (18, 40, 22), HILL, "her face", 424, 1172)
        for i in range(4):
            fill(w, h(470 - 10 * i, 420 + 26 * i, (48 + 24 * i - 5 * i * i) * e), A, U + S * e * (0.8 - 0.4 * i), (24 - 4 * i, 22 - 3 * i, 32), W.BLUE, "her horns", 424, 1172)
            fill(w, h(455, 372 - 5 * i, (84 + 24 * i) * e), U, S * e, (44 - 8 * i, 13, 23), COW, "her horns", 424, 1172)
        # she has got all four of her legs out
        tube(w, [h(290, 130, 80 * e), h(470, 40 + 20 * e, 86 * e), h(640, 20 + 40 * e, 86 * e)], [66, 46, 38], COW, "her legs", 9, 36, lambda u, g: W.BLUE if u > 1.75 else COW)
        tube(w, [h(-300, 120, 80 * e), h(-470, 10 + 20 * e, 86 * e), h(-640, -70 + 30 * e, 86 * e)], [78, 50, 38], COW, "her legs", 9, 36, lambda u, g: W.BLUE if u > 1.75 else COW)
    for i in range(16):
        u = i / 15
        fill(w, h(-440 - 270 * u, 250 + 170 * math.sin(2.6 * u)), S, -A + U * math.cos(2.6 * u), (22 if i < 13 else 46, 22, 21), W.BLUE if i > 12 else COW, "her tail", 424, 1172)
    for q in W.fibonacci(16):
        if q @ U < 0.2:
            fill(w, h(-190, 34) + q * 52, q, W.tangent_pair(q)[0], (30, 13, 30), HILL, "her udder", 424, 1172)
    for i in range(3):
        ring(w, h(405, 288) + A * (12 * i), W.unit(A + U * 0.5), 96, 15, (13, 11), FIDDLE if i == 1 else W.BLUE, "her bell")
    hill = lambda x, z: -700 + 90 * math.exp(-((x + 480) ** 2 + (z + 300) ** 2) / 90000) + 110 * math.exp(-((x - 500) ** 2 + (z + 100) ** 2) / 110000) - 0.00022 * (x * x + z * z)
    for i in range(-16, 17):
        for j in range(-16, 17):
            x, z = 56 * i, 56 * j
            if math.hypot(x, z) > 900:
                continue
            y = hill(x, z)
            nx, nz = (hill(x + 5, z) - hill(x - 5, z)) / 10, (hill(x, z + 5) - hill(x, z - 5)) / 10
            fill(w, P(x, y, z), P(-nx, 1, -nz), X, (53, 13, 53), W.BLUE if (i * 7 + j * 3) % 13 == 0 else HILL, "a hill", 424, 1172)
    cat = P(-480, hill(-480, -330) + 10, -330)                               # and there is a cat, and he has got a fiddle
    man(w, cat, UP, W.unit(P(0.5, 0.0, -0.8)), HILL, 1.5, ((0.7, 0.35), (0.8, 0.7)), 0.2, part="the cat")
    f = W.unit(P(0.5, 0, -0.8))
    s = np.cross(UP, f)
    for e in (-1, 1):
        for i in range(2):
            fill(w, cat + UP * (322 + 24 * i) + s * 25 * e, f, UP + s * 0.2 * e, (32 - 14 * i, 14, 24), HILL if i == 0 else W.BLUE, "the cat", 424, 1172)
        for m in range(3):
            fill(w, cat + UP * (264 + 9 * m) + f * 48 + s * (56 + 8 * m) * e, f, s * e + UP * 0.3 * (m - 1), (6, 7, 56), W.BLUE, "the cat", 424, 1172)
    fc = cat + UP * 205 + f * 92 + s * 20
    fa = W.unit(s * 0.8 + UP * 0.35 + f * 0.3)
    fb = W.unit(np.cross(fa, f))
    for i in range(12):
        hw = (38, 50, 52, 44, 34, 38, 44, 40, 12, 12, 12, 12)[i]
        for e in (-1, 1):
            fill(w, fc + fa * (22 * i - 120) + fb * hw / 2 * e, f, fa, (hw * 0.94, 34, 20), FIDDLE if i < 8 else W.BLUE, "a fiddle", 424, 1172)
    for i in range(9):
        fill(w, fc + f * 34 + fb * (28 * i - 112) + fa * 20, f, fb, (10, 11, 26), W.BLUE, "a fiddle", 424, 1172)
    dog = P(470, hill(470, -420) + 6, -420)                                  # and there is a little dog, and he is laughing
    beast(w, dog, W.unit(UP - X * 0.35), X * -1, FIDDLE, 1.25, legs=44, neck=(14, 54), ears=40, nose=34, tail=((-30, 40), (-36, 84)), part="the little dog", head_turn=0.4)
    for e, x0 in ((0, 0), (1, 150)):                                         # and the dish has gone off with the spoon
        c0 = P(560 + x0, hill(560 + x0, 330) + 90, 330 - 60 * e)
        if e == 0:
            for r in (22, 62, 102):
                m = max(5, round(math.tau * r / 40))
                for i in range(m):
                    g = math.tau * i / m
                    v = P(math.cos(g), math.sin(g), 0)
                    fill(w, c0 + UP * 90 + v * r, Z, v, (math.tau * r / m * 0.9, 16, 36), W.BLUE if r == 102 else FIDDLE, "the dish", 424, 1172)
        else:
            for i in range(9):
                wd = 26 if i < 5 else 30 + 58 * math.sin(math.pi * (i - 4) / 5)
                fill(w, c0 + UP * (30 + 32 * i), Z, UP, (wd, 17, 30), W.BLUE, "the spoon", 424, 1172)
        for k in (-1, 1):
            for i in range(3):
                fill(w, c0 + P(20 * k + 10 * k * i, -16 - 26 * i, 0), Z, P(0.4 * k, -1, 0), (11, 11, 25), HILL, "the dish", 424, 1172)
    for i in range(3):
        fill(w, P(810, hill(790, 270) + 66 + 24 * i, 262), Z, X, (22, 34, 76), COW if i != 1 else W.BLUE, "a little suitcase", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "her face", "her horns", "her bell", "her legs", "her udder", "her tail", "a cow", "a fiddle", "the cat", "the little dog", "limb", "the dish", "the spoon", "a little suitcase", "the moon", "a hill")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 120, -1165], [0, 60, 0], 120),
    "her": eye([420, 900, -760], [120, 640, 0], 96),
    "cat": eye([-330, -420, -1010], [-420, -480, -300], 88),
    "ran": eye([300, -260, 1040], [500, -500, 300], 96),
}
PARTS = {"nucleus": "Itsaysitonthemenu", "membrane": "Hewashesyoudry", "cytoplasm": ("Redrag", "even"), "sky": "Cowherd"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("StagBeetle", "Space", 4), ("Equus", "Mass", 2), ("Grasshopper", "Time", 3), ("Dynastes", "Charge", 4), ("Helix", "Space", 4))]
HIVES = []
