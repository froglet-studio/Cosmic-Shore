"""It is a violin, only you wind it up.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youwinditup"
SEED = 2993
NAME = "It Has Got a Fly in It and It Is Meant To"
DESCRIPTION = "It has got a handle on the end, and you turn it round, and it goes round and round in there, and it is a wheel. And the wheel is the bow. It never gets to the end, so it never stops. It is just one long note, like a bee in a jar. And there is a little box on the front with keys on, and you push them in, and they poke the strings. That is the tune. And underneath there is always the same note, all the way through, whatever you do. And there is one string that has got a loose bit on it, and it is called the dog. If you give the handle a little jerk then the dog barks. So you do the tune with one hand, and you do the dog with the other one. It was in church to begin with, and it needed two monks. And then everybody had one, and the king had one, and then it was only for people who were asking for money. It is the same one. It did not do anything."
SUBJECT = "Hurdy-gurdy: a crank turned rosined wheel rubbing the strings like an endless bow, keybox with tangents, drone strings, buzzing bridge called the dog, organistrum, vielle a roue"
ORIGIN = {
    "maker": "two monks, one for the handle and one for the tune",
    "today": "the dog is barking, and it is meant to",
    "needs": "a wheel that never gets to the end",
}
KEYS, SIDE, WOOD = W.TEAMS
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

N = W.unit(np.array([0.0, 0.62, -0.78]))                                     # it is on his knee, and it is tipped so that you can see
V = np.cross(N, X)


def half(x):
    """How wide it is: round at the handle end, and thin where the keys are."""
    u = (x + 900) / 1500
    if u < 0 or u > 1:
        return 0.0
    return 610 * math.sin(math.pi * min(1.0, u * 1.05 + 0.02) ** 0.72) ** 0.62


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    at = lambda x, v, n=0.0: X * x + V * v + N * n
    for m in range(3):                                                       # the wheel is the bow
        ring(w, X * (46 * (m - 1)), X, 452, 48, (24, 42), W.BLUE if m != 1 else SIDE, "wheel")
    for i in range(-21, 15):                                                 # it is a violin, only you wind it up
        x = 44.0 * i
        h = half(x)
        for j in range(-14, 15):
            v = 44.0 * j
            if abs(v) > h - 24:
                continue
            hole = any(abs(math.hypot(x + 560, v - e * 330) - 84) < 24 for e in (-1, 1))
            dark = any(math.hypot(x + 560, v - e * 330) < 60 for e in (-1, 1))
            if dark or (abs(x) < 118 and abs(v) < 470):
                continue
            fill(w, at(x, v, -10), N, X, (40, 18, 40), W.BLUE if hole else WOOD, "front of it", 424, 1168)
    pts = []
    for e in (-1, 1):
        for k in range(120):
            x = -895 + 1490 * k / 119
            pts.append((x, e * half(x)))
        for m in range(4):                                                   # and down the sides it is stripes, like a mint
            prev = None
            acc = 0.0
            for (x0, v0), (x1, v1) in zip(pts[-120:], pts[-119:]):
                acc += math.hypot(x1 - x0, v1 - v0)
                if acc >= 50:
                    acc = 0.0
                    d = X * (x1 - x0) + V * (v1 - v0)
                    stripe = int((x1 + 900) / 70) % 2
                    fill(w, at(x1, v1, -44 - 50.0 * m), np.cross(d, N) * e, N, (45, 18, 45), W.BLUE if m == 0 else (SIDE if stripe else KEYS), "sides", 424, 1168)
    for i in range(12):                                                      # the little box, with the keys on
        x = 480 + 42.0 * i
        for v in (-92, 92):
            fill(w, at(x, v, 62), V * (1 if v > 0 else -1), X, (92, 20, 39), KEYS, "key box", 424, 1168)
        for j in (-1, 1):
            fill(w, at(x, 46 * j, 122), N, X, (84, 18, 39), KEYS if i % 3 else W.BLUE, "key box", 424, 1168)
        long = 74 + 40 * (i % 3 == 1)
        for j in range(3):
            if j * 40 < long:
                fill(w, at(x, -124 - 40.0 * j, 44), N, V, (28, 26, 37), WOOD if i % 3 == 1 else W.BLUE, "keys", 424, 1168)
    tube(w, [at(980, 0, 20), at(1050, 0, 0), at(1090, 0, -70)], [84, 64, 46], SIDE, "head", 9, 40)
    for i in range(4):
        for e in (-1, 1):
            fill(w, at(985 + 0 * i, e * (118 + 34 * (i // 2)), 60 - 74 * (i % 2)), N, V, (24, 24, 32), W.BLUE if i < 2 else KEYS, "pegs", 424, 1172)
    for k, v in enumerate((-70, -24, 24, 70, 250, -250)):                    # there is always the same note, underneath
        lift = 500 if abs(v) < 100 else 418
        prev = None
        for i in range(48):
            x = -760 + 1230 * i / 47
            n = 40 + (lift - 40) * math.exp(-(x / 330.0) ** 2) if True else 0
            q = at(x, v, n)
            if prev is not None:
                d = q - prev
                fill(w, (q + prev) / 2, np.cross(d, V), d, (13, 13, np.linalg.norm(d) * 0.9), (KEYS if abs(v) < 100 else SIDE) if k % 2 else W.BLUE, "strings", 424, 1168)
            prev = q
    for i in range(7):                                                       # the bridge
        fill(w, at(-430, -120 + 40.0 * i, 60 + 40 * math.sin(math.pi * i / 6)), X, N, (36, 22, 92), SIDE, "bridge", 424, 1168)
    beast(w, at(-620, 40, 8), N, X, SIDE, 1.45, 46, (40, 52), 34, 34, ((-26, 34), (-30, 74)), trim=KEYS, part="the dog", head_turn=0.5)
    H = at(-930, 0, -90)                                                     # and that is the handle
    tube(w, [H, H - X * 60, H - X * 70 + V * 130, H - X * 70 + V * 250], [40, 38, 34, 34], KEYS, "handle", 8, 38, lambda u, g: W.BLUE if u < 0.6 else KEYS)
    for q in W.fibonacci(40):
        fill(w, H - X * 76 + V * 300 + q * 74, q, W.tangent_pair(q)[0], (36, 16, 36), WOOD, "handle", 424, 1172)
    for k, (x, z, f) in enumerate(((-560, -420, 0.7), (520, -470, -0.7))):   # it needed two monks
        c = P(x, -900, z)
        man(w, c, UP, P(f, 0, 0.6), WOOD, 1.35, ((0.8, 0.8), (0.7, 0.9)), part="monks")
        for m in range(5):
            r = 92 - 9 * m
            ring(w, c + UP * (18 + 40 * m), UP, r, max(8, round(r / 6.4)), (15, 37), WOOD if m else W.BLUE, "monks")
        fill(w, c + UP * 296, UP, X, (30, 14, 30), SIDE, "monks", 424, 1172)
    G = -912.0
    for i in range(-11, 12):
        for j in range(-11, 12):
            fill(w, P(56 * i, G - 14, 56 * j), UP, X, (51, 14, 51), (SIDE if (i // 2 + j // 2) % 2 else KEYS), "church", 600, 1172)
    for k in range(5):                                                       # like a bee in a jar
        g = -1.9 + 0.55 * k
        c = P(640 * math.cos(g), 700 + 40 * math.sin(2 * k), 640 * math.sin(g))
        for i in range(4):
            fill(w, c + P(34 * i, 12 * math.sin(i), 0), UP, X, (44 - 6 * abs(i - 1.5), 40, 30), KEYS if i % 2 else WOOD, "bees", 440, 1168)
        for e in (-1, 1):
            fill(w, c + P(40, 34, 44 * e), P(0, 1, 0.4 * e), Z, (32, 9, 52), W.BLUE, "bees", 440, 1168)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the dog", "strings", "wheel", "keys", "key box", "pegs", "bees", "handle", "bridge", "head", "monks", "limb", "front of it", "sides", "church")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 330, -1090], [0, -40, 0], 118),
    "dog": eye([-560, 620, -780], [-420, -40, 0], 100),
    "keys": eye([860, 240, -720], [260, 0, 0], 100),
    "under": eye([-330, -560, -940], [60, -80, 0], 112),
}
PARTS = {"nucleus": "Yourmove", "membrane": "Orchestra", "cytoplasm": ("Recital", "even"), "sky": "Nave"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 3), ("Moth", "Space", 3), ("Beetle", "Time", 3))]
HIVES = []
