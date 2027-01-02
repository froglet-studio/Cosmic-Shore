"""It is a bath and it is red now and so is he.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehaddonethebathandthecoalscuttle"
SEED = 3466
NAME = "The Tin Said It Would Go on Anything So He Did the Bath"
DESCRIPTION = "He got two tins of it. It was red, and it was enamel, and he had heard that it was very good. So he did the flower pots. And they looked lovely. So he did the washstand, in the servant's bedroom, and the towel rail, and the chest of drawers. And she did not say thank you. She said that they had been all right as they were. And he did the coal scuttle. And he did the backs of the Shakespeare, because they were getting a bit worn. And then he had got some left over, so he did the bath. And his wife did not like it, and he said that it was going to look like marble. And then it was Sunday and he had got a bit of a cold coming on. So he had it as hot as he could stand it. And he lay there, and it was very nice. And he had his hand out of the water. And he looked at his hand. And it was all red, it was running down his arm, and he thought that he had burst something. And he shot out, and he was red all over, like somebody in a play. And he thought, I had better ring the bell, and then he thought, no. And it was the paint. And she laughed so much that she had to sit down."
SUBJECT = "The Diary of a Nobody by George and Weedon Grossmith, 1892: Charles Pooter of The Laurels, Brickfield Terrace, Holloway, paints everything with Pinkford's red enamel, including the bath, which comes off in hot water like Marat."
ORIGIN = {
    "maker": "him, last Tuesday, with a brush",
    "today": "it has come off on Mr Pooter",
    "needs": "a towel, and not a good one",
}
BATH, WIFE, HIM = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    R = np.array([800, 560, 560]); C = P(0, 40, 0)                             # so he did the bath
    rows(C, R, 80, 17, "so he did the bath", lambda q, m, i: W.BLUE if (m * 5 + i * 3) % 27 == 0 else BATH, lambda q: q[1] < 0.22 and not (q[2] < 0 and math.hypot(q[0] * 800, q[1] * 560 + 40) < 445) and np.linalg.norm(C + q * R) > 460)
    for i in range(52): a = math.tau * i / 52; fill(w, P(math.cos(a) * 820, 176 + 40 * max(0, -math.cos(a)) ** 2, math.sin(a) * 580), P(math.cos(a), 0.3, math.sin(a)), P(-820 * math.sin(a), 0, 580 * math.cos(a)), (56, 46, 82), W.BLUE if i % 3 == 0 else BATH, "so he did the bath", 446, 1130)
    for i in range(44): a = math.tau * i / 44; fill(w, P(math.cos(a) * 470, -10 + math.sin(a) * 456, -500 + 40 * abs(math.cos(a))), -Z, P(-math.sin(a), math.cos(a), 0), (48, 32, 60), W.BLUE if i % 2 else HIM, "so he did the bath", 446, 1130) if math.sin(a) < 0.42 else None
    for x in (-430, 430):
        for z in (-300, 300): tube(w, [P(x, -440, z), P(x * 1.25, -580, z * 1.15), P(x * 1.15, -700, z * 1.1), P(x * 1.35, -760, z * 1.25)], [64, 52, 36, 56], WIFE, "so he did the bath", 9, 46, lambda t, k: W.BLUE if t > 0.8 else WIFE)
    for n in range(34): a = n * W.GOLDEN; r = math.sqrt((n + 0.5) / 34); p = P(math.cos(a) * 640 * r + 60, 470 - 330 * r * r + 60 * ((n * 0.7549) % 1), math.sin(a) * 430 * r); ball(p, 40 + 30 * ((n * 0.5698) % 1), W.BLUE if n % 2 else (HIM, WIFE)[n % 4 // 2], "he had it as hot as he could stand it", 32, 11) if 470 < np.linalg.norm(p) < 1000 and p[0] > -330 else None
    pt = P(-600, 60, -40); f = W.unit(P(0.8, 0, -0.6)); man(w, pt, UP, f, HIM, 3.3, ((1.2, 2.2), (1.4, 1.5)), 0.1, part="he looked at his hand"); hh = pt + UP * 182 * 3.3; s_ = W.unit(np.cross(UP, f)); [ball(hh + f * 68 + UP * 16 + s_ * 28 * g, 19, W.BLUE, "he looked at his hand", 11, 11) for g in (-1, 1)]; tube(w, [hh + f * 74 - UP * 26, hh + f * 90 - UP * 28], [20, 18], BATH, "he looked at his hand", 7, 20); [fill(w, hh + f * 74 + UP * -4 + s_ * 20 * g, f, s_, (13, 12, 40), W.BLUE, "he looked at his hand", 446, 1130) for g in (-1, 1)]; [ball(P(-250 - 40 * n, 520 - 60 * n + 20 * (n % 2), -330), (11, 18, 11), BATH, "it was all red", 12, 11) for n in range(5)]
    for g in (-1, 1): tp = P(770, 250, 90 * g); tube(w, [tp, tp + UP * 110, tp + P(-60, 170, 0), tp + P(-130, 130, 0)], [26, 26, 25, 22], WIFE, "he shot out", 8, 40, lambda t, k: W.BLUE if k % 4 == 0 else WIFE); [fill(w, tp + UP * 190 + P(math.cos(q) * 40, 0, math.sin(q) * 40), UP, P(math.cos(q), 0, math.sin(q)), (18, 18, 50), W.BLUE, "he shot out", 446, 1130) for q in [math.tau * z / 4 for z in range(4)]]
    for n, (x, k) in enumerate(((-250, 1.5), (-20, 1.2))):                     # he got two tins of it
        c = P(x, -900, -560); [fill(w, c + P(math.cos(q) * 62 * k, 36 + 60 * h, math.sin(q) * 62 * k), P(math.cos(q), 0, math.sin(q)), UP, (42 * k, 14, 56), W.BLUE if h == 1 else BATH, "he got two tins of it", 446, 1130) for h in range(3) for q in [math.tau * z / 9 for z in range(9)]]; [fill(w, c + P(math.cos(q) * 66 * k + 20, 150 - 46 * m, math.sin(q) * 66 * k - 10), P(math.cos(q), 0, math.sin(q)), UP, (22, 12, 44), BATH, "he got two tins of it", 446, 1130) for q in (-1.9, -1.2) for m in range(2)]
    rod(P(-250, -760, -560), P(-170, -560, -600), 22, WIFE, "he got two tins of it"); [fill(w, P(-160 + 16 * v, -520, -604), Z, UP, (13, 30, 70), BATH, "he got two tins of it", 446, 1130) for v in (-1, 0, 1)]
    for n in range(3): c = P(-600 + 0 * n + 120 * n * 0.9, -900 + 0 * n, -420 - 40 * n) if n < 2 else P(-690, -860, -160); [fill(w, c + P(math.cos(q) * (44 + 9 * h), 34 + 52 * h, math.sin(q) * (44 + 9 * h)), P(math.cos(q), -0.2, math.sin(q)), UP, (34, 13, 48), W.BLUE if h == 2 else BATH, "he did the flower pots", 446, 1130) for h in range(3) for q in [math.tau * z / 9 for z in range(9)]]; [fill(w, c + UP * (190 + 34 * m) + P(30 * math.sin(m * 2.4), 0, 24 * math.cos(m * 2.4)), P(math.sin(m), 1, math.cos(m)), X, (44, 10, 50), HIM, "he did the flower pots", 446, 1130) for m in range(4)]
    [fill(w, P(150 + 34 * n, -838 + 5 * (n % 3), -570), X, UP, (92, 28, 118 + 10 * (n % 3)), W.BLUE if n % 4 == 3 else BATH, "he did the backs of the Shakespeare", 446, 1130) for n in range(8)]
    wf = P(560, -800, -440); sit(w, wf, W.unit(P(-0.5, 0, -0.9)), WIFE, 2.6, ((1.1, 1.2), (0.9, 1.9)), "she laughed so much that she had to sit down"); [fill(w, wf + P(math.cos(q) * 105, -30, math.sin(q) * 105), P(math.cos(q), 0.4, math.sin(q)), UP, (62, 13, 96), W.BLUE if i % 3 == 0 else WIFE, "she laughed so much that she had to sit down", 446, 1130) for i, q in enumerate([math.tau * z / 10 for z in range(10)])]; ball(wf + UP * 420, 40, WIFE, "she laughed so much that she had to sit down", 21, 12)
    for x in range(-12, 13): [fill(w, P(x * 88, -965, z * 88), UP, X, (83, 12, 83), W.BLUE if (x + z * 2) % 5 == 0 else WIFE if (x + z) % 2 else HIM, "it was going to look like marble", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -965, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he looked at his hand", "she laughed so much that she had to sit down", "it was all red", "he got two tins of it", "he did the backs of the Shakespeare", "he did the flower pots")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bath": eye([0, 100, -1800], [0, -60, 0], 66),
    "hand": eye([300, 460, -1440], [-320, 180, 0], 72),
    "tins": eye([-160, -560, -1640], [0, -560, 0], 64),
}
PARTS = {"nucleus": "Suds", "membrane": "Ducklings", "cytoplasm": ("Bubbles", "even"), "sky": "Glasshouse"}
FLORA = [
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "SpiralAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FlyingFrog", "Space", 3), ("Zebra", "Mass", 2), ("Apalone", "Charge", 4), ("Mayfly", "Charge", 5), ("Shoebill", "Time", 4))]
HIVES = []
