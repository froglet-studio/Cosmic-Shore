"""She is a he. Nobody looked, and then it was too late.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hefollowedthecarpenterandhewalkedontherail"
SEED = 3947
NAME = "They Called Him Mrs and He Went Along the Edge of the Ship"
DESCRIPTION = "It is a cat and he is called Mrs Chippy. And he belonged to the carpenter, and he went everywhere after him, like a wife, so that was what they called him. And then it turned out. And they were going to the South Pole, and the ship got stuck in the ice. And he walked along the top of the dogs' houses, just out of reach, and they went mad. And he went out of the window one night, in the dark, and he fell in the sea. And somebody heard him. And they turned the whole ship round, and they got him out with a net. And he could walk along the rail when it was rough. And I am not telling you the end. And there is a statue of him, he is lying down on the carpenter's grave."
SUBJECT = "Mrs Chippy, the carpenter Harry McNish's cat, Shackleton's Endurance, 1914 to 1915, tabby tom, ran along the ship's rail"
ORIGIN = {
    "maker": "a carpenter, he has got him in his jumper",
    "today": "she is a he, well, nobody looked",
    "needs": "a bit of seal, it is very nice",
}
CHIPPY, ICE, SHIP = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it is the ship, and it is stuck in the ice, and the core is the light in the hold
    HY = -330
    hw = lambda z: 520 * max(0.0, 1 - (abs(z) / 1010) ** 2.6) ** 0.5
    for i in range(21):
        z = (i - 10) * 96
        for m in range(6):
            y = HY + 84 * m; flare = 0.80 + 0.04 * m + 0.018 * m * m
            for e in (-1, 1):
                x = e * hw(z) * flare; q = P(x, y, z * (0.94 + 0.012 * m))
                if np.linalg.norm(q) < 470 or np.linalg.norm(q) > 1095 or hw(z) < 60 or (z < -250 and abs(x) < 330 and 0 < m < 5 and False): continue
                sl = (hw(z + 40) - hw(z - 40)) / 80 * flare; fill(w, q, W.unit(P(e, -0.35, -sl)), W.unit(P(e * sl, 0, 1)), (81, 14, 91 * math.hypot(1, min(1.6, abs(sl)))), W.BLUE if (2 * i + 3 * m) % 9 == 0 else CHIPPY if m == 4 else SHIP, "the ship had got stuck in the ice", 446, 1130)
    # that is the rail, and he is walking on it, and it was rough
    for i in range(23): z = (i - 11) * 86; [ (fill(w, P(e * (hw(z) * 1.40 + 6), HY + 610, z), UP, W.unit(P(-e * (hw(z - 40) - hw(z + 40)) / 80 * 1.4 * 1, 0, 1)), (32, 22, 82), W.BLUE if i % 5 == 0 else SHIP, "he could walk along the rail when it was rough", 446, 1130), rod(P(e * (hw(z) * 1.38), HY + 490, z), P(e * (hw(z) * 1.40), HY + 592, z), 14, W.BLUE, "he could walk along the rail when it was rough", 50) if i % 2 else None) for e in (-1, 1) if hw(z) > 90 and np.linalg.norm(P(hw(z) * 1.4, HY + 610, z)) < 1085]
    c = P(-hw(-420) * 1.40 - 10, HY + 640, -420); f = W.unit(P(0.22, 0.0, -1)); s_ = P(-f[2], 0, f[0]); PC = "that is Mrs Chippy and he is a boy"
    tube(w, [c - f * 170 + UP * 130, c + UP * 142, c + f * 130 + UP * 132], [72, 78, 70], CHIPPY, PC, 11, 48, lambda t, k: W.BLUE if k % 2 else CHIPPY); [tube(w, [c + f * a_ + s_ * b_ + UP * 80, c + f * (a_ + d_) + s_ * 8 * (1 if b_ > 0 else -1) + UP * 14], [28, 22], CHIPPY, PC, 6, 36, lambda t, k: W.BLUE if k else CHIPPY) for (a_, b_, d_) in ((130, 40, 50), (110, -40, -40), (-130, 40, 40), (-150, -40, -40))]
    h = c + f * 220 + UP * 205; ball(h, P(74, 66, 68), CHIPPY, PC, 34, 13); [fill(w, h + s_ * e * (46 + 3 * m) + UP * (64 + 28 * m), W.unit(-f + UP * 0.2), UP, (46 - 22 * m, 17, 34), W.BLUE if m else CHIPPY, PC, 446, 1130) for e in (-1, 1) for m in range(2)]; [ball(h + f * 60 + s_ * e * 28 + UP * 14, P(14, 16, 12), ICE, PC, 14, 11) for e in (-1, 1)]; [fill(w, h + f * 66 + s_ * e * (50 + 26 * m) - UP * (12 + 6 * m * g), UP, W.unit(s_ * e), (12, 12, 30), W.BLUE, PC, 446, 1130) for e in (-1, 1) for m in range(2) for g in (0,)]
    tube(w, [c - f * 170 + UP * 150, c - f * 240 + UP * 240, c - f * 230 + UP * 350, c - f * 270 + UP * 440], [30, 28, 26, 20], CHIPPY, PC, 7, 40, lambda t, k: W.BLUE if k % 2 else CHIPPY)
    # those are the masts, and it is all ropes, and there is ice on them
    for z in (-560, 0, 560):
        y0 = HY + 440 if z else 480; [fill(w, P(0, y0 + 92 * m, z) + P(math.cos(b), 0, math.sin(b)) * 30, P(math.cos(b), 0, math.sin(b)), UP, (34, 13, 86), W.BLUE if m % 4 == 3 else SHIP, "it had got three masts and they were all icy", 446, 1130) for m in range(9) for b in [math.tau * n / 5 for n in range(5)] if 474 < np.linalg.norm(P(0, y0 + 92 * m, z)) < 1080]
        for (yy, L) in ((620, 330), (820, 240)): [fill(w, P((n - 3) * L / 3.2, yy - 12 * abs(n - 3) * 0.4, z - 46), UP, X, (24, 24, L / 3.2 * 0.92), W.BLUE if n % 3 == 0 else SHIP, "it had got three masts and they were all icy", 446, 1130) for n in range(7) if np.linalg.norm(P((n - 3) * L / 3.2, yy, z)) < 1085]; [fill(w, P((n - 3) * L / 3.2, yy - 46 - 10 * (n % 2), z - 46), W.unit(P(0, 0.1, -1)), UP, (20, 12, 40 + 16 * (n % 3)), ICE, "it had got three masts and they were all icy", 446, 1130) for n in range(7) if np.linalg.norm(P((n - 3) * L / 3.2, yy, z)) < 1075]
    # those are the dogs, in their houses, and he is just out of reach
    IY = HY - 60; 
    for i in range(6):
        a = math.radians(-168 + 15 * i); c = P(math.cos(a) * 900, IY + 60, math.sin(a) * 900); f = W.unit(P(-c[0], 0, -c[2])); s_ = P(-f[2], 0, f[0]); [fill(w, c + s_ * e * 44 + UP * 74, W.unit(s_ * e + UP * 0.9), f, (92, 14, 88), W.BLUE if e > 0 else SHIP, "he went along just out of reach and they went mad", 446, 1130) for e in (-1, 1)]; [fill(w, c + s_ * e * 74, s_ * e, f, (76, 13, 86), SHIP, "he went along just out of reach and they went mad", 446, 1130) for e in (-1, 1)]; ball(c + f * 70 + UP * 10, P(36, 36, 36), W.BLUE if i % 2 else SHIP, "he went along just out of reach and they went mad", 24, 12); [fill(w, c + f * 70 + s_ * e * 24 + UP * 52, f, UP, (20, 12, 30), ICE, "he went along just out of reach and they went mad", 446, 1130) for e in (-1, 1)]
    # it is all ice, and it is all lumps
    for r in range(4, 12):
        R = 60 + 88 * r; k = max(6, round(math.tau * R / 96))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R, IY + 24 * math.sin(n * 2.3 + r * 1.7), math.sin(a) * R); j1 = math.sin(n * 3.7 + r)
            if abs(q[0]) < hw(q[2]) * 0.86 + 20 or np.linalg.norm(q) > 1108 or np.linalg.norm(q) < 474: continue
            fill(w, q, W.unit(P(0.24 * j1, 1, 0.24 * math.cos(n * 1.9))), W.unit(P(-math.sin(a), 0, math.cos(a))), (82, 24, math.tau * R / k * 0.86), W.BLUE if (n + r) % 4 == 0 else ICE, "and it was ice as far as you could see", 446, 1130)
            if (n * 5 + r) % 13 == 0 and R > 620: fill(w, q + UP * 74, W.unit(P(j1, 0.3, math.cos(n))), W.unit(P(0.2, 1, 0.1 * j1)), (62, 34, 108), W.BLUE if n % 3 == 0 else ICE, "and it was ice as far as you could see", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is Mrs Chippy and he is a boy", "he went along just out of reach and they went mad", "he could walk along the rail when it was rough")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ship": eye([0, 600, -1900], [0, 20, 0], 68),
    "cat": eye([-900, 620, -1850], [-560, 440, -400], 38),
    "side": eye([-1900, 500, -300], [0, 0, 0], 62),
}
PARTS = {"nucleus": "Lightship", "membrane": "Icicles", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SlipperLobster", "Time", 4), ("Amblyrhynchus", "Space", 4), ("Hammerhead", "Mass", 2), ("Cotylorhiza", "Charge", 4), ("BoxJelly", "Time", 4))]
HIVES = []
