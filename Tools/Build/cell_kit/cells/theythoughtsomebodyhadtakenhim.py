"""It is a house and they have locked it and he is still in there.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theythoughtsomebodyhadtakenhim"
SEED = 3453
NAME = "He Went and Tried the Handle and Then He Had a Sit Down"
DESCRIPTION = "It was the best garden for miles, it was in the encyclopaedia. And it was all cherry trees, and they were all white. And they had not got any money. And a man said, it is quite easy, you chop the trees down and you put some little houses up, and people will come for their holidays. And they said, oh, do not talk about that. And they had a party. And the band had come, and they could not pay the band. And it was the day that it was being sold. And the man came in, and he had been to the sale, and he had bought it himself. And he used to go barefoot in that kitchen when he was little. And he was so happy, and he was knocking things over. And everybody cried a bit. And then they were all looking for their galoshes. And there was a bookcase, and it was a hundred years old, and somebody said goodbye to it. And they all went off to the train. And they locked the door, and they closed the shutters. And there was an old man who had always been there, he was eighty-seven. And they thought that somebody had taken him to the hospital. And he came in, in his slippers. And you could hear them in the garden, and they had already started on the trees."
SUBJECT = "The Cherry Orchard by Anton Chekhov, 1904: Madame Ranevskaya, her brother Gaev who talks to the bookcase, Lopakhin buys the estate at auction, Firs the old servant is forgotten in the locked house, the sound of the axe."
ORIGIN = {
    "maker": "three lots of children, and nobody has ever thrown anything away",
    "today": "the carriage has gone, and there is a noise in the garden",
    "needs": "a drink of water, when you have got a minute",
}
HOUSE, TREE, AXE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None, th=16):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, th, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    def rows(c, R, s, th, part, col, keep=lambda q: True, ax=UP, sx=X):         # a ball or an egg, laid in rows like bricks
        R = np.array(R, float); sz = np.cross(sx, ax); n = max(4, round(math.pi * R.mean() / s))
        for m in range(n):
            ph = math.pi * (m + 0.5) / n; k = max(4, round(math.tau * R.mean() * math.sin(ph) / s))
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; l = np.array([math.sin(ph) * math.sin(a), math.cos(ph), -math.sin(ph) * math.cos(a)])
                if not keep(l): continue
                g = lambda v: sx * v[0] + ax * v[1] + sz * v[2]
                e = np.array([math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)]) * R; fill(w, c + g(l * R), W.unit(g(l / R)), W.unit(g(e)), (math.tau * R.mean() * math.sin(ph) / k * 0.95, th, math.pi * np.linalg.norm(e) / n * 0.96), col(l, m, i), part, 446, 1130)
    for i in range(-9, 10):                                                   # they locked the door
        for j in range(-11, 9):
            p = P(i * 84, j * 82 + 20, 330 if abs(i) < 6 and abs(j) < 6 else 200)
            ar = abs(p[0]) < 470 and p[1] < 60 + math.sqrt(max(0, 470 ** 2 - p[0] ** 2)) * 0.92
            if ar or not 452 < np.linalg.norm(p) < 1085: continue
            wn = (abs(i) == 7) and j in (-6, -5, -2, -1, 3, 4)
            fill(w, p, -Z, X, (81, 14, 79), W.BLUE if j in (7,) or (wn and j % 2) else AXE if wn else HOUSE, "they closed the shutters", 446, 1130)
    for i in range(33): a = math.pi * i / 32; fill(w, P(math.cos(a) * 500, 50 + math.sin(a) * 462, 60), -Z, P(-math.sin(a), math.cos(a), 0), (74, 80, 50), W.BLUE if i % 3 == 0 else HOUSE, "they locked the door", 446, 1130); fill(w, P(math.cos(a) * 500, 50 + math.sin(a) * 462, -60), -Z, P(-math.sin(a), math.cos(a), 0), (60, 30, 50), AXE if i % 3 else W.BLUE, "they locked the door", 446, 1130)
    for g in (-1, 1):
        for h in range(11): fill(w, P(g * 500, 20 - 80 * h, 30), -Z, UP, (74, 90, 76), W.BLUE if h % 4 == 0 else HOUSE, "they locked the door", 446, 1130) if np.linalg.norm(P(g * 500, 20 - 80 * h, 30)) < 1085 else None
        dr = W.unit(P(g * 0.55, 0, -0.84)); hg = P(g * 500, 0, -60)          # two doors, nearly shut
        for u in range(4): [fill(w, hg + dr * (44 + 80 * u) + UP * (330 - 80 * h), np.cross(dr, UP), UP, (74, 24, 76 if h % 3 else 60), W.BLUE if h % 3 == 0 and u in (1, 2) else TREE if (u in (0, 3)) else HOUSE, "he went and tried the handle", 446, 1130) for h in range(14) if np.linalg.norm(hg + dr * (44 + 80 * u) + UP * (330 - 80 * h)) < 1085]
    for g in (-1, 1):                                                         # and they were all white
        b = P(g * 830, -900, -200); tk = [b, b + P(-g * 20, 260, -20), b + P(-g * 10, 520, -40), b + P(-g * 80, 800, -60), b + P(-g * 230, 1080, -80)]; tube(w, tk, [96, 74, 62, 54, 38], TREE, "it was all cherry trees", 10, 60, lambda t, k: W.BLUE if k % 5 == 4 else TREE, 17); tube(w, [tk[2], tk[2] + P(-g * 130, 200, -120), tk[2] + P(-g * 250, 330, -190)], [42, 32, 20], TREE, "it was all cherry trees", 8, 52)
        for n in range(17): q = n * W.GOLDEN; c = P(-g * 0 + g * (600 - 230 * (n % 5) / 4 + 90 * math.cos(q)), 560 + 330 * ((n * 0.7549) % 1) - 60 * (n % 5), -160 + 200 * math.sin(q)); (ball(c, (92, 60, 92), W.BLUE if n % 3 else TREE, "and they were all white", 38, 12, lambda q_: HOUSE if (int(q_[0] * 7) + int(q_[2] * 7)) % 5 == 0 else W.BLUE)) if 500 < np.linalg.norm(c) < 1000 else None
    fs = P(-150, -790, -560); [fill(w, P(-330 + 80 * x, -890 + 60 * s_, -640 + 76 * s_), UP, X, (74, 56, 78), W.BLUE if (x + s_) % 4 == 0 else HOUSE, "he had a sit down", 446, 1130) for x in range(9) for s_ in range(3) if np.linalg.norm(P(-330 + 80 * x, -890 + 60 * s_, -640 + 76 * s_)) > 470]; sit(w, fs + UP * 40, W.unit(P(0.2, 0, -1)), HOUSE, 2.2, ((0.6, 0.3), (0.6, 0.3)), "he had always been there"); hh = fs + UP * 310; [fill(w, hh + P(0, -40 - 34 * m, -56), -Z, UP, (56 - 14 * m, 12, 34), W.BLUE, "he had always been there", 446, 1130) for m in range(3)]; rod(fs + P(150, -40, -60), fs + P(110, 200, -40), 14, AXE, "he had always been there", 44)
    tr = P(330, -900, -470); tube(w, [tr + P(-150, -10, -100), tr + P(40, 0, -60), tr + P(260, 20, 0), tr + P(420, 60, 80)], [62, 56, 48, 40], TREE, "they had already started on the trees", 11, 56, lambda t, k: W.BLUE if k == 0 else TREE); [fill(w, tr + P(-184, -10, -112) + P(0, math.cos(q), math.sin(q)) * 30, P(-1, 0, -0.5), P(0, -math.sin(q), math.cos(q)), (30, 13, 26), W.BLUE, "they had already started on the trees", 446, 1130) for q in [math.tau * z / 6 for z in range(6)]]
    lm = P(560, -880, -330); man(w, lm, UP, W.unit(P(-1, 0, -0.3)), AXE, 2.1, ((1.0, 2.4), (1.0, 2.2)), 0.7, hat=W.BLUE, part="and he had bought it himself"); ah = lm + P(-90, 440, -40); rod(lm + P(-40, 400, -30), ah + P(-190, 90, -10), 18, HOUSE, "and he had bought it himself", 44); [fill(w, ah + P(-200 - 34 * m, 100 + (30 + 14 * m) * v * 0.5, -10), P(0, 0, -1), UP, (33, 22, (30 + 14 * m) * 0.95), W.BLUE if m == 2 else AXE, "and he had bought it himself", 446, 1130) for m in range(3) for v in (-1, 1)]
    for n in range(4): sc = P(-640 - 60 * (n % 2), -910 + 82 * n, -330 + 10 * n); [fill(w, sc + P(46 * x, 0, 40 * z), UP, X, (44, 70, 78), W.BLUE if x == 0 and z > 0 else AXE if n % 2 else HOUSE, "they were all looking for their galoshes", 446, 1130) for x in range(-1, 2) for z in (-1, 1)]
    for n in range(60): a = n * W.GOLDEN; r = 300 + 720 * math.sqrt((n * 0.618) % 1); p = P(math.cos(a) * r, -925, math.sin(a) * r); fill(w, p, UP + P(0.3 * math.sin(n), 0, 0.3 * math.cos(n)), P(math.cos(n), 0, math.sin(n)), (30, 8, 36), W.BLUE, "and they were all white", 446, 1130) if np.linalg.norm(p) < 1085 else None
    for x in range(-12, 13): [fill(w, P(x * 88, -965, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else TREE if (x + z) % 2 else AXE, "it was the best garden for miles", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -965, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had always been there", "he had a sit down", "and he had bought it himself", "they had already started on the trees", "they were all looking for their galoshes", "he went and tried the handle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "firs": eye([-200, -440, -1660], [-40, -520, 0], 62),
    "axe": eye([840, -260, -1400], [200, -240, 0], 76),
    "trees": eye([-960, 520, -1060], [0, 120, 0], 84),
}
PARTS = {"nucleus": "Lamp", "membrane": "Canopy", "cytoplasm": ("Petal", "even"), "sky": "Woodland"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Grasshopper", "Time", 4), ("Squirrel", "Mass", 3), ("Wasp", "Charge", 4), ("Cicada", "Charge", 4), ("Panorpa", "Space", 4))]
HIVES = []
