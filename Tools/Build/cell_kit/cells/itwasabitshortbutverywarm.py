"""It is a stove and it has got a play in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasabitshortbutverywarm"
SEED = 3308
NAME = "The First Act Did Not Last Very Long"
DESCRIPTION = "There are four of them and they live right up in the roof, and there is a poet and a painter and a man who plays tunes and one who thinks. And it is Christmas Eve and there is ice in the jug. And they were going to burn a chair. And then the poet said, no, burn my play. So they put the first bit in, and they all sat round, and they clapped. And then it was the second bit. And they said that it was very good but it did not last. And the man came for the rent, and they gave him some wine and he forgot. And they all went to the cafe and the poet said, I have got to finish something. And somebody knocked, and it was the girl from downstairs, and her candle had gone out. And then she dropped her key. And then his candle went out too, and he had blown on it. And they were both on the floor in the dark feeling about. And he found it and he put it in his pocket and he did not say. And then he found her hand. And he said, it is freezing, let me warm it up. And she makes flowers, only they do not smell of anything. And she had a cough. And when she came back she had got no gloves, and one of them sold her earrings for a muff, and the one who thinks sold his coat. He said goodbye to it. He sang to it. And her hands got warm. And they were all being so quiet."
SUBJECT = "La Boheme by Puccini: four poor friends in a Paris garret burn the poet's play in the iron stove to keep warm, Mimi's candle, the lost key, the cold little hand, the muff and the philosopher's old coat"
ORIGIN = {
    "maker": "an ironmonger, for a cold room",
    "today": "it is the end of act one",
    "needs": "act two",
}
ROOF, STOVE, FLAME = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along and which plate round."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


def sit(w, c, f, dom, k, arms, part, face=True):
    """Somebody sitting down, legs over the edge. c is the seat."""
    f = W.unit(np.array(f, float))
    s = np.cross(UP, f)
    w.part = part
    T.limb(w, [c + UP * 12 * k, c + UP * 46 * k, c + UP * 84 * k], 27 * k, dom, 20 * k)
    for j, e in enumerate((-1, 1)):
        T.limb(w, [c + s * 15 * k * e + UP * 12 * k, c + (s * 17 * e + f * 58) * k + UP * 12 * k, c + (s * 18 * e + f * 66) * k - UP * 52 * k], 13 * k, dom, 19 * k)
        x, y = arms[j]
        T.limb(w, [c + (s * 30 * e + UP * 78) * k, c + (s * 44 * e + f * 26 * x + UP * (62 + 34 * y)) * k, c + (s * 44 * e + f * 66 * x + UP * (76 + 66 * y)) * k], 10 * k, dom, 18 * k)
    hd = c + UP * 124 * k + f * 3 * k
    for q in W.fibonacci(34):
        w.plate(hd + q * 29 * k, q, W.tangent_pair(q)[0], (17 * k, 11, 17 * k), W.BLUE if q @ f > 0.2 else dom)
    for e in (-1, 1):
        w.plate(hd + (f * 31 + s * 11 * e + UP * 5) * k + f * 6, f, s, (9 * k, 11, 9 * k), dom)
    return hd


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)

    def ball(c, R, dom, part, s=42, th=13, col=None, keep=None):
        R = np.array(R if hasattr(R, "__len__") else (R, R, R), float)
        for q in W.fibonacci(max(8, int(12.6 * (R.mean() / s) ** 2))):
            if keep is None or keep(q):
                fill(w, c + q * R, q / R, W.tangent_pair(W.unit(q / R))[0], (s * 0.94, th, s * 0.94), col(q) if col else dom, part, 446, 1130)

    def rod(a, b, size, dom, part, step=44, band=0):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        k = max(1, round(L / step))
        n = Z if abs(d[2]) < 0.8 else UP
        for i in range(k):
            fill(w, a + d * L * (i + 0.5) / k, n, d, (size, size, L / k * 0.92), W.BLUE if band and i % band == band - 1 else dom, part, 446, 1130)

    def disc(c, n, R, dom, part, s=46, th=11, col=None):
        n = W.unit(np.array(n, float))
        a, b = W.tangent_pair(n)
        m = max(1, round(R / s))
        for h in range(m + 1):
            rr = R * h / m
            k = max(1, round(math.tau * rr / s))
            for i in range(k):
                v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
                fill(w, c + v * rr, n, np.cross(n, v) if h else a, (s * 0.92, th, math.tau * rr / k * 0.92 if h else s), col(h / m) if col else dom, part, 446, 1130)
    for h in range(17):                                                       # they put the first bit in
        y = -560 + 68 * h; t = h / 16; R = 520 + 46 * math.sin(math.pi * t); k = round(math.tau * R / 80)
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; v = P(math.cos(a), 0, math.sin(a)); p = v * R + UP * y; da = abs((a + math.pi / 2 + math.pi) % math.tau - math.pi)
            if da < 0.86 and abs(y) < 390: continue
            if np.linalg.norm(p) < 452: continue
            fill(w, p, v, UP, (math.tau * R / k * 0.93, 18 if h in (0, 3, 13, 16) else 13, 63), W.BLUE if h in (3, 13) and i % 2 else STOVE, "it is a stove", 446, 1130)
    for i in range(30):                                                       # it has got a door on it
        a = math.tau * i / 30; q = P(math.cos(a) * 430, math.sin(a) * 430, 0); fill(w, P(q[0], q[1], -470), -Z, P(-math.sin(a), math.cos(a), 0), (52, 24, 84), W.BLUE if i % 5 == 0 else STOVE, "it is a stove", 446, 1130)
    dx = W.unit(P(0.62, 0, -0.78)); dn = np.cross(dx, UP)
    for r in range(7):
        rr = 34 + 62 * r; k = max(5, round(math.tau * rr / 72)); [fill(w, P(436, 0, -480) + dx * (410 + rr * math.cos(a)) + UP * rr * math.sin(a), dn, dx * math.cos(a) + UP * math.sin(a), (math.tau * rr / k * 0.92, 15, 57), W.BLUE if r == 3 or (r == 5 and i % 3 == 0) else STOVE, "it has got a door on it", 446, 1130) for i, a in enumerate([math.tau * j / k for j in range(k)]) if np.linalg.norm(P(436, 0, -480) + dx * (410 + rr * math.cos(a)) + UP * rr * math.sin(a)) < 1120]
    for r in range(5): rr = 540 - 74 * r; k = round(math.tau * rr / 80); [fill(w, P(math.cos(a) * rr, 596 + 26 * r, math.sin(a) * rr), UP + P(math.cos(a), 0, math.sin(a)) * 0.35, P(math.cos(a), 0, math.sin(a)), (75, 13, 72), W.BLUE if r == 1 and i % 3 == 0 else STOVE, "it is a stove", 446, 1130) for i, a in enumerate([math.tau * j / k for j in range(k)])]
    tube(w, [P(150, 700, 190), P(150, 850, 190), P(260, 930, 260), P(480, 890, 380), P(660, 800, 470)], [104, 100, 100, 98, 98], FLAME, "it has got a pipe", 11, 56, lambda t, k: W.BLUE if k % 5 == 4 else FLAME)
    for g in (-1, 1): [fill(w, P(g * 400 + 14 * g * m, -640 - 54 * m, z), X * g + UP * 0.2, UP, (74 - 8 * m, 60 - 6 * m, 50), W.BLUE if m == 3 else STOVE, "it is a stove", 446, 1130) for m in range(5) for z in (-330, 330)]
    for n in range(26):                                                       # and they clapped
        a = math.tau * n / 26; v = P(math.cos(a), math.sin(a), 0); L = 2 + (n * 5) % 3; ww = max(0.25, math.sin(a) + 0.9)
        for m in range(L): p = v * (468 + 0 * m) + P(20 * math.sin(n * 2 + m), 0, -540 - 58 * m * ww); fill(w, p, W.tangent_pair(W.unit(v))[0], W.unit(-Z + UP * 0.6 + v * 0.2), (58 - 12 * m, 46, 66), W.BLUE if m == L - 1 else FLAME, "and they all sat round and they clapped", 446, 1130)
    for n in range(26):                                                       # it was very good but it did not last
        t = n / 25; a = n * 1.9; p = P(-90 + 330 * math.sin(a) * (0.5 + t), 300 + 560 * t, -640 + 120 * math.cos(a)); 
        nn = W.unit(P(math.sin(n * 3.1), 0.5, -1)); u = W.unit(P(math.cos(n * 2.2), math.sin(n * 2.2), 0)); u = W.unit(u - nn * np.dot(u, nn)); s = np.cross(nn, u); [fill(w, p + s * 34 * q + u * 40 * r, nn, u, (32, 12, 38), FLAME if n % 3 == 0 and r == 1 else W.BLUE, "it was very good but it did not last", 446, 1130) for q in (-0.5, 0.5) for r in (-1, 0, 1) if np.linalg.norm(p) < 1060]
    for n, (x, z, dm) in enumerate(((-620, -560, ROOF), (-420, -720, FLAME), (420, -700, ROOF))): c = P(x, -820, z); c = c * min(1, 1090 / np.linalg.norm(c)); sit(w, c, W.unit(P(-x, 0, 300)), dm, 1.7, ((1.7, 0.9), (1.7, 0.6)), "and they all sat round and they clapped"); [fill(w, c + UP * (400 - 0 + 24 * m), UP, X, (70 - 20 * m, 22, 70 - 20 * m), W.BLUE if m else dm, "and they all sat round and they clapped", 446, 1130) for m in range(2) if n != 1]
    c = P(-810, -330, -260); man(w, c, UP, W.unit(P(0.85, 0, -0.5)), FLAME, 1.6, ((1.7, 0.5), (0.8, 0.2)), 0.1, hat=None, part="her candle had gone out"); cn = c + P(130, 260, -90); [fill(w, cn + UP * 26 * m, -Z, UP, (18, 18, 24), W.BLUE, "her candle had gone out", 446, 1130) for m in range(5)]; disc(cn - UP * 16, UP, 46, ROOF, "her candle had gone out", 22, 13)
    for m in range(5): fill(w, cn + UP * (140 + 34 * m) + X * 16 * math.sin(m * 1.3), -Z, UP + X * 0.5 * math.cos(m * 1.3), (13, 12, 32), W.BLUE, "her candle had gone out", 446, 1130)
    [fill(w, P(-810 + 76 * i, -350, -260 + 76 * j), UP, X, (71, 26, 71), W.BLUE if (i + j) % 3 == 0 else ROOF, "they live right up in the roof", 446, 1130) for i in range(-1, 2) for j in range(-1, 2)]
    ky = P(40, -720, -700)                                                    # and then she dropped her key
    for i in range(12): a = math.tau * i / 12; fill(w, ky + P(math.cos(a) * 58, 0, math.sin(a) * 58), UP, P(-math.sin(a), 0, math.cos(a)), (22, 20, 29), W.BLUE, "and then she dropped her key", 446, 1130)
    [fill(w, ky + P(70 + 34 * m, 0, 0), UP, X, (22, 20, 32), W.BLUE, "and then she dropped her key", 446, 1130) for m in range(5)]; [fill(w, ky + P(180 + 34 * m, 0, 26), UP, Z, (18, 20, 34), W.BLUE, "and then she dropped her key", 446, 1130) for m in range(2)]
    for g in (-1, 1):                                                         # they live right up in the roof
        for q in range(-4, 5):
            for m in range(9): p = P(g * (980 - 112 * m), -260 + 142 * m, q * 130); fill(w, p, P(g * 0.78, 0.62, 0), Z, (124 if m % 4 == 0 else 58, 24, 118 if m % 4 == 0 else 60), W.BLUE if (q + m) % 5 == 0 else ROOF, "they live right up in the roof", 446, 1130) if np.linalg.norm(p) < 1115 and (m % 4 == 0 or q % 2 == 0) and q > -3 else None
    for i in range(-10, 11):
        for j in range(-4, 5): p = P(i * 88, -850, j * 170 + 60 * (i % 2)); fill(w, p, UP, Z, (83, 24, 162), W.BLUE if (i * 3 + j) % 7 == 0 else ROOF, "they live right up in the roof", 446, 1130) if np.linalg.norm(p) < 1095 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and then she dropped her key", "her candle had gone out", "and they all sat round and they clapped", "it has got a door on it", "it was very good but it did not last", "limb", "it is a stove")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mimi": eye([-1080, 60, -860], [-420, -60, 0], 82),
    "friends": eye([240, -420, -1300], [-40, -260, 0], 82),
    "pipe": eye([820, 860, -640], [60, 380, 0], 88),
}
PARTS = {"nucleus": "Hearts", "membrane": "Rooftops", "cytoplasm": ("Snowflake", "even"), "sky": "Winterroom"}
FLORA = [
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owl", "Space", 2), ("ViolinBeetle", "Time", 4), ("Lyrebird", "Charge", 4), ("Waxwing", "Space", 3), ("Butterfly", "Time", 3))]
HIVES = []
