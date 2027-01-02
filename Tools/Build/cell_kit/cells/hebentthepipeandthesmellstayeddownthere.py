"""It is only a bend. Do not laugh, it is ever so good.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hebentthepipeandthesmellstayeddownthere"
SEED = 3936
NAME = "He Mended Clocks and He Thought of the Bend in the Pipe"
DESCRIPTION = "It is a pipe and it goes down, and then it goes up, and then it goes down again. And you used to have one that went straight down to the drain, and so the smell came straight up, and you could not have it in the house, well, you could, but you would not want to. And there was a man who mended clocks and did organs. And he bent it. And that is all, he bent it. And so there is always a bit of water sitting there, in the bottom of the bend, and the smell cannot get past. And everybody in the world has got one, and it is under your sink as well. And you can look, it is there. And nobody knows what he was called."
SUBJECT = "Alexander Cumming, watchmaker, 1775 patent for the S-bend S-trap water closet, water seal keeps sewer gas out"
ORIGIN = {
    "maker": "a man who mends clocks, he has got a pipe",
    "today": "pull the chain, it is all right, it does not smell",
    "needs": "nothing, not in here",
}
CLOCK, PIPE, WATER = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it is the bend, and it is the whole thing, and the core is the bit of water that always stops there
    pts = [P(-640, 900, 60), P(-650, 560, 40), P(-640, 200, 20), P(-560, -240, 0), P(-300, -520, 0), P(30, -590, 0), P(330, -480, 0), P(560, -200, 0), P(620, 120, 0), P(690, 430, 0), P(850, 560, 40), P(980, 400, 60), P(1000, 180, 80)]
    tube(w, pts, [205, 200, 195, 195, 195, 195, 195, 190, 180, 165, 150, 140, 135], PIPE, "it goes down and then up and then down again", 19, 74, lambda t, k: W.BLUE if k % 9 == 4 else CLOCK if k % 9 == 5 else PIPE, th=13)
    # that is the water, and it is sitting there and it is not doing anything
    for r in range(6): R = 60 + 74 * r; k = max(6, round(math.tau * R / 84)); [fill(w, q, W.unit(P(0.18 * math.sin(R / 30), 1, 0.12 * math.cos(3 * a))), P(-math.sin(a), 0, math.cos(a)), (72, 12, math.tau * R / k * 0.9), W.BLUE if (n + r) % 3 == 0 else WATER, "there is always a bit of water sitting there", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, 442 + 7 * math.sin(R / 30), math.sin(a) * R)] if np.linalg.norm(q) > 446]
    for n in range(26):
        b = math.radians(192 + 156 * n / 25)
        for v in range(5): z = (v - 2) * 88; R = 478 - 0.0006 * z * z; q = P(math.cos(b) * R, math.sin(b) * R * 0.98, z); (fill(w, q * (482 / np.linalg.norm(q) if np.linalg.norm(q) < 482 else 1), -W.unit(q), Z, (math.radians(156 / 25) * R * 0.9, 9, 80), W.BLUE if (2 * n + v) % 7 == 0 else WATER, "there is always a bit of water sitting there", 446, 1130) if abs(z) < 200 else None)
    # that is the smell, and it is down there, and it cannot get past
    for i in range(16): t = (i * 0.618) % 1; a = i * W.GOLDEN; q = P(860 + 90 * math.cos(a), 40 - 560 * t, 60 + 110 * math.sin(a) - 200 * t); s = 38 + 24 * t; (ball(q, P(s, s * 0.7, s), W.BLUE if i % 4 == 0 else WATER, "the smell stopped down there and it could not get past", 26, 11) if np.linalg.norm(q) < 1040 else None)
    # there is the seat, and there is a chain, and there is a tank up there
    c = P(-640, 960, 60)
    # that is him, and he mended clocks, and that is one, and he has bent a pipe
    FY = -800; c = P(-420, FY + 14, -480); f = W.unit(P(0.6, 0, -0.5)); man(w, c, UP, f, CLOCK, 1.75, ((1.1, 1.7), (1.0, 1.4)), 0.2, part="he was only the man who mended the clocks"); hd(c + UP * 343, 50, f, W.BLUE, PIPE, "he was only the man who mended the clocks", False); q = c + UP * 270 + f * 170; [fill(w, q + (X * math.cos(b) + UP * math.sin(b)) * 62, X * math.cos(b) + UP * math.sin(b), W.unit(UP * math.cos(b) - X * math.sin(b)), (27, 30, 40), W.BLUE if n % 3 == 0 else PIPE, "he was only the man who mended the clocks", 446, 1130) for n in range(6) for b in [math.pi + math.pi * n / 5]]
    c = P(380, FY + 330, -560); [fill(w, c + (X * math.cos(b) + UP * math.sin(b)) * R, -Z, X * math.cos(b) + UP * math.sin(b), (math.tau * R / k * 0.88, 17, 56), W.BLUE if R < 100 or (R > 150 and n % 3 == 0) else CLOCK, "and that is one of his clocks", 446, 1130) for (R, k) in ((30, 4), (92, 9), (154, 15)) for n in range(k) for b in [math.tau * n / k]]
    for (b, L) in ((1.9, 92), (0.5, 128)): rod(c - Z * 30, c - Z * 30 + (X * math.cos(b) + UP * math.sin(b)) * L, 17, WATER, "and that is one of his clocks", 50)
    [fill(w, c + P(ox * 98, -200 - 82 * m, oz * 60), P(ox, 0, oz), UP, (110 if ox else 178, 17, 76), W.BLUE if m == 1 else CLOCK, "and that is one of his clocks", 446, 1130) for m in range(3) for (ox, oz) in ((1, 0), (-1, 0), (0, 1), (0, -1)) if ox or True]; [fill(w, c + P(-76 + 76 * i, 196 + 40 * (i == 1), 0), W.unit(P(0.6 * (i - 1), 1, 0)), Z, (72, 24, 92), CLOCK if i != 1 else W.BLUE, "and that is one of his clocks", 446, 1130) for i in range(3)]
    for r in range(10): R = 60 + 92 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (86, 13, math.tau * R / k * 0.9), W.BLUE if (n + r) % 6 == 0 else CLOCK if (n + r) % 2 else WATER, "there is one under your sink as well", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was only the man who mended the clocks", "and that is one of his clocks", "there is always a bit of water sitting there")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bend": eye([0, 250, -1950], [100, 20, 0], 70),
    "him": eye([0, -200, -1850], [-20, -560, -500], 48),
    "above": eye([-700, 1500, -1150], [0, 0, 0], 60),
}
PARTS = {"nucleus": "Druse", "membrane": "Climbers", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Carassius", "Charge", 4), ("FlyingFrog", "Space", 3), ("Waterscorpion", "Time", 4), ("Podiceps", "Mass", 4), ("Tadpole", "Mass", 4))]
HIVES = []
