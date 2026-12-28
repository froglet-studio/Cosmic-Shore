"""It is a ship and she has been on this one before.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewentbackforhertoothbrush"
SEED = 3451
NAME = "That Was the Third One and She Was Still Doing the Tea"
DESCRIPTION = "She did the tea, on the boats, she was a stewardess. And they had got three big ones, and they were all the same. And she was on the first one, and a warship ran into the side of it. And it did not sink. And they said, that is lucky. And there was a new one, so she went on that. And it was so new that you could smell the paint. And it was the middle of the night, and there was a sort of bump. And they put her in a boat to show the other ladies how you did it. And somebody gave her a baby to hold. And she held it all night, and somebody came running up in the morning and took it off her and did not say thank you. And the thing that she missed most was her toothbrush. And there was a war on, and she was a nurse. And she was on the third one. And there was a bang. And she thought, I am not doing that again without my toothbrush. And she went back down and got it. And then she had to jump, and it was a good job she had got a lot of hair. And after that she went back to work. And it was on the boats. And she did it until she was sixty-two."
SUBJECT = "Violet Jessop, stewardess and nurse, survived all three Olympic class liners of the White Star Line: the Olympic's collision with HMS Hawke in 1911, the Titanic in 1912, the hospital ship Britannic in 1916."
ORIGIN = {
    "maker": "the same people who made the other two",
    "today": "it has started to lean over a bit",
    "needs": "to be on the way to somewhere, just once",
}
SHIP, FUNNEL, SEA = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    tl = math.radians(13); hx = P(math.cos(tl), -math.sin(tl), 0); hy = P(math.sin(tl), math.cos(tl), 0)      # it had started to lean over
    for i in range(-13, 14):
        for j in range(-6, 8):
            q = hx * (i * 78 + 39 * (j % 2)) + hy * (j * 76 + 20); z = -400 + 0.00018 * (i * 78) ** 2 + (0.0007 * (j * 76) ** 2 if j < 0 else 0); p = q + Z * z
            if math.hypot(p[0], p[1]) < 468 or j == 7 and i % 3 == 0 or not 452 < np.linalg.norm(p) < 1090: continue
            fill(w, p, W.unit(P(0.00036 * i * 78, 0.0014 * min(0, j) * 76, -1)), hx, (73, 26, 75), W.BLUE if j == 5 or (j == 3 and i % 2 == 0) else FUNNEL if j == 6 else SEA if j < -4 else SHIP, "they were all the same", 446, 1130)
    for r in range(3): R = 446 + 44 * r; k = 40 + 4 * r; [fill(w, P(math.cos(a) * R, math.sin(a) * R, -450 - 50 * (r == 1)), W.unit(P(0.3 * (r - 1) * math.cos(a), 0.3 * (r - 1) * math.sin(a), -1)), P(-math.sin(a), math.cos(a), 0), (40, 34, math.tau * R / k * 0.93), FUNNEL if r == 1 and i % 5 else W.BLUE, "she did the tea, on the boats", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)])]
    for n in range(12): a = math.tau * n / 12; ball(P(math.cos(a) * 490, math.sin(a) * 490, -540), 23, SHIP, "she did the tea, on the boats", 14, 11)
    for n in range(4):                                                        # four funnels, and they had got three of those
        b = hx * (-560 + 350 * n) + hy * 560 + Z * -60
        for h in range(6):
            for i in range(12): a = math.tau * i / 12; p = b + hy * 74 * h + (hx * math.cos(a) + Z * math.sin(a)) * 104; fill(w, p, hx * math.cos(a) + Z * math.sin(a), hy, (52, 18, 71), SEA if h == 5 else W.BLUE if h == 4 and i % 2 else FUNNEL, "they had got three big ones", 446, 1130) if np.linalg.norm(p) < 1095 else None
        [ball(b + hy * (500 + 70 * m) + hx * (40 + 60 * m), 40 + 12 * m, W.BLUE if m else SEA, "they had got three big ones", 28, 11) for m in range(2) if np.linalg.norm(b + hy * (500 + 70 * m) + hx * (40 + 60 * m)) < 1040]
    for g in (-1, 1): dv = hx * (150 + 280 * g) + hy * -470 + Z * -560; tube(w, [hx * (150 + 280 * g) + hy * -330 + Z * -470, hx * (150 + 280 * g) + hy * -270 + Z * -580, dv + Z * -60 + P(0, 120, 0)], [22, 20, 16], FUNNEL, "they put her in a boat", 7, 40, lambda t, k: W.BLUE if k == 1 else FUNNEL); rod(dv + P(0, 110, -60), P(110 + 250 * g, -760, -640), 11, W.BLUE, "they put her in a boat", 46, 3)
    bt = P(110, -830, -640)
    for x in range(-6, 7): q = 1 - (x / 6.8) ** 2; [fill(w, bt + P(54 * x, 0.8 * x * x + 40 * h, v * 84 * math.sqrt(q) * (0.7 + 0.15 * h)), P(0, -0.35, v), X, (39, 13, 52), W.BLUE if h == 2 else SHIP if h else FUNNEL, "they put her in a boat", 446, 1130) for h in range(3) for v in (-1, 1)]
    vj = bt + P(-40, 40, 0); man(w, vj, UP, W.unit(P(0.2, 0, -1)), W.BLUE, 1.7, ((1.2, 1.2), (1.2, 2.1)), 0.1, hat=SHIP, part="somebody gave her a baby to hold"); ball(vj + P(-36, 170, -74), (46, 28, 28), FUNNEL, "somebody gave her a baby to hold", 17, 11); ball(vj + P(-80, 184, -78), 20, W.BLUE, "somebody gave her a baby to hold", 12, 10)
    for n, x in enumerate((-230, 130, 240)): man(w, bt + P(x, 40, 0), UP, W.unit(P(-0.4 * np.sign(x), 0, -1)), (SHIP, FUNNEL, SEA)[n], 1.3, ((1.0, 0.7), (1.0, 0.8)), 0.1, hat=W.BLUE, part="to show the other ladies how you did it")
    tb = P(-640, -520, -480); td = W.unit(P(0.35, 1, -0.05)); tube(w, [tb, tb + td * 220, tb + td * 440], [30, 26, 34], FUNNEL, "the thing that she missed most", 8, 48, lambda t, k: W.BLUE if k == 2 else FUNNEL); [fill(w, tb + td * (330 + 34 * m) + P(-64, 22, -10 + 26 * v), P(0.3, 0, -1) if v else P(0.3, 0, -1), P(-1, 0.35, 0), (28, 20, 88), W.BLUE if m % 3 == 1 else SEA, "the thing that she missed most", 446, 1130) for m in range(5) for v in (-1, 1)]
    for x in range(-13, 14):                                                  # and there was a sort of bump
        for z in range(-12, 13): h_ = math.sin(x * 0.5 + 0.8 * math.sin(z * 0.6)); p = P(x * 84, -930 + 30 * h_, z * 84); fill(w, p, UP + P(-0.2 * math.cos(x * 0.5), 0, 0), X, (81, 20, 81), W.BLUE if h_ > 0.93 else SEA, "it was the middle of the night", 446, 1130) if np.linalg.norm(p) < 1110 else None
    for n in range(9): a = math.radians(14 + 19 * n); c = P(math.cos(a) * 760, -820, math.sin(a) * 760); [fill(w, c + P(40 * math.sin(m * 3 + n), 110 * m, 40 * math.cos(m * 2 + n)), W.unit(P(math.sin(n * 2 + m), 0.5, math.cos(n + 2 * m))), P(math.cos(n + m), 0.3, 0), (190 - 44 * m, 90, 170 - 40 * m), W.BLUE if m == 2 or n % 3 == 0 else SEA, "a sort of bump", 446, 1130) for m in range(2 + n % 3) if np.linalg.norm(c + UP * 110 * m) < 1000]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "somebody gave her a baby to hold", "the thing that she missed most", "to show the other ladies how you did it", "they put her in a boat", "she did the tea, on the boats")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boat": eye([140, -480, -1680], [60, -560, 0], 62),
    "brush": eye([-960, -80, -1240], [-160, -80, 0], 78),
    "funnels": eye([520, 900, -1060], [0, 160, 0], 82),
}
PARTS = {"nucleus": "Crockery", "membrane": "Toytheatre", "cytoplasm": ("Cork", "even"), "sky": "Portholes"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 2), ("Crab", "Mass", 3))]
HIVES = []
