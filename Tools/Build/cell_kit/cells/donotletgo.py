"""She has got hold of somebody and he keeps on being something else.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "donotletgo"
SEED = 3190
NAME = "It Is Still Him, Whatever It Looks Like"
DESCRIPTION = "He lived in the wood, and he was not really allowed to come out of it, because he belonged to the queen of them. And she liked him. And they had to pay for something every seven years, and it was going to be him that they paid with. So he told her what to do. He said, it is at the crossroads, at midnight, and there will be a black horse, and there will be a brown horse, and let those go by, and I am on the white one. And you pull me off, and you hold on. And they will turn me into things. So she did. And first he was a newt, and he was all wet, and then he was a snake, and he went round and round her arm, and then he was a bear. And she held on. And then he was a lion, and then he was a bit of iron and it was red hot. And she still did not let go. And she put him in the well, and it went psssh. And it was him, and he had not got anything on, so she put her coat on him. And the queen said, if I had known then I would have given him wooden eyes. And my brother was horrible when he had his tooth out. And my mum just sat there and she held on to him."
SUBJECT = "Tam Lin, Scottish border ballad, Janet holds him as he is changed into newt, snake, bear, lion and burning iron, fairy queen"
ORIGIN = {
    "maker": "the queen of the wood, in a temper",
    "today": "he is just getting to the lion",
    "needs": "her coat, and for it to be morning",
}
SNAKE, BEAR, LION = W.TEAMS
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
    N = 9                                                                    # he keeps on being something else
    pts = [P(math.cos(a) * r, y, math.sin(a) * r) for a, r, y in ((1.9, 700, -760), (3.0, 720, -660), (4.1, 690, -520), (5.2, 660, -390), (6.3, 670, -200), (7.3, 690, 0), (8.2, 690, 200), (9.1, 690, 390), (10.0, 690, 520), (10.9, 700, 590), (11.6, 690, 540))]
    pts = [P(p[0], p[1], p[2]) for p in pts]
    def skin(t, g):
        if t < 4.2:
            return (W.BLUE if (int(t * 5) + g) % 4 == 0 else SNAKE) if g not in (5, 6) else LION
        if t < 7.0:
            return W.BLUE if (g + int(t * 7)) % 6 == 0 else BEAR
        return W.BLUE if g % 6 == 0 else LION
    tube(w, pts, [26, 58, 84, 100, 112, 134, 158, 162, 150, 146, 140], SNAKE, "he keeps on being something else", 13, 50, skin)
    for i in range(110):                                                     # he had got fur on now
        t = 4.4 + 5.4 * (i + 0.5) / 110; k = int(t); f0 = t - k
        c = pts[k] * (1 - f0) + pts[k + 1] * f0; r0 = 150
        a = i * W.GOLDEN; o = W.unit(P(c[0], 0, c[2])); v = o * math.cos(a) + UP * math.sin(a)
        q = c + v * (r0 + 34)
        if 520 < np.linalg.norm(q) < 1112:
            fill(w, q, UP * math.cos(a) - o * math.sin(a), v + 0.6 * W.unit(pts[k] - pts[k + 1]), (26, 13, 78), W.BLUE if i % 4 == 0 else BEAR if t < 7 else LION, "he had got fur on", 446, 1130)
    hd = pts[-1] + P(30, -40, -90); f = W.unit(P(-0.35, -0.25, -0.9)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)     # and then he was a lion
    ball(hd, (142, 136, 142), LION, "and then he was a lion", 42, 15)
    for m in range(3):
        n = 20 + 4 * m
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = s * math.cos(a) + u * math.sin(a)
            q = hd - f * (10 + 50 * m) + v * (176 + 34 * m)
            if np.linalg.norm(q) < 1112:
                fill(w, q, f + v * 0.3, v, (40, 16, 92), W.BLUE if (i + m) % 3 == 0 else LION, "and then he was a lion", 446, 1130)
    for e in (-1, 1):
        ball(hd + f * 118 + s * e * 60 + u * 44, 28, SNAKE, "and then he was a lion", 20, 12)
        for i in range(2):
            fill(w, hd + f * (150 + 34 * i) + s * e * 34 - u * 16, u, f, (56, 30, 36), W.BLUE if i else LION, "and then he was a lion", 446, 1130)
        for i in range(2):
            fill(w, hd + f * 176 + s * e * (24 + 26 * i) - u * (58 + 6 * i), f, u, (17, 17, 44), W.BLUE, "and then he was a lion", 446, 1130)
        fill(w, hd + s * e * 104 + u * 128 - f * 10, f, u, (52, 24, 52), BEAR, "and then he was a lion", 446, 1130)
    fill(w, hd + f * 200 + u * 2, f, s, (30, 24, 52), BEAR, "and then he was a lion", 446, 1130)
    for i in range(3):
        fill(w, hd + f * (118 + 30 * i) - u * 92, u, f, (84 - 10 * i, 24, 30), LION, "and then he was a lion", 446, 1130)
    for (k, e) in ((5, -1), (6, 1)):                                         # and he was a bear, with claws
        c = pts[k]; o = W.unit(P(c[0], 0, c[2])); tgt = c + P(0, -230, 0) + o * 60
        tube(w, [c - UP * 60, (c + tgt) / 2 + o * 60, tgt], [92, 80, 76], BEAR, "and he was a bear", 10, 48, lambda t, g: W.BLUE if g % 5 == 0 else BEAR)
        for j in range(-2, 3):
            q = tgt - UP * 92 + np.cross(UP, o) * 34 * j
            if np.linalg.norm(q) < 1112:
                fill(w, q, o, UP - o * 0.3, (18, 20, 66), W.BLUE, "and he was a bear", 446, 1130)
    c = P(-330, -880, -560); f = W.unit(P(0.55, 0.1, 0.45)); f = W.unit(P(0.75, 0, -0.5))   # and she held on
    man(w, c, UP, f, LION, 2.6, ((1.0, 0.7), (1.0, 0.5)), 0.35, part="and she held on")
    s = np.cross(UP, f)
    for m in range(6):
        r = 78 + 25 * m
        for i in range(15):
            a = math.tau * (i + 0.5 * (m % 2)) / 15; v = f * math.cos(a) + s * math.sin(a)
            fill(w, c + UP * (290 - 52 * m) + v * r, v, UP, (math.tau * r / 15 * 0.92, 16, 49), W.BLUE if m == 5 or (i + m) % 5 == 0 else LION, "and she held on", 446, 1130)
    hh = c + UP * 2.6 * 186
    for m in range(7):
        for i in range(-2, 3):
            q = hh - f * (74 + 26 * m) + s * i * 28 + UP * (40 - 22 * m)
            fill(w, q, UP + f * 0.5, -f - UP * 0.5, (26, 14, 36), W.BLUE if (i + m) % 3 == 0 else BEAR, "and she held on", 446, 1130)
    for i in range(12):                                                      # and he was a bit of iron and it was red hot
        q = c + P(330, 330, -40) + P(34 * (i - 5.5), 18 * (i - 5.5), 0)
        fill(w, q, UP, P(1, 0.53, 0), (50, 50, 34), LION if 2 < i < 10 else W.BLUE, "it was red hot", 446, 1130)
    b = P(560, -860, -430)                                                   # let the black horse and the brown horse go by
    for n, (x, z, k, dm) in enumerate(((560, -430, 1.75, W.BLUE), (690, 60, 1.35, SNAKE), (540, 420, 1.25, BEAR))):
        c = P(x, -850 + 20 * n, z); f = W.unit(P(-0.9, 0, -0.35 if n == 0 else 0.1)); s = np.cross(UP, f)
        beast(w, c, UP, f, dm, k, legs=88, neck=(52, 88), ears=20, nose=60, tail=((-26, -10), (-34, -70)), horns=None, trim=SNAKE if n == 0 else W.BLUE, part="I am on the white one", head_turn=0.2)
        man(w, c + UP * k * 96, UP, f, SNAKE if n == 0 else dm, 0.9 * k * 0.8, ((0.6, 0.2), (0.4, 1.4 if n == 0 else 0.1)), 0.7, part="the queen of them")
        if n == 0:
            h = c + UP * (k * 96 + 0.72 * k * 215)
            for i in range(9):
                a = math.tau * i / 9
                fill(w, h + (f * math.cos(a) + s * math.sin(a)) * 42 + UP * (30 + 14 * (i % 2)), f * math.cos(a) + s * math.sin(a), UP, (20, 13, 44 + 28 * (i % 2)), LION, "the queen of them", 446, 1130)
    for d in (P(1, 0, 0.35), P(-0.35, 0, 1)):                                # it is at the crossroads
        d = W.unit(d); n = np.cross(UP, d)
        for i in range(-16, 17):
            for j in range(-2, 3):
                q = d * 62 * i + n * 58 * j - UP * (930 - 5 * j * j)
                if np.linalg.norm(q) < 1112:
                    fill(w, q, UP, d, (54, 16, 58), W.BLUE if abs(j) == 2 or (i + j) % 6 == 0 else BEAR if d[0] > 0.5 else SNAKE, "it is at the crossroads", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was red hot", "the queen of them", "and she held on", "limb", "I am on the white one", "and then he was a lion", "and he was a bear", "he had got fur on", "he keeps on being something else", "it is at the crossroads")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([-180, -420, -1300], [-160, -520, -300], 86),
    "lion": eye([340, 640, -1220], [300, 420, -300], 88),
    "round": eye([1010, 200, 640], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Upholder", "membrane": "Thistles", "cytoplasm": ("Burr", "even"), "sky": "Moonrise"}
FLORA = [
    {"species": "OldManCactus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Armadillo", "Charge", 4), ("Orycteropus", "Space", 4), ("Aix", "Mass", 4), ("DesertLocust", "Time", 4), ("Bactrianus", "Mass", 2))]
HIVES = []
