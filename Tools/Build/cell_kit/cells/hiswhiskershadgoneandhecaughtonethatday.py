"""That is his hat, he sleeps in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hiswhiskershadgoneandhecaughtonethatday"
SEED = 3946
NAME = "He Was Only a Kitten and the Captain Had Him in His Hat"
DESCRIPTION = "It is a captain's hat and there is a cat asleep in it. And somebody had found him on the dock, and they put him up their jumper and they got him on the ship. And then there was a war, a bit of one, and the ship went up a river and it was shot at, and it was stuck, it was stuck for a hundred days. And he got hurt, and his whiskers were burnt off and his eyebrows. And he came out on the deck. And there were rats, there were big ones, and they were eating all of the food. And he caught one a day. And there was a really horrible one, and they called it Mao, and he did it with one jump. And he sat with the ones who were poorly. And he got a medal, and it is the only one that a cat has had."
SUBJECT = "Simon, ship's cat of HMS Amethyst, Yangtze Incident 1949, Dickin Medal, rats, slept in the captain's cap"
ORIGIN = {
    "maker": "a cat, he has not got any whiskers, they will grow",
    "today": "shh, he is asleep, it is the captain's hat",
    "needs": "a sardine, out of a tin",
}
CAP, CAT, SHIP = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it is the hat, and it is upside down, and he is curled up in it, and the core is him being warm
    HY = -650; prof = [(-0, 120), (6, 210), (16, 300), (40, 390), (90, 470), (165, 535), (250, 580), (335, 610)]
    for r, (dy, R) in enumerate(prof):
        k = max(6, round(math.tau * R / 92)); [fill(w, q, W.unit(P(math.cos(a), -1.3 + 0.22 * r, math.sin(a))), P(-math.sin(a), 0, math.cos(a)), (90, 13, math.tau * R / k * 0.93), W.BLUE if (2 * n + 3 * r) % 11 == 0 else CAP, "it was the captain's hat and he slept in it", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] for q in [P(math.cos(a) * R, HY + dy, math.sin(a) * R)] if np.linalg.norm(q) > 468]
    for v in range(2): R = 640 + 8 * v; [fill(w, P(math.cos(a) * R, HY + 415 + 74 * v, math.sin(a) * R), P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / 44 * 0.92, 17, 68), W.BLUE if n % 11 == 0 else SHIP if v else CAP, "it was the captain's hat and he slept in it", 446, 1130) for n in range(44) for a in [math.tau * n / 44]]
    for i in range(15):
        a = math.radians(222 + 96 * i / 14); [fill(w, P(math.cos(a) * (690 + 74 * v), HY + 470 - 30 * v - 6 * v * v, math.sin(a) * (690 + 74 * v)), W.unit(P(0.4 * math.cos(a), 1, 0.4 * math.sin(a))), P(math.cos(a), 0, math.sin(a)), (math.radians(96 / 14) * (690 + 74 * v) * 0.92, 17, 69), W.BLUE if (i + v) % 5 == 0 else SHIP if v < 3 else CAT, "it was the captain's hat and he slept in it", 446, 1130) for v in range(4 if 1 < i < 13 else 2)]
    [fill(w, P(math.cos(a) * 668, HY + 455, math.sin(a) * 668), P(math.cos(a), 0, math.sin(a)), UP, (52, 24, 62), CAT, "and that is an anchor on the front", 446, 1130) for a in [math.radians(270 + 5 * j_) for j_ in (-2, 0, 2)]]
    # there he is, he goes right round
    PA = "he was only little and he was black and white"
    for i in range(40):
        t = i / 39; a = math.radians(300 - 318 * t); d = P(math.cos(a), 0, math.sin(a)); T = P(math.sin(a), 0, -math.cos(a)); rr = 150 * math.sin(math.pi * min(1, 0.34 + 0.40 * t)) if t < 0.68 else 46 + 10 * math.sin(t * 9); R = 520 if t < 0.68 else 520 + 60 * (t - 0.68); y = HY + 640 - (70 * (t - 0.68) if t > 0.68 else 0); K = max(6, round(math.tau * rr / 58))
        for n in range(K): b = math.tau * n / K; e = d * math.cos(b) + UP * math.sin(b); q = d * (R + 60) + UP * y + e * rr; (fill(w, q, e, T, (math.tau * rr / K * 0.9, 13, 76), W.BLUE if (n + 2 * i) % 6 == 0 or t > 0.93 else CAT, PA, 446, 1130) if 474 < np.linalg.norm(q) < 1100 else None)
    H = P(330, HY + 700, -560); ball(H, P(138, 118, 126), CAT, PA, 48, 13, lambda q: W.BLUE if q[2] < -0.3 and abs(q[0]) < 0.45 else CAT); [fill(w, H + P(e * (70 + 6 * m), 98 + 38 * m, -10), W.unit(P(0.2 * e, 0.2, -1)), W.unit(P(e * 0.3, 1, 0)), (72 - 30 * m, 22, 46), CAT if m else SHIP, PA, 446, 1130) for e in (-1, 1) for m in range(2)]; [fill(w, H + P(e * (52 + 0 * m), 26 - 7 * abs(m), -134) + P(m * 24, 0, 0), -Z, W.unit(P(1, -0.4 * m, 0)), (15, 17, 24), SHIP, "he is asleep, do not wake him", 446, 1130) for e in (-1, 1) for m in (-1, 0, 1)]; fill(w, H + P(0, -14, -144), -Z, X, (24, 21, 30), SHIP, "he is asleep, do not wake him", 446, 1130)
    # and there is a rat, it was a horrible one, and that is his medal
    c = P(-330, HY + 545, -700); ball(c, P(92, 54, 52), SHIP, "he caught one every day", 30, 13); ball(c + P(-104, 16, -8), P(44, 34, 34), SHIP, "he caught one every day", 22, 12); [fill(w, c + P(-84 + 26 * e, 62, 22 * e), W.unit(P(-0.6, 0.3, -1)), UP, (34, 13, 34), W.BLUE, "he caught one every day", 446, 1130) for e in (-1, 1)]; [fill(w, c + P(110 + 42 * m, -20 + 16 * math.sin(m * 1.5), 10 * m), UP, W.unit(P(1, 0.4 * math.cos(m * 1.5), 0.2)), (15, 14, 40), W.BLUE if m % 2 else SHIP, "he caught one every day", 446, 1130) for m in range(5)]
    c = P(0, 640, 30); [fill(w, c + P((i - 1) * 46, 230 - 62 * j_, 0), -Z, UP, (42, 13, 57), (SHIP, W.BLUE, CAT)[i], "he got a medal and no other cat has had one", 446, 1130) for i in range(3) for j_ in range(4)]; [fill(w, c + P(math.cos(b) * R, -40 + math.sin(b) * R, 0), -Z, P(math.cos(b), math.sin(b), 0), (math.tau * R / k * 0.88, 19, 48), W.BLUE if R < 50 else CAP, "he got a medal and no other cat has had one", 446, 1130) for (R, k) in ((30, 5), (84, 12)) for n in range(k) for b in [math.tau * n / k]]
    # that is the ship and it is stuck in the river
    FY = -930
    for i in range(12):
        for j_ in range(20):
            x, z = (i - 5.5) * 92, (j_ - 9.5) * 94; hw = 560 * math.sqrt(max(0, 1 - (abs(z) / 1000) ** 2.4))
            if abs(x) > hw or np.linalg.norm(P(x, FY, z)) > 1108: continue
            fill(w, P(x, FY, z), UP, Z, (86, 13, 89), W.BLUE if (i + 3 * j_) % 7 == 0 else CAP if (i // 2 + j_ // 3) % 3 == 0 else SHIP, "it was stuck in the river for a hundred days", 446, 1130)
    for e in (-1, 1): [fill(w, P(e * (556 * math.sqrt(max(0, 1 - (abs(z) / 1000) ** 2.4)) + 20), FY + 60, z), P(e, 0, 0), UP, (86, 14, 90), W.BLUE if n % 5 == 0 else CAP, "it was stuck in the river for a hundred days", 446, 1130) for n in range(17) for z in [(n - 8) * 94] if np.linalg.norm(P(e * 580, FY + 60, z)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he is asleep, do not wake him", "he caught one every day", "he got a medal and no other cat has had one", "and that is an anchor on the front")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hat": eye([0, 550, -1900], [0, 60, 0], 66),
    "asleep": eye([450, 550, -1750], [300, 50, -560], 40),
    "above": eye([0, 1800, -800], [0, 0, 0], 60),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Buoys", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Frond", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Shark", "Mass", 2), ("Chiton", "Time", 4), ("Porpita", "Charge", 4), ("Pagurus", "Space", 4), ("AngelShark", "Time", 4))]
HIVES = []
