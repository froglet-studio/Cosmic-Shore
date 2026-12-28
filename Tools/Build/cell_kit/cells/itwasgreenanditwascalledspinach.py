"""It is in her handbag and it has got a name.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasgreenanditwascalledspinach"
SEED = 3867
NAME = "She Had a Snake in Her Bag and She Brought It to Parties"
DESCRIPTION = "It is a snake and it is quite a small one. And her dad was the president. And she used to take it to parties, and she had it round her arm or it was in her bag, and she would get it out in the middle of the pudding. And it was called Emily Spinach, because it was green, and because she had got a very thin aunt. And she slid down the stairs on a tea tray. And she went up on the roof to have a cigarette, because her dad had said not under my roof. And somebody came to see him about something and she kept coming in. And he said, I can look after the country, or I can look after Alice, I cannot do both."
SUBJECT = "Alice Roosevelt Longworth and her garter snake Emily Spinach in the White House, Theodore Roosevelt's daughter, smoking on the roof, tea tray down the stairs"
ORIGIN = {
    "maker": "Alice, whose dad was the president",
    "today": "this is Emily, say hello",
    "needs": "a very small mouse, it is for later",
}
SNAKE, PARTY, HOUSE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it is green and it is very friendly, and it goes round three times
    pts = []; rad = []
    for i in range(76):
        t = i / 75; a = math.radians(-60) + math.tau * 2.75 * t; y = -330 + 760 * t; R = 560 + 40 * math.sin(3 * a) - 60 * max(0, t - 0.8) / 0.2; pts.append(P(math.cos(a) * R, y, math.sin(a) * R)); rad.append(20 + 62 * math.sin(math.pi * min(1, 0.06 + 0.98 * t)) ** 0.6 * (1 if t < 0.85 else 0.92))
    e_ = pts[-1]; pts += [e_ + P(60, 60, -90), P(90, 640, -470), P(-60, 700, -560)]; rad += [54, 50, 48]
    tube(w, pts, rad, SNAKE, "she had it round her arm", 11, 54, lambda t, k: W.BLUE if (int(t * 90) % 6 == 0) else HOUSE if (int(t * 90) + 0) % 6 == 3 and k % 3 else SNAKE)
    h = P(-140, 700, -640); f = W.unit(P(-0.75, -0.18, -0.65)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
    for r in range(8):
        ph = -1.3 + 2.6 * r / 7; k = max(6, round(math.tau * 88 * math.cos(ph) / 32)); [fill(w, h + f * 128 * math.sin(ph) + (s_ * math.cos(b) * 98 + u_ * math.sin(b) * 62) * math.cos(ph), W.unit(f * math.sin(ph) * 0.7 + (s_ * math.cos(b) / 98 + u_ * math.sin(b) / 62) * 80 * math.cos(ph)), W.unit(-s_ * math.sin(b) * 98 + u_ * math.cos(b) * 62), (40, 11, math.tau * 80 * math.cos(ph) / k * 0.88), W.BLUE if r == 6 and n % 2 else SNAKE, "it was called Emily Spinach", 446, 1130) for n in range(k) for b in [math.tau * n / k]]
    for e in (-1, 1): ball(h + f * 52 + s_ * e * 84 + u_ * 44, P(24, 24, 24), PARTY, "it was called Emily Spinach", 17, 10); [fill(w, h + f * (190 + 44 * m) + s_ * e * 13 * max(0, m - 1) - u_ * 14, u_, W.unit(f + s_ * e * (0.5 if m > 1 else 0)), (13, 13, 40), PARTY, "it was called Emily Spinach", 446, 1130) for m in range(4) if e > 0 or m > 1]
    # they were in the middle of the pudding
    FY = -700
    for r in range(4):
        R = 90 + 88 * r; k = max(7, round(math.tau * R / 84)); [fill(w, P(math.cos(a) * R, FY, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (81, 11, math.tau * R / k * 0.9), W.BLUE if n % 5 == 0 else HOUSE if r % 2 else PARTY, "it was in the middle of the pudding", 446, 1130) for n in range(k) for a in [math.tau * n / k]]
    for n in range(34): a = math.tau * n / 34; fill(w, P(math.cos(a) * 402, FY - 48, math.sin(a) * 402), P(math.cos(a), 0, math.sin(a)), UP, (66, 9, 78), W.BLUE if n % 2 else HOUSE, "it was in the middle of the pudding", 446, 1130)
    for m in range(6): R = 124 * math.sqrt(1 - (m / 6.4) ** 2); k = max(6, round(math.tau * R / 40)); [fill(w, P(math.cos(a) * R, FY + 22 + 24 * m, -190 + math.sin(a) * R), W.unit(P(math.cos(a), 0.15 * m, math.sin(a))), UP, (math.tau * R / k * 0.88, 13, 22), PARTY if m % 2 else W.BLUE, "it was in the middle of the pudding", 446, 1130) for n in range(k) for a in [math.tau * n / k] if np.linalg.norm(P(math.cos(a) * R, FY + 22 + 24 * m, -190 + math.sin(a) * R)) > 455]
    for i in range(6): a = math.tau * (i + 0.5) / 6; c = P(math.cos(a) * 320, FY + 10, math.sin(a) * 320); rod(c, c + UP * 100, 14, HOUSE, "there were candles", 48); fill(w, c + UP * 126, P(math.cos(a), 0, math.sin(a)), UP, (17, 13, 34), PARTY, "there were candles", 446, 1130)
    for i in range(11):
        a = math.radians(-172 + 32.7 * i); c = P(math.cos(a) * 545, -842, math.sin(a) * 545); f = W.unit(P(-c[0], 0, -c[2])); C = (PARTY, HOUSE)[i % 2]; b_ = a - math.radians(-90)
        if abs(math.degrees(a) + 90) < 14: continue
        sit(w, c + UP * 22, f, C, 1.25, ((0.35, 2.5), (0.6, 2.4)), "they all put their hands up"); hd(c + UP * 178, 34, f, W.BLUE, C, "they all put their hands up", i % 3 == 0)
    for r in range(4): R = 470 + 78 * r; k = round(math.tau * R / 96); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (73, 10, math.tau * R / k * 0.9), W.BLUE if (n + r) % 6 == 0 else HOUSE if (n // 2 + r) % 2 else PARTY, "it was a very big house", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, -862, math.sin(a) * R)] if np.linalg.norm(q) < 1115]
    # and there is the lady, she has only come to say hello
    c = P(20, -852, -650); f = -Z; man(w, c, UP, f, SNAKE, 1.45, ((0.6, 2.3), (0.9, 0.7)), 0.0, part="she was called Alice"); hd(c + UP * 284, 42, W.unit(P(-0.3, 0, -1)), W.BLUE, HOUSE, "she was called Alice", True); [fill(w, c + UP * (26 + 40 * m) + P(math.cos(b), 0, math.sin(b)) * (106 - 18 * m), W.unit(P(math.cos(b), 0.45, math.sin(b))), UP, (math.tau * (106 - 18 * m) / 11 * 0.88, 10, 39), W.BLUE if m in (0, 2) and n % 2 else SNAKE, "she was called Alice", 446, 1130) for m in range(4) for n in range(11) for b in [math.tau * n / 11]]; [fill(w, c + UP * 330 + P(math.cos(b), 0, math.sin(b)) * R, UP, P(-math.sin(b), 0, math.cos(b)), (30, 13, math.tau * R / 14 * 0.88), PARTY, "she was called Alice", 446, 1130) for R in (50, 82) for b in [math.tau * n / 14 for n in range(14)]]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was called Emily Spinach", "she was called Alice", "they all put their hands up", "it was in the middle of the pudding")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "snake": eye([0, 150, -1950], [0, 30, 0], 66),
    "face": eye([-900, 560, -1500], [-150, 660, -550], 40),
    "alice": eye([250, -450, -1700], [0, -720, -350], 46),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Chandeliers", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silverfish", "Mass", 5), ("Mouse", "Time", 3), ("Dryocopus", "Charge", 4), ("Dachshund", "Space", 4), ("Musca", "Charge", 4))]
HIVES = []
