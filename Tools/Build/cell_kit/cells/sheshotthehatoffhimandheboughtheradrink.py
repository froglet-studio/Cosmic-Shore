"""She is only saying hello, she has got a gun but that is for the hats.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheshotthehatoffhimandheboughtheradrink"
SEED = 3885
NAME = "She Drove the Coach and She Shot the Hats Off People"
DESCRIPTION = "It is a coach and she is driving it, she has got trousers on. And she was called Calamity Jane, and that was because if you were rude to her there would be one. And she could swear for ten minutes and not say the same one twice. And she said that she had been a scout for the army, and she had swum over a river with a letter. And she said that the coach was being chased, and the driver had been hit, and she climbed up and took it in, with six people inside. And some of it was true. And there was smallpox in the town, and everybody else had run away, and she went round all of the huts and she looked after them. And that was true. And she had one frock and it was for having her picture taken."
SUBJECT = "Calamity Jane, Martha Jane Cannary, Deadwood stagecoach 1876, buckskins, sharpshooter, nursed miners through smallpox"
ORIGIN = {
    "maker": "a lady with a gun, who was only being friendly",
    "today": "hold your hat on, or do not",
    "needs": "a letter, it is a bit wet",
}
COACH, DUST, JANE = W.TEAMS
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
    # it is the coach, and the core is in the window, and she is on the top
    for s_ in (-1, 1):
        for r in range(11):
            y = -430 + 88 * r; bul = 60 * math.sin(math.pi * (r + 0.5) / 11)
            for i in range(11):
                x = (i - 5) * 98; q = P(x, y, s_ * (420 + bul)); 
                if np.linalg.norm(q) < 462 or (s_ < 0 and abs(x) < 360 and abs(y) < 330): continue
                (fill(w, q, W.unit(P(0, 0.12 * (5 - r) * -1, s_)), X, (81, 9, 91), W.BLUE if r in (3, 8) or (i * 3 + r) % 11 == 0 else JANE if abs(x) > 460 and r % 2 else COACH, "she was driving the coach", 446, 1130) if np.linalg.norm(q) < 1090 else None)
    for e in (-1, 1): [fill(w, P(e * (548 + 40 * math.sin(math.pi * (r + 0.5) / 11)), -430 + 88 * r, (j_ - 3.5) * 100), P(e, 0, 0), UP, (92, 9, 81), W.BLUE if (r + j_) % 6 == 0 else COACH, "she was driving the coach", 446, 1130) for r in range(11) for j_ in range(8) if np.linalg.norm(P(e * 548, -430 + 88 * r, (j_ - 3.5) * 100)) < 1090]
    for m in range(2): R = 400 + 0 * m; [fill(w, P(t_ * 390 if ed_ in (0, 1) else (390 if ed_ == 2 else -390), (350 if ed_ == 0 else -350) if ed_ in (0, 1) else t_ * 350, -500 - 24 * m), -Z, X if ed_ in (0, 1) else UP, (34, 17, 84), W.BLUE if m else JANE, "there were six people inside", 446, 1130) for ed_ in range(4) for t_ in [(j_ - 3.5) / 4 for j_ in range(8)] if m == 0]
    for i in range(12): [fill(w, P((i - 5.5) * 94, 556 + 20 * math.cos((i - 5.5) * 0.5), (j_ - 3.5) * 100), UP, X, (92, 11, 87), W.BLUE if (i + j_) % 5 == 0 else JANE if j_ in (0, 7) else COACH, "she was on the top of it", 446, 1130) for j_ in range(8)]
    for i in range(9): x = -380 + 95 * i; ball(P(x, 620 + 14 * (i % 2), 180), P(46, 40, 60), (DUST, JANE, W.BLUE)[i % 3], "there were some bags", 32, 11)
    # it has got big wheels
    for (x, z, R) in ((-470, -560, 190), (480, -560, 215), (-470, 560, 190), (480, 560, 215)):
        c = P(x, -640 + (R - 190), z); k = 22; [fill(w, c + P(math.cos(b), math.sin(b), 0) * R, P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (34, 26, math.tau * R / k * 0.9), W.BLUE if n % 4 == 0 else JANE, "it was being chased", 446, 1130) for n in range(k) for b in [math.tau * n / k] if np.linalg.norm(c + P(math.cos(b), math.sin(b), 0) * R) < 1105]; [rod(c + P(math.cos(b), math.sin(b), 0) * 34, c + P(math.cos(b), math.sin(b), 0) * (R - 24), 17, COACH, "it was being chased", 56) for b in [math.tau * n / 9 for n in range(9)]]; ball(c, P(30, 30, 30), W.BLUE, "it was being chased", 20, 11)
    # that is Jane, and she is only saying hello
    c = P(-190, 572, -220); f = W.unit(P(-0.8, 0, -0.6)); man(w, c, UP, f, JANE, 1.75, ((1.25, 2.1), (1.1, 1.0)), 0.5, part="she was called Calamity Jane"); hd(c + UP * 343, 50, f, W.BLUE, DUST, "she was called Calamity Jane", True); [fill(w, c + UP * 384 + P(math.cos(b), 0, math.sin(b)) * R, UP, P(-math.sin(b), 0, math.cos(b)), (34, 13, math.tau * R / k * 0.88), W.BLUE if R > 80 and n % 3 == 0 else JANE, "she was called Calamity Jane", 446, 1130) for (R, k) in ((56, 10), (92, 15)) for n in range(k) for b in [math.tau * n / k]]; [fill(w, c + UP * (408 + 24 * m) + P(math.cos(b), 0, math.sin(b)) * (46 - 8 * m), P(math.cos(b), 0, math.sin(b)), UP, (30, 11, 23), JANE, "she was called Calamity Jane", 446, 1130) for m in range(2) for b in [math.tau * n / 8 for n in range(8)]]
    q = c + UP * 300 + f * 150; rod(q, q + f * 190 + UP * 60, 21, W.BLUE, "she shot the hats off people", 46); e_ = q + f * 210 + UP * 66; [fill(w, e_ + W.unit(P(math.cos(b), math.sin(b), 0)) * 46, -Z, P(math.cos(b), math.sin(b), 0), (15, 13, 44), DUST, "she shot the hats off people", 446, 1130) for b in [math.tau * n / 7 for n in range(7)] if np.linalg.norm(e_) < 1040]
    # that is his hat, it has come off
    for i in range(3): c = P(-700 + 60 * i, 180 - 330 * i, -420 - 90 * i); [fill(w, c + P(math.cos(b) * R, 0, math.sin(b) * R), W.unit(P(0.3, 1, -0.2)), P(-math.sin(b), 0, math.cos(b)), (30, 13, math.tau * R / k * 0.86), DUST if i % 2 else COACH, "she shot the hats off people", 446, 1130) for (R, k) in ((44, 8), (76, 13)) for n in range(k) for b in [math.tau * n / k]]; [fill(w, c + UP * 30 + P(math.cos(b) * 34, 0, math.sin(b) * 34), P(math.cos(b), 0, math.sin(b)), UP, (24, 11, 40), W.BLUE if n % 3 == 0 else DUST, "she shot the hats off people", 446, 1130) for n in range(7) for b in [math.tau * n / 7]]
    # it was all dusty and it was going ever so fast
    FY = -858
    for r in range(8):
        for i in range(17): x, z = -768 + 96 * i, -640 + 96 * r; q = P(x, FY + 9 * math.sin(i + 2 * r), z); (fill(w, q, W.unit(P(0.1 * math.sin(i * 2), 1, 0)), X, (89, 10, 89), W.BLUE if (i + 2 * r) % 6 == 0 else DUST, "it was all dusty", 446, 1130) if np.linalg.norm(q) < 1115 else None)
    for i in range(26): a = i * W.GOLDEN; q = P(560 + 330 * ((i * 0.7549) % 1), -780 + 420 * ((i * 0.618) % 1) ** 2, -500 + 1000 * ((i * 0.5698) % 1)); (ball(q, P(1, 0.8, 1) * (24 + 34 * ((i * 0.37) % 1)), W.BLUE if i % 4 == 0 else DUST, "it was all dusty", 24, 9) if 700 < np.linalg.norm(q) < 1020 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she was called Calamity Jane", "she shot the hats off people", "there were some bags", "it was being chased")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "coach": eye([0, 200, -1950], [0, 20, 0], 66),
    "jane": eye([-600, 900, -1350], [-240, 780, -230], 42),
    "wheels": eye([-1000, -300, -1400], [-150, -300, -300], 54),
}
PARTS = {"nucleus": "Lightship", "membrane": "Cartwheels", "cytoplasm": ("Star", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.43},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dimetrodon", "Mass", 2), ("Leopard", "Charge", 1), ("Mudskipper", "Time", 4), ("Sunbittern", "Space", 4), ("Tyrannosaurus", "Mass", 2))]
HIVES = []
