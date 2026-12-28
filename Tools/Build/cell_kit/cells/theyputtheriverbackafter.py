"""It is a river and they have asked it to move over.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyputtheriverbackafter"
SEED = 3492
NAME = "They Put the River Back After and Nobody Said Where"
DESCRIPTION = "He had been to the biggest city that there was, and he had got in, and nobody had got in for eight hundred years. And he had taken everything that was not stuck down. And he was going to go to Africa with it, and the boats all sank, and then he was poorly, and then he had died. And they did not know what to do. They could not take him home, and they did not want anybody to dig him up. And there was a river. And they had a lot of people who had to do as they were told. So they dug it a new bed, off round the side, and they moved it over. And the bottom was all wet, and there were fish, and they were very surprised. And they dug a big hole. And they put him in it, and he was sitting on his horse. And they put it all in with him. They put in the candlesticks, and they put in the plates, and they put in about twenty five carts of gold. And they filled it in, and they trod it down. And they let the river go back. And it went over the top, as if it had never been anywhere. And they thought about all of those people who had done the digging, and they saw to them as well. And people still go and have a look. And it is quite a long river."
SUBJECT = "The burial of Alaric king of the Visigoths in the bed of the river Busento at Cosenza in 410, the stream turned aside and then let back over the grave, with the plunder of Rome; Jordanes, Platen."
ORIGIN = {
    "maker": "the people who had to do as they were told",
    "today": "the river is just going back",
    "needs": "a map",
}
TREASURE, RIVER, KING = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    def nag(c, k, dom, part, g=-1):                                          # a small one, galloping
        c = np.array(c, float); q_ = lambda x, y, z=0: c + P(g * x * k, y * k, z * k); ball(c, (92 * k, 46 * k, 40 * k), dom, part, 26 * k ** 0.5, 12); tube(w, [q_(70, 20), q_(128, 74), q_(150, 92)], [34 * k, 24 * k, 20 * k], dom, part, 7, 30 * k ** 0.5); tube(w, [q_(146, 94), q_(200, 66)], [21 * k, 12 * k], dom, part, 6, 28 * k ** 0.5); [tube(w, [q_(a, -24, z), q_(b, -70, z), q_(d, -100, z)], [15 * k, 10 * k, 8 * k], dom, part, 5, 30 * k ** 0.5, lambda t, k_: W.BLUE if t > 0.85 else dom) for a, b, d, z in ((62, 120, 170, 18), (62, 104, 140, -18), (-66, -110, -166, 18), (-66, -128, -190, -18))]; tube(w, [q_(-88, 14), q_(-140, 34), q_(-196, 20)], [11 * k, 13 * k, 6 * k], W.BLUE, part, 5, 32 * k ** 0.5)
    for i in range(29):                                                       # and they let the river go back
        x = -980 + 70 * i
        for j in range(9):
            z = -420 + 100 * j; y = 640 - 0.00036 * x * x + 34 * math.sin(i * 0.7 + j * 0.8); p = P(x, y, z + 26 * math.sin(i * 0.5)); dn = P(1, -0.00072 * x + 0.34 * math.cos(i * 0.7 + j * 0.8), 0)
            if not 470 < np.linalg.norm(p) < 1090: continue
            fill(w, p, P(-dn[1], 1, -0.3 * math.cos(i * 0.7 + j * 0.8)), dn, (94, 15, 66), W.BLUE if math.sin(i * 0.7 + j * 0.8) > 0.86 else KING if j == 0 and i % 5 == 2 else RIVER, "it went over the top as if it had never been anywhere", 446, 1130)
    for i in range(23): x = -830 + 75 * i; y = 560 - 0.00036 * x * x + 24 * math.sin(i * 0.7); [fill(w, P(x, y - 60 * m, -480 + 20 * m), P(0, 0.2, -1), P(1, -0.0007 * x, 0), (54, 15, 68), W.BLUE if m == 0 and i % 2 else RIVER, "it went over the top as if it had never been anywhere", 446, 1130) for m in range(2) if 470 < np.linalg.norm(P(x, y - 60 * m, -480)) < 1090]
    for n in range(6):                                                        # and there were fish, and they were very surprised
        x = -560 + 220 * n; c = P(x, 800 - 0.0004 * x * x + 40 * (n % 2), -330 - 40 * (n % 2)); g = 1 if n % 2 else -1; ball(c, (74, 42, 30), TREASURE if n % 2 else KING, "they were very surprised", 28, 11); [fill(w, c + P(-96 * g, 26 * v, 0), P(0, 0, -1), P(-1 * g, 0.9 * v, 0), (24, 12, 58), W.BLUE, "they were very surprised", 446, 1130) for v in (-1, 1)]; ball(c + P(44 * g, 14, -36), 13, W.BLUE, "they were very surprised", 10, 11)
    for r in range(7):                                                        # and they dug a big hole
        y = 330 - 120 * r; R = 720 + 40 * math.sin(r * 1.3) - 40 * max(0, r - 4); k = round(math.tau * R / 100)
        for i in range(k):
            a = math.tau * (i + 0.5 * (r % 2)) / k; rr = R + 36 * math.sin(5 * a + r) + 22 * math.sin(9 * a); p = P(math.cos(a) * rr, y, math.sin(a) * rr)
            if (p[2] < 0 and abs(p[0]) < 620) or not 470 < np.linalg.norm(p) < 1080: continue
            fill(w, p, P(math.cos(a), 0.2 * math.sin(i * 2 + r), math.sin(a)), UP, (92, 13, 112), W.BLUE if (i * 5 + r * 3) % 13 == 0 else RIVER if r == 0 and i % 2 else KING, "they dug a big hole", 446, 1130)
    K = P(-560, -330, -380); nag(K, 2.1, KING, "he was sitting on his horse", 1); man(w, K + UP * 50, UP, W.unit(P(0.8, 0, -0.6)), TREASURE, 1.75, ((1.1, 1.5), (0.8, 0.8)), 0.1, part="he was sitting on his horse"); [fill(w, K + UP * (376 + 18 * (i % 2)) + P(math.cos(q) * 46, 0, math.sin(q) * 46), P(math.cos(q), 0.2, math.sin(q)), UP, (24, 13, 46 + 30 * (i % 2)), W.BLUE if i % 2 else KING, "he was sitting on his horse", 446, 1130) for i, q in enumerate([math.tau * z / 10 for z in range(10)])]
    for x in range(-9, 10):                                                   # and they put it all in with him
        for z in range(-7, 9):
            h_ = -720 + 170 * math.exp(-((x - 3) ** 2 + (z + 1) ** 2) / 14) + 90 * math.exp(-((x + 5) ** 2 + (z - 3) ** 2) / 9); p = P(x * 84, h_, z * 84)
            if 470 < np.linalg.norm(p) < 1080: fill(w, p, P(0.3 * math.sin(x * 2.1 + z), 1, 0.3 * math.cos(z * 1.7 + x)), X, (66, 13, 66), W.BLUE if (x * 3 + z * 5) % 11 == 0 else TREASURE, "twenty five carts of gold", 446, 1130)
    for n in range(7): x = -60 + 118 * n; c = P(x, -520 + 30 * math.sin(n * 2.2), -520 + 60 * (n % 2)); disc(c, P(0.4 * math.sin(n * 1.9), 0.5, -1), 62 + 12 * (n % 3), TREASURE, "they put in the plates", 32, 12, lambda t: W.BLUE if 0.6 < t < 0.8 else TREASURE) if n % 2 else [tube(w, [c - UP * 60, c - UP * 40, c + UP * 110], [48, 16, 14], TREASURE, "they put in the candlesticks", 8, 32, lambda t, k: W.BLUE if 0.4 < t < 0.55 else TREASURE), tube(w, [c + UP * 122, c + UP * 190], [20, 18], W.BLUE, "they put in the candlesticks", 6, 32), fill(w, c + UP * 222, P(0, 0, -1), UP, (22, 16, 46), KING, "they put in the candlesticks", 446, 1130)]
    for n in range(7):                                                        # and they had a lot of people who had to do as they were told
        a = math.radians(12 + 26 * n); c = P(math.cos(a) * 790, 330 + 30 * (n % 2), math.sin(a) * 560); man(w, P(780 - 70 * n, -560 - 28 * n, -330 - 40 * n), UP, W.unit(P(-0.7, 0, -0.5)), RIVER if n % 2 else KING, 1.35, ((1.0, 1.2), (1.1, 0.8)), 0.4, part="they had to do as they were told") if n < 4 else None
    for n in range(4): c = P(780 - 70 * n, -560 - 28 * n, -330 - 40 * n) + P(-90, 120, -60); rod(c + P(60, 90, 0), c - P(40, 60, 0), 14, W.BLUE, "they had to do as they were told", 44); fill(w, c - P(62, 92, 0), P(0.3, 0.2, -1), P(0.5, 0.8, 0), (50, 12, 60), TREASURE, "they had to do as they were told", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was sitting on his horse", "they were very surprised", "they put in the candlesticks", "they put in the plates", "they had to do as they were told", "it went over the top as if it had never been anywhere")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "river": eye([0, 160, -1900], [0, 40, 0], 72),
    "king": eye([-700, -120, -1400], [-260, -200, -80], 72),
    "gold": eye([420, -420, -1500], [60, -260, 0], 76),
}
PARTS = {"nucleus": "Crockery", "membrane": "Carpstreamers", "cytoplasm": ("Crown", "even"), "sky": "Woodland"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Beetle", "Time", 2))]
HIVES = []
