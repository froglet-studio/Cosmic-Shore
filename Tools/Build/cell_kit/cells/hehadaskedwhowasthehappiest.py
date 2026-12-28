"""It is a bonfire and he is on the top of it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadaskedwhowasthehappiest"
SEED = 3485
NAME = "He Said a Name Three Times and Then It Started to Spit"
DESCRIPTION = "He was the richest man that there had ever been. And a clever man came to stay, and he showed him all of it, he showed him the gold and the plates. And he said, so who do you think is the happiest. And he thought he knew the answer. And the clever man said, oh, there was a man called Tellus, you would not know him. And he said, well who comes second then. And it was not him. And he was quite put out. And the clever man said, you do not know until the end, do you. And he sent him home. And then he wanted a war, and he asked, and they said that if you have a war then a great big kingdom will fall down. So he had one. And it was his. And now he was on a bonfire. And they had lit it, and it had caught all round the edges. And he had got a chain on. And he sat there, and he had not said anything for days. And he said, Solon. And he said it again. And the other king was watching, and he said, what is that he keeps saying. And they asked him, and he told them. And the other king went a funny colour. And he said, put it out, put it out. And they could not. And there was not a cloud anywhere. And something went plop."
SUBJECT = "Croesus king of Lydia on the pyre, calling on Solon of Athens, spared by Cyrus the Great of Persia as sudden rain puts out the flames, from Herodotus: Tellus, Cleobis and Biton, the oracle at Delphi, Sardis."
ORIGIN = {
    "maker": "the other king, and he has changed his mind",
    "today": "something has just gone plop",
    "needs": "a cloud, and there is not one anywhere",
}
LOGS, KINGS, FIRE = W.TEAMS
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
    for h in range(12):                                                       # and now he was on a bonfire
        y = -720 + 104 * h; L = 700 - 22 * h; off = 545 - 6 * h; ax = X if h % 2 else Z; sd = Z if h % 2 else X
        for g in (-1, 0, 1):
            if g == 0 and (abs(y) < 470 or h > 9): continue
            c = UP * y + sd * off * g
            if h % 2 and g == -1 and abs(y) < 430: continue
            m_ = int(2 * L / 74)
            for j in range(m_ + 1):
                p = c + ax * (-L + 74 * j)
                for i in range(8): q = math.tau * i / 8 + 0.2; o = (UP * math.sin(q) + sd * math.cos(q)); pp = p + o * 50; (fill(w, pp, o, ax, (38, 10, 70), W.BLUE if j in (0, m_) or (i * 3 + j * 5 + h) % 17 == 0 else KINGS if (j + h) % 9 == 0 else LOGS, "he was on a bonfire", 446, 1130) if 462 < np.linalg.norm(pp) < 1100 else None)
            [disc(c + ax * (L + 20) * e, ax * e, 46, W.BLUE, "he was on a bonfire", 30, 12, lambda t: LOGS if 0.4 < t < 0.75 else W.BLUE) for e in (-1, 1) if np.linalg.norm(c + ax * (L + 20)) < 1090]
    for n in range(28):                                                       # and it had caught all round the edges
        a = math.tau * n / 28; r = 760 + 60 * (n % 2); hgt = 3 + (n * 5) % 4; b = P(math.cos(a) * r * 0.95, -760, math.sin(a) * r * 0.86)
        [fill(w, b + UP * 84 * m + P(26 * math.sin(m * 1.8 + n), 0, 26 * math.cos(m * 1.8 + n)) - P(math.cos(a), 0, math.sin(a)) * 24 * m, P(math.cos(a), 0, math.sin(a)), UP + P(0.35 * math.sin(m + n), 0, 0), (84 - 13 * m, 16, 96), W.BLUE if m == 1 and n % 2 else FIRE, "it had caught all round the edges", 446, 1130) for m in range(hgt) if np.linalg.norm(b + UP * 84 * m) < 1090 and not (math.sin(a) < -0.5 and m > 3)]
    kg = P(0, 560, -80); [fill(w, P(84 * x, 540, 84 * z), UP, X, (80, 20, 80), W.BLUE if (x + z) % 3 == 0 else LOGS, "he sat there, and he had not said anything for days", 446, 1130) for x in range(-5, 6) for z in range(-4, 5) if np.linalg.norm(P(84 * x, 540, 84 * z)) < 760]; sit(w, kg + UP * 10, W.unit(P(0.1, 0, -1)), KINGS, 2.4, ((0.9, 0.9), (0.8, 2.2)), "he sat there, and he had not said anything for days"); kh = kg + UP * 308; [fill(w, kh + P(math.cos(q) * 58, 34 + 20 * (i % 2), math.sin(q) * 58), P(math.cos(q), 0.2, math.sin(q)), UP, (30, 13, 48 + 30 * (i % 2)), FIRE if i % 2 else W.BLUE, "he sat there, and he had not said anything for days", 446, 1130) for i, q in enumerate([math.tau * z / 10 for z in range(10)])]
    for n in range(17): t = n / 16; p = P(-330 + 660 * t, 660 - 60 * math.sin(math.pi * t) , -330 - 40 * math.sin(math.pi * t)); fill(w, p, P(0, 0.3 if n % 2 else 1, -1 if n % 2 else 0.2), P(1, 0, 0), (34, 15, 48), W.BLUE if n % 2 else KINGS, "he had got a chain on", 446, 1130)
    for n in range(80): a = n * W.GOLDEN; r = 300 + 560 * math.sqrt(n / 80); y = 960 - 620 * ((n * 0.7549) % 1); p = P(math.cos(a) * r, y, math.sin(a) * r); (tube(w, [p, p - UP * 46, p - UP * 76], [5, 15, 10], W.BLUE if n % 3 else KINGS, "something went plop", 5, 34) if 500 < np.linalg.norm(p) < 1080 and not (abs(p[0]) < 260 and y > 500) else None)
    for n in range(9): a = math.radians(20 + 20 * n); c = P(math.cos(a) * 640, 850 - 40 * abs(n - 4) * 0.5, math.sin(a) * 420 + 120); [ball(c + P(56 * v, 20 * (v == 0), 0), 62 - 14 * abs(v), W.BLUE if v else KINGS, "something went plop", 36, 11) for v in (-1, 0, 1)] if np.linalg.norm(c) < 1000 else None
    cy = P(600, -720, -500); man(w, cy, UP, W.unit(P(-0.8, 0.2, -0.3)), KINGS, 2.1, ((1.2, 2.0), (1.0, 1.9)), 0.3, part="the other king went a funny colour"); [fill(w, cy + UP * (420 + 36 * m) + P(math.cos(q) * (50 - 6 * m), 0, math.sin(q) * (50 - 6 * m)), P(math.cos(q), 0, math.sin(q)), UP, (36, 13, 36), W.BLUE if m == 0 else FIRE, "the other king went a funny colour", 446, 1130) for m in range(3) for q in [math.tau * z / 8 for z in range(8)]]
    for n in range(4): p = P(-470 + 190 * n, -870, -470 - 50 * (n % 2)); man(w, p, UP, W.unit(P(0.2, 0.2, 1)), KINGS if n % 2 else LOGS, 1.4, ((1.0, 1.9), (1.2, 1.7)), 0.7, hat=W.BLUE, part="put it out, put it out"); b_ = p + P(30, 330, 70); [fill(w, b_ + P(math.cos(q) * 34, 0, math.sin(q) * 34), P(math.cos(q), -0.2, math.sin(q)), UP, (25, 11, 54), W.BLUE if i % 3 == 0 else LOGS, "put it out, put it out", 446, 1130) for i, q in enumerate([math.tau * z / 8 for z in range(8)])]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he sat there, and he had not said anything for days", "it had caught all round the edges", "something went plop", "the other king went a funny colour", "put it out, put it out", "he had got a chain on")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bonfire": eye([0, 160, -1920], [0, 40, 0], 72),
    "king": eye([-460, 1000, -1260], [0, 420, 0], 70),
    "buckets": eye([420, -560, -1580], [0, -480, 0], 68),
}
PARTS = {"nucleus": "Candles", "membrane": "Rainclouds", "cytoplasm": ("Rain", "even"), "sky": "Gateways"}
FLORA = [
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Artichoke", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Minnow", "Time", 5), ("Calopteryx", "Charge", 4), ("Matamata", "Space", 4), ("Snakefly", "Mass", 4), ("Manatee", "Time", 2))]
HIVES = []
