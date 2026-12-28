"""It is a pistol and he has missed.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadalwayssentthemthemoney"
SEED = 3461
NAME = "He Said Bang When He Did It and It Went in the Wall"
DESCRIPTION = "He had looked after that house for twenty-five years, and he had done all of the sums, and he had sent off the money. And it was for his sister's husband, because he was a professor, and he was very clever. And then the professor came to stay. And he had got his galoshes on, and his coat, and gloves, and it was boiling. And everybody had their dinner at the wrong time. And they had got the big teapot on all night. And he had read some of the professor's books now, and there was nothing in them. And the professor had got a new wife, and she was lovely, and they all sat and looked at her, and nobody did any work, and the hay got wet. And there was a doctor, and he liked trees. And then the professor called a meeting. And he said, I think we should sell the house. And he said, where will I go. And he said, I am sure that we will think of something. So he went and got a gun. And he ran in, and he shot at him. And he said, did I get him. And he had not got him. So he did it again, and he said bang. And it went in the wall, by the map of Africa. And then they said goodbye, and it was all just the same. And he sat down and he did the lamp oil."
SUBJECT = "Uncle Vanya by Anton Chekhov, 1899: Ivan Voynitsky fires twice at Professor Serebryakov and misses, Sonya, Yelena, Doctor Astrov who plants forests, the samovar, the map of Africa on the wall, the estate accounts."
ORIGIN = {
    "maker": "his sister's husband, he wanted to sell it",
    "today": "that is two and he has not got anybody",
    "needs": "some more tea",
}
WALL, VANYA, PROFESSOR = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    AF = ['..XXXXX.', 'XXXXXXXX', 'XXXXXXXXX', 'XXXXXXXX.', '...XXXXX.', '...XXXX.', '...XXXX.X', '...XXX..X', '....XX..']
    for i in range(-13, 14):                                                  # it went in the wall
        for h in range(-9, 11):
            p = P(i * 72 + 36 * (h % 2), h * 76, 40); r = math.hypot(p[0], p[1]); a = math.atan2(p[1], p[0])
            if r < 478 + 36 * abs(math.sin(4.5 * a)) or r > 1080 or abs(p[1]) > 730: continue
            af = -930 < p[0] < -520 and 90 < p[1] < 560
            fill(w, p, Z, UP, (66, 10, 70), W.BLUE if af or h in (-7, 9) else PROFESSOR if (i % 4 == 0 and h % 2 == 0) else WALL, "it went in the wall", 446, 1130)
    for i in range(30): a = math.tau * i / 30; r = 500; fill(w, P(math.cos(a) * r, math.sin(a) * r, -36 - 26 * (i % 3)), W.unit(P(0.7 * math.cos(a), 0.7 * math.sin(a), -1)), P(math.cos(a), math.sin(a), 0.5), (40, 20, 104 + 30 * (i % 2)), W.BLUE if i % 3 == 0 else WALL, "it went in the wall", 446, 1130)
    [fill(w, P(-900 + 46 * i, 540 - 48 * j, -26), Z, UP, (42, 18, 44), PROFESSOR if (i + j) % 6 else W.BLUE, "by the map of Africa", 446, 1130) for j, l in enumerate(AF) for i, ch in enumerate(l) if ch == "X"]
    for x, y in ((690, 420), (560, 620)): [fill(w, P(x + math.cos(q) * r, y + math.sin(q) * r, -30), Z, P(math.cos(q), math.sin(q), 0), (r * 0.6, 20, 46), VANYA if (i + int(r)) % 2 else W.BLUE, "he had not got him", 446, 1130) for r in (44, 96) for i, q in enumerate([math.tau * z / 9 for z in range(9)])]
    for x in range(-10, 11):
        for z in range(9): p = P(x * 84, -770, -20 - 84 * z); fill(w, p, UP, Z, (78, 9, 78), W.BLUE if x % 5 == 0 else PROFESSOR if x % 5 == 2 else WALL, "he had looked after that house", 446, 1130) if np.linalg.norm(p) < 1090 else None
    v = P(690, -745, -400); f = W.unit(P(-1, 0, 0.05)); man(w, v, UP, f, VANYA, 3.1, ((1.45, 1.35), (0.6, 0.7)), 0.7, part="so he went and got a gun"); gp = v + P(-215, 440, -30)
    tube(w, [gp, gp + P(-240, 40, 0)], [30, 27], VANYA, "he said bang", 8, 40, lambda t, k: W.BLUE if k % 4 == 0 else VANYA); tube(w, [gp + P(16, -6, 0), gp + P(-66, 10, 0)], [52, 52], W.BLUE, "he said bang", 10, 40); tube(w, [gp + P(20, 0, 0), gp + P(70, -96, 0)], [32, 26], WALL, "he said bang", 7, 40); mz = gp + P(-290, 48, 0); [fill(w, mz + P(-abs(math.cos(q)) * 84 - 20, math.sin(q) * 92, 0), Z, P(-abs(math.cos(q)) - 0.1, math.sin(q), 0), (34, 18, 96), VANYA if i % 2 else W.BLUE, "he said bang", 446, 1130) for i, q in enumerate([math.radians(-75 + 25 * z) for z in range(7)])]
    pr = P(-640, -745, -430); man(w, pr, UP, W.unit(P(0.7, 0, -0.7)), PROFESSOR, 2.5, ((0.9, 2.2), (0.9, 2.2)), 0.5, hat=PROFESSOR, part="he had got his galoshes on"); [ball(pr + P(48 * g, 26, -50 - 20 * g), (50, 34, 72), VANYA, "he had got his galoshes on", 25, 12) for g in (-1, 1)]
    tb = P(-60, -640, -600); disc(tb, UP, 210, WALL, "they had got the big teapot on all night", 48, 18, lambda t: W.BLUE if t > 0.8 else WALL); rod(tb - UP * 20, tb - UP * 110, 34, WALL, "they had got the big teapot on all night"); ball(tb + UP * 120, (82, 92, 82), VANYA, "they had got the big teapot on all night", 32, 13, lambda q: W.BLUE if abs(q[1]) < 0.16 else VANYA); tube(w, [tb + UP * 20, tb + UP * 46], [66, 40], VANYA, "they had got the big teapot on all night", 9, 26); tube(w, [tb + UP * 206, tb + UP * 250], [44, 54], W.BLUE, "they had got the big teapot on all night", 9, 26); [tube(w, [tb + P(76 * g, 150, 0), tb + P(128 * g, 160, 0), tb + P(120 * g, 100, 0), tb + P(80 * g, 90, 0)], [10] * 4, W.BLUE, "they had got the big teapot on all night", 5, 30) for g in (-1, 1)]; rod(tb + P(0, 60, -86), tb + P(0, 52, -130), 16, W.BLUE, "they had got the big teapot on all night"); [disc(tb + P(math.cos(q) * 160, 24, math.sin(q) * 160), UP, 30, PROFESSOR if i % 2 else W.BLUE, "they had got the big teapot on all night", 22, 12) for i, q in enumerate([math.radians(200 + 35 * z) for z in range(5)])]
    [fill(w, P(380 + 20 * math.sin(m * 2), -735 + 34 * m, -640), UP, P(1, 0, 0.2 * math.sin(m)), (92, 28, 120), W.BLUE if m % 3 == 1 else (PROFESSOR, VANYA)[m % 2], "he had done all of the sums", 446, 1130) for m in range(7)]
    rod(P(0, 960, -200), P(0, 780, -200), 14, W.BLUE, "he did the lamp oil"); [fill(w, P(math.cos(q) * r, y, -200 + math.sin(q) * r), P(math.cos(q), 0.8, math.sin(q)), P(-math.sin(q), 0, math.cos(q)), (54, 12, r * 0.52), W.BLUE if (i + y) % 3 == 0 else VANYA, "he did the lamp oil", 446, 1130) for r, y in ((70, 770), (124, 730), (178, 690)) for i, q in enumerate([math.tau * z / 12 for z in range(12)])]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said bang", "by the map of Africa", "so he went and got a gun", "he had got his galoshes on", "they had got the big teapot on all night", "he had not got him", "he had done all of the sums")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bang": eye([60, -160, -1700], [100, -220, 0], 68),
    "africa": eye([-660, 420, -1400], [-300, 120, 0], 72),
    "vanya": eye([-420, -420, -1500], [360, -300, 0], 66),
}
PARTS = {"nucleus": "Chairs", "membrane": "Pines", "cytoplasm": ("Teacup", "even"), "sky": "Poplars"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Space", 4), ("Comet", "Time", 4), ("Badger", "Charge", 4), ("Nightjar", "Space", 3), ("SeaAngel", "Mass", 4))]
HIVES = []
