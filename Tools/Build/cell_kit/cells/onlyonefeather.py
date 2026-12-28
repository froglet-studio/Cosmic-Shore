"""It is a bird and it is on fire, and it has come for the apples.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onlyonefeather"
SEED = 3113
NAME = "The Horse Said Not to Pick It Up"
DESCRIPTION = "Somebody was taking the apples. They were gold and the king counted them, and there was one less every morning. So all of his boys had to sit up, and the big ones went to sleep. And the little one washed his face in the wet grass, and he saw it. The whole garden went bright, as if somebody had opened a door. And it was a bird. And he got hold of its tail and it went, and he had one feather. And it was so bright that you could put it in a room at night and nobody would have to have a candle. And there is a horse in it, there is always a horse. And it says, leave it on the ground. If you pick that up you are going to find out what trouble is. And they always do pick it up! Every single time that anybody has told it. And then the king says, well if you can get me a feather you can get me the bird. And then it is the bird and the cage. And then it is a horse with a gold mane, and then it is a princess, and he gets chopped up by his brothers, and there is a wolf who has to put him back together with some water. And it was all for a feather. And I asked my gran what she would do, and she said, I would leave it. And then she said, no. No I would not. And she has got one in a jar by the window, it is only off a pheasant."
SUBJECT = "The Firebird, Russian fairy tale, golden apples, glowing feather, Prince Ivan, grey wolf"
ORIGIN = {
    "maker": "a tree, and the king had counted it",
    "today": "it has got one more apple than it came with",
    "needs": "somebody to not pick that up",
}
TREE, NIGHT, FIRE = W.TEAMS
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
    for k in range(13):                                                      # it is a bird and it is on fire
        a = math.pi * (0.5 + (k - 6) * 0.123)
        v = P(math.cos(a), math.sin(a), 0)
        t = P(-math.sin(a), math.cos(a), 0)
        L = 11 + (k % 2)
        for i in range(L):
            q = v * (470 + 46 * i) + Z * (150 + 3 * i) + t * 15 * math.sin(i * 0.8 + k)
            wd = 26 + 5.5 * i
            for e in (-1, 1):
                fill(w, q + t * e * wd * 0.55, -Z + t * e * 0.3, v + t * e * 0.42, (wd, 12, 48), W.BLUE if i % 4 == 3 else FIRE, "its tail", 446, 1130)
        o = v * (470 + 46 * L + 16) + Z * 160
        o = o * min(1, 1060 / np.linalg.norm(o))
        for m, (rr, col) in enumerate(((58, FIRE), (34, NIGHT))):
            n = 12 if m == 0 else 7
            for i in range(n):
                b = math.tau * i / n
                fill(w, o + (v * math.cos(b) + t * math.sin(b)) * rr - Z * (8 + 14 * m), -Z, v * -math.sin(b) + t * math.cos(b), (22, 14, math.tau * rr / n * 0.92), col, "its tail", 446, 1130)
        fill(w, o - Z * 26, -Z, v, (26, 14, 26), W.BLUE, "its tail", 446, 1130)
    for q in W.fibonacci(330):                                               # as if somebody had opened a door
        if q[2] < -0.40 or q[1] > 0.62:
            continue
        fill(w, q * P(505, 505, 505), q, -UP + q * q[1] + X * 0.01, (56, 12, 74), W.BLUE if int(q[1] * 9 + 20) % 4 == 0 else FIRE, "a bird", 446, 1130)
    nk = [P(0, 470, -140), P(-40, 540, -290), P(-70, 540, -430), P(-100, 500, -520)]
    tube(w, nk, [120, 86, 70, 66], FIRE, "its neck", 12, 38, lambda t, g: W.BLUE if int(t * 4) % 3 == 2 else FIRE)
    h = P(-120, 470, -590)
    f = W.unit(P(-0.55, -0.25, -0.8)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    ball(h, 86, FIRE, "its head", 32, 12)
    for i in range(5):
        fill(w, h + f * (92 + 24 * i) - u * (2 + 4 * i * i * 0.6), u, f, (48 - 9 * i, 34 - 6 * i, 23), W.BLUE, "its head", 446, 1130)
    for e in (-1, 1):
        fill(w, h + f * 52 + s * e * 62 + u * 22, s * e + f * 0.5, u, (28, 16, 28), NIGHT, "its head", 446, 1130)
    for k in range(-2, 3):
        for i in range(4):
            fill(w, h + u * (90 + 30 * i) + s * k * (12 + 13 * i) - f * (10 + 8 * i), f, u + s * 0.35 * k, (10 if i < 3 else 26, 11, 28), FIRE if i < 3 else W.BLUE, "its head", 446, 1130)
    for e in (-1, 1):                                                        # and it went
        for i in range(12):
            rt = P(e * (490 + 44 * i), 60 + 210 * math.sin(i * 0.21), -150 - 12 * i)
            L = 5 if i < 8 else 4
            for j in range(L):
                fill(w, rt + P(e * 9 * j, -52 * j, 12 * j), -Z + X * e * 0.2, UP - X * e * 0.2, (41, 13, 49), W.BLUE if j == 1 or j == L - 1 and i % 2 else FIRE, "its wings", 446, 1130)
    pts = [P(300, -880, 250), P(240, -760, 200), P(170, -640, 60), P(60, -560, -160), P(-140, -540, -330), P(-420, -560, -420), P(-720, -500, -440)]        # they were gold and the king counted them
    tube(w, pts, [110, 90, 76, 62, 52, 42, 28], TREE, "a tree", 11, 48, lambda t, g: W.BLUE if int(t * 4) % 4 == 0 else TREE)
    for e in (-1, 1):
        for i in range(3):
            rod(P(70 * e - 20, -470, -300) + P(24 * (i - 1), 0, -30), P(70 * e - 20, -520, -300) + P(34 * (i - 1), 0, -50), 18, W.BLUE, "its feet", 26)
    for k, (t0, d) in enumerate(((2.4, P(0.8, 0.1, -0.5)), (3.5, P(-0.1, -0.6, -0.7)), (4.4, P(-0.4, -0.8, -0.2)), (5.2, P(-0.2, 0.7, -0.4)), (5.8, P(-0.7, -0.5, -0.1)))):
        i = int(t0); q = pts[i] + (pts[i + 1] - pts[i]) * (t0 - i); d = W.unit(d)
        rod(q + d * 50, q + d * 170, 22, TREE, "a tree", 40)
        for m in range(9):
            a = m * W.GOLDEN
            v = W.unit(d + 1.1 * P(math.cos(a), math.sin(a), math.sin(2 * a)))
            fill(w, q + d * 170 + v * 84, W.unit(np.cross(v, Z) + 0.3 * UP), v, (42, 9, 84), W.BLUE if m % 4 == 0 else TREE, "its leaves", 446, 1130)
        ball(q + d * 200 - UP * 96, 46, NIGHT, "some apples", 28, 12, lambda q: W.BLUE if q[1] > 0.7 else NIGHT)
    for i in range(-13, 14):                                                 # and the whole garden went bright
        for j in range(-11, 12):
            x, z = 62 * i, 62 * j - 60
            if x * x + z * z < 790 ** 2:
                fill(w, P(x, -790 + 16 * math.sin(i * 0.8 + j), z), UP, X, (57, 10, 57), W.BLUE if (i + 2 * j) % 4 else NIGHT, "the garden", 446, 1130)
    c = P(500, -775, -540)
    f = W.unit(P(-0.55, 0, -0.83))
    man(w, c, UP, f, NIGHT, 2.0, ((0.75, 1.15), (0.3, 0.1)), 0.4, hat=TREE, part="he had one")
    o = c + (f * 50 + UP * 205 + np.cross(UP, f) * -44) * 2.0                # and he had one feather
    for i in range(8):
        for e in (-1, 1):
            fill(w, o + P(8 * i, 30 * i, -4 * i) + X * e * (12 + 4 * i if i < 6 else 26), -Z, UP + X * e * 0.5, (14 + 6 * min(i, 5), 11, 31), FIRE if i < 7 else W.BLUE, "one feather", 446, 1130)
    beast(w, P(790, -700, -170), UP, W.unit(P(-0.7, 0, -0.7)), NIGHT, 1.5, legs=62, neck=(40, 52), ears=30, nose=34, tail=((-30, 0), (-60, -20)), trim=W.BLUE, part="there is always a wolf")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "one feather", "he had one", "limb", "its head", "its neck", "some apples", "its feet", "there is always a wolf", "beast", "its wings", "its leaves", "a tree", "a bird", "its tail", "the garden")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "head": eye([-360, 660, -1040], [-90, 520, -380], 88),
    "him": eye([460, -300, -1120], [440, -500, -480], 88),
    "back": eye([-420, 420, 1040], [0, 160, 0], 106),
}
PARTS = {"nucleus": "Pegasus", "membrane": "Starbursts", "cytoplasm": ("Herebe", "even"), "sky": "Shehasbeenreadysincesix"}
FLORA = [
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Dahlia", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cicada", "Charge", 5), ("Butterfly", "Space", 3), ("Grasshopper", "Time", 5), ("SwordBill", "Mass", 4), ("Panorpa", "Charge", 4))]
HIVES = []
