"""It is a party and it has started coming down.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadlettheceilingdownonthem"
SEED = 3477
NAME = "A Lovely Idea but He Had Not Thought About When to Stop"
DESCRIPTION = "He was fourteen, and they made him the emperor. And nobody had ever told him no. And he had a dinner where all of the food was blue, and he had one where it was all green. And there was one where half of it was wax, and you had to say that it was delicious. And he put people on cushions with air in them, and then somebody let the air out, and they were under the table. And he had a lottery, and you might get ten camels or you might get ten flies. And you could stop the night, and he let the lions in, they had not got any teeth, but nobody had told you. And he had a ceiling made. And it was all in panels, and they turned round. And everybody was lying down, and they had had their pudding. And he looked up, and he nodded. And there was one petal. And it came down very slowly and it went in somebody's drink. And everybody said ah. And then there were some more. And it was roses, and violets. And it was lovely, and it was up to your knees. And they were all laughing. And it did not stop. And he was up on the top table, and he had got his chin on his hand, and he was watching. And it had gone a bit quiet."
SUBJECT = "The Roses of Heliogabalus: the emperor Elagabalus, who by the Historia Augusta smothered his dinner guests under violets and flowers let down from a reversible ceiling; painted by Lawrence Alma-Tadema in 1888."
ORIGIN = {
    "maker": "a boy of fourteen, and nobody told him no",
    "today": "it is up to their knees and they are still laughing",
    "needs": "somebody to nod the other way",
}
ROSES, GUESTS, EMPEROR = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    def petal(c, n, u, d, part, k=1.0): fill(w, c, n, u, (62 * k, 11, 74 * k), d, part, 446, 1130); fill(w, c + W.unit(u) * 52 * k + W.unit(n) * 10 * k, W.unit(n) - W.unit(u) * 0.7, u, (52 * k, 11, 40 * k), W.BLUE if d is not W.BLUE else ROSES, part, 446, 1130)
    for n in range(330):                                                      # there was one petal, and then there were some more
        t = (n + 0.5) / 330; a = n * W.GOLDEN; y = 640 - 1240 * t; r = 500 + 90 * math.sin(a * 0.5 + 3 * t) + 330 * ((n * 0.7549) % 1) * (0.3 + 0.7 * t); c = P(math.cos(a) * r, y, math.sin(a) * r)
        if np.linalg.norm(c) < 500 or np.linalg.norm(c) > 1040 or (c[2] < -330 and abs(c[0]) < 330 and abs(y) < 380): continue
        q = W.unit(P(math.sin(n * 1.7), 0.7 + math.cos(n * 2.3), math.cos(n * 1.1))); petal(c, q, np.cross(q, P(math.cos(n), 0.2, math.sin(n))), W.BLUE if n % 7 == 0 else EMPEROR if n % 9 == 4 else ROSES, "it did not stop", 0.86 + 0.3 * ((n * 0.31) % 1))
    for n in range(210): a = n * W.GOLDEN; r = 760 * math.sqrt((n + 0.5) / 210); c = P(math.cos(a) * r, -720 + 60 * math.sin(r / 110 + 2 * a) + 0.00016 * r * r, math.sin(a) * r); q = W.unit(P(0.5 * math.sin(n * 1.7), 1, 0.5 * math.cos(n * 1.1))); petal(c, q, np.cross(q, P(math.cos(n), 0, math.sin(n))), W.BLUE if n % 6 == 0 else ROSES, "it was up to your knees", 1.15) if np.linalg.norm(c) < 1080 else None
    for x in range(-3, 4):                                                    # he had a ceiling made, and it turned round
        for z in range(-3, 4):
            c = P(196 * x, 800, 196 * z); op = (x * x + z * z) < 7; 
            if np.linalg.norm(c) > 1040: continue
            [fill(w, c + (P(82, 0, 0) * g if not op else P(82 * 0.25 * g, 82 * g, 0)), UP if not op else P(1, -0.25, 0), Z, (76, 18, 176), W.BLUE if g > 0 and (x + z) % 2 else EMPEROR, "they turned round", 446, 1130) for g in (-1, 1)]; [fill(w, c + P(98 * g, 0, 0), UP, Z, (16, 26, 190), W.BLUE, "they turned round", 446, 1130) for g in (-1, 1)] if (x + z) % 2 else None
    for n in range(8):
        a = math.radians(22.5 + 45 * n); c = P(math.cos(a) * 860, 0, math.sin(a) * 860); [fill(w, c + UP * (-520 + 78 * h) + P(math.cos(q), 0, math.sin(q)) * 50, P(math.cos(q), 0, math.sin(q)), UP, (38, 13, 74), W.BLUE if (h + (q > 3)) % 4 == 0 else EMPEROR if n % 2 else GUESTS, "he was fourteen, and they made him the emperor", 446, 1130) for h in range(15) for q in [math.tau * z / 7 for z in range(7)] if np.linalg.norm(c + UP * (-520 + 78 * h)) < 1070]
    for n, (x, z, u) in enumerate(((-520, -420, 0.4), (-250, -560, 0.2), (60, -610, -0.1), (360, -540, -0.4), (600, -330, -0.5), (-640, 60, 0.5), (620, 120, -0.5))): man(w, P(x, -880, z), W.unit(P(0.25 * u, 1, 0)), W.unit(P(u, 0, -1)), GUESTS, 2.0, ((0.7, 2.2), (0.9, 1.6 + 0.6 * (n % 2))), 0.1, hat=ROSES if n % 2 else W.BLUE, part="they were all laughing") if np.linalg.norm(P(x, -880, z)) < 1080 else None
    tb = P(0, -560, 660); [fill(w, tb + P(84 * x, 0, 80 * z), UP, X, (80, 24, 76), W.BLUE if (x + z) % 3 == 0 else EMPEROR, "he was up on the top table", 446, 1130) for x in range(-4, 5) for z in (-1, 0)]; em = P(0, -500, 700); sit(w, em, W.unit(P(0, 0, -1)), EMPEROR, 2.4, ((0.8, 1.7), (1.1, 1.0)), "he was up on the top table"); [fill(w, em + UP * 340 + P(math.cos(q) * 58, 10, math.sin(q) * 58), P(math.cos(q), 0.4, math.sin(q)), UP, (28, 12, 50), ROSES, "he was up on the top table", 446, 1130) for q in [math.tau * z / 10 for z in range(10)]]
    for n in range(5): a = math.radians(-150 + 30 * n); c = P(math.cos(a) * 520, -540, math.sin(a) * 520); [fill(w, c + P(math.cos(q) * (18 + 26 * h), 34 * h, math.sin(q) * (18 + 26 * h)), P(math.cos(q), -0.6, math.sin(q)), UP, (20 + 14 * h, 11, 40), W.BLUE if h else GUESTS, "it went in somebody's drink", 446, 1130) for h in range(2) for q in [math.tau * z / 7 for z in range(7)]]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was up on the top table", "they were all laughing", "it was up to your knees", "they turned round", "it went in somebody's drink")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "party": eye([0, 60, -1900], [0, -40, 0], 68),
    "knees": eye([-420, -380, -1560], [0, -380, 0], 70),
    "ceiling": eye([520, -260, -1340], [0, 320, 0], 80),
}
PARTS = {"nucleus": "Posy", "membrane": "Blossom", "cytoplasm": ("Petal", "even"), "sky": "Bigtop"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Welwitschia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kangaroo", "Charge", 2), ("Phrynosoma", "Mass", 4), ("Porcupine", "Time", 1), ("Gazelle", "Space", 4), ("Elephant", "Mass", 1))]
HIVES = []
