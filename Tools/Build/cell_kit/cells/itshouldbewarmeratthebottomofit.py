"""She is on her honeymoon and he has brought a thermometer.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itshouldbewarmeratthebottomofit"
SEED = 3916
NAME = "He Took a Thermometer With Him and It Was Their Holiday"
DESCRIPTION = "It is a waterfall and there is a man in it, he is getting wet. And he had just got married, and they had gone to the mountains, and there was a very big waterfall. And he had thought that if the water fell a long way and stopped then it would have to get warm. And he had a thermometer, it was as long as he was. And his friend was going for a walk, and he met him on the road, and he had the thermometer in his hand, and she was in the cart coming up behind. And he said that they should come and measure it. And they could not, it was all spray, it just blew away. And he had a brewery at home. And he did it with a paddle in a bucket instead and some weights going down, and it did get warm, a tiny bit."
SUBJECT = "James Prescott Joule on honeymoon at Chamonix 1847, waterfall of Sallanches, thermometer, William Thomson, mechanical equivalent of heat, paddle wheel"
ORIGIN = {
    "maker": "a lady who thought that it was her honeymoon",
    "today": "put your coat on, he wants to do the bottom as well",
    "needs": "a sandwich, it is a bit wet",
}
ROCKS, BRIDE, WATER = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def hd(c, R, f, skin, hair, part, long=0.0):
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
        ball(c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u_ > 0.45 or q @ f < -0.05 else skin)
        [ball(c + f * R * 0.95 + s_ * R * 0.36 * e + u_ * R * 0.14, R * 0.15, W.BLUE, part, 14, 11) for e in (-1, 1)]
        [fill(w, c + f * R * (1.04 - 0.06 * abs(e)) + s_ * R * 0.17 * e - u_ * R * (0.4 - 0.07 * abs(e)), f, s_, (R * 0.12, 12, R * 0.17), W.BLUE, part, 446, 1130) for e in (-1, 0, 1)]
        if long: [tube(w, [c + s_ * e * R * 0.95 + u_ * R * 0.3, c + s_ * e * R * 1.15 - u_ * R * long * 0.5, c + s_ * e * R * (1.0 + 0.3 * long) - u_ * R * long], [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40) for e in (-1, 1)]
    # it is a waterfall and it goes nearly all the way round, and the core is where the sun comes in the spray
    for n in range(34):
        a = math.radians(-52 + 284 * n / 33); d = P(math.cos(a), 0, math.sin(a)); s_ = P(-d[2], 0, d[0]); wet = n % 7 not in (0, 3)
        for m in range(17):
            y = 860 - 92 * m; R = 590 + 34 * math.sin(n * 1.7) + (0 if wet else 44) - 24 * math.exp(-m / 2.0); q = d * R + UP * y; j1 = math.sin(n * 3.1 + m * 1.7)
            if np.linalg.norm(q) > 1090 or np.linalg.norm(q) < 466: continue
            if wet: fill(w, q, W.unit(-d + s_ * 0.12 * j1), UP, (74 + 10 * j1, 8, 90), W.BLUE if (n * 2 + m * 3) % 5 == 0 else WATER, "the water came all the way down", 446, 1130)
            else: fill(w, q, W.unit(-d + s_ * 0.4 * j1 + UP * 0.2 * math.cos(m * 2.0 + n)), W.unit(UP + s_ * 0.2 * j1), (112, 40, 88), W.BLUE if m % 6 == 0 else BRIDE if (m + n) % 8 == 0 else ROCKS, "it was up in the mountains", 446, 1130)
    for n in range(26): a = math.radians(-50 + 280 * n / 25); d = P(math.cos(a), 0, math.sin(a)); [fill(w, d * (640 + 88 * v) + UP * (905 + 20 * v), W.unit(UP + d * 0.2), P(-d[2], 0, d[0]), (82, 24, math.tau * (640 + 88 * v) * (280 / 360) / 26 * 0.88), W.BLUE if n % 5 == 0 else ROCKS if v or n % 7 in (0, 3) else WATER, "it was up in the mountains", 446, 1130) for v in range(2) if np.linalg.norm(d * (640 + 88 * v) + UP * 905) < 1100]
    # it is all spray at the bottom and it just blew away
    for i in range(40): a = i * W.GOLDEN; R = 470 + 250 * ((i * 0.7549) % 1); q = P(math.cos(a) * R, -690 + 240 * ((i * 0.5698) % 1) ** 1.5, math.sin(a) * R); s = 26 + 24 * ((i * 0.618) % 1); (ball(q, P(s, s, s), W.BLUE if i % 3 == 0 else WATER, "it was all spray and it blew away", 24, 11) if np.linalg.norm(q) > 560 and not (q[2] < -330 and abs(q[0]) < 480) else None)
    FY = -760
    for r in range(10): R = 60 + 92 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, W.unit(P(0.2 * math.sin(6 * a + r), 1, 0.2 * math.cos(5 * a))), P(-math.sin(a), 0, math.cos(a)), (86, 8, math.tau * R / k * 0.9), W.BLUE if (n + 2 * r) % 4 == 0 else (ROCKS if (n // 2) % 2 else BRIDE) if r > 7 else BRIDE if (n + r) % 5 == 1 else WATER, "it was all spray and it blew away", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY + 16 * math.sin(5 * a + r), math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    # that is him, he has got a thermometer and it is as long as he is
    c = P(-300, FY + 40, -600); f = W.unit(P(0.6, 0, 0.5)); ball(c - UP * 10, P(110, 40, 90), ROCKS, "he had a thermometer on his honeymoon", 40, 14); man(w, c + UP * 24, UP, f, BRIDE, 1.75, ((1.1, 1.7), (1.0, 1.5)), 0.2, part="he had a thermometer on his honeymoon"); hd(c + UP * 367, 52, f, W.BLUE, ROCKS, "he had a thermometer on his honeymoon", False); q = c + UP * 290 + f * 190; [fill(w, q + UP * 62 * (m - 3.5), W.unit(P(math.cos(b), 0, math.sin(b))), UP, (30, 10, 58), W.BLUE if m % 2 else BRIDE, "he had a thermometer on his honeymoon", 446, 1130) for m in range(9) for b in [math.tau * n / 5 for n in range(5)] for q in [c + UP * 290 + f * 190 + P(math.cos(b), 0, math.sin(b)) * 24]]; ball(q - UP * 270, P(52, 52, 52), ROCKS, "he had a thermometer on his honeymoon", 26, 13)
    # and there she is in the cart, and that one is his friend, he was only going for a walk
    c = P(410, FY + 70, -560); [fill(w, c + P((i - 1.5) * 74, 24 + 70 * (abs(g) > 0), g * 86), P(0, 1 if g == 0 else 0, g), X, (74 if g == 0 else 62, 13, 70), W.BLUE if (i + g) % 3 == 0 else ROCKS, "she was in the cart coming up behind", 446, 1130) for i in range(4) for g in (-1, 0, 1)]; [fill(w, c + P(math.cos(b) * 76, math.sin(b) * 76, g * 116), P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (28, 18, 38), W.BLUE if n % 3 == 0 else ROCKS, "she was in the cart coming up behind", 446, 1130) for g in (-1, 1) for n in range(11) for b in [math.tau * n / 11]]; sit(w, c + UP * 50, W.unit(P(-1, 0, -0.5)), BRIDE, 1.5, ((1.0, 0.9), (1.0, 0.8)), "she was in the cart coming up behind"); hd(c + UP * 234, 42, W.unit(P(-1, 0, -0.5)), W.BLUE, BRIDE, "she was in the cart coming up behind", True); [fill(w, c + UP * (262 - 60 * m) + P(0.8, 0, 0.4) * (60 + 26 * m), W.unit(P(0.9, 0.3, 0.45)), W.unit(P(0.3, -1, 0.15)), (84 + 14 * m, 11, 57), W.BLUE if m % 2 else BRIDE, "she was in the cart coming up behind", 446, 1130) for m in range(4)]
    c = P(90, FY + 20, -770); f = W.unit(P(-0.8, 0, 0.3)); man(w, c, UP, f, ROCKS, 1.35, ((0.8, 2.3), (0.8, 0.5)), 0.4, part="his friend had met them on the road"); hd(c + UP * 265, 40, f, W.BLUE, BRIDE, "his friend had met them on the road", False)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had a thermometer on his honeymoon", "she was in the cart coming up behind", "his friend had met them on the road")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "fall": eye([0, 200, -1950], [0, 40, 0], 66),
    "him": eye([-600, -150, -1800], [-60, -480, -580], 44),
    "above": eye([500, 1500, -1300], [0, 0, 0], 60),
}
PARTS = {"nucleus": "Druse", "membrane": "Climbers", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Backswimmer", "Time", 3), ("Macrochelys", "Mass", 4), ("Manatee", "Charge", 2), ("Mayfly", "Charge", 5), ("Carassius", "Space", 4))]
HIVES = []
