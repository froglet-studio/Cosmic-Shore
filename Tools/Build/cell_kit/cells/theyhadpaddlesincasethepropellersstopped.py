"""It is quite all right, it is meant to do that.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadpaddlesincasethepropellersstopped"
SEED = 3958
NAME = "It Is a Car and They Drove It In the Sea and Kept Going"
DESCRIPTION = "It is a car and it is in the sea. And it had two little propellers under the back bumper, and you steered it with the front wheels, and it did not go fast on the road and it did not go fast in the water. And there were four of them, they were soldiers, and they had two. And they went off from Dover, and they were going to a motor show, it was in Germany. And there was a storm in the middle, and one of them stopped, and the other one had to pull it. And they asked a boat for some more petrol, and the boat thought that it was seeing things. And when they got to France, a policeman stopped them. And he said, have you got anything to declare. And a president had one, and he used to drive his friends down the hill and shout that the brakes had gone."
SUBJECT = "Amphicar crossing the English Channel 1965, Captain Mike Bailes, Dover to Calais, Frankfurt Motor Show, President Johnson prank"
ORIGIN = {
    "maker": "a captain, he is driving, he has got the window down",
    "today": "have you got your feet up, it is only a little bit wet",
    "needs": "a boiled sweet, it is for the crossing",
}
SEA, CAR, SEAT = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it is a car and it has got the roof down, and it is in the sea, and the core is where you sit
    PC = "it is a car and it is a boat and it is both"
    def hw(x): return 520 * (1 - abs(x / 1010) ** 3.0) ** 0.5 if abs(x) < 1000 else 0
    for r in range(6):
        y = -400 + 82 * r; sc = (0.82, 0.93, 1.0, 1.02, 1.0, 0.97)[r]
        pts = [P(1000 * math.cos(b) * sc * (0.93), y, 0) for b in [0]]
        for n in range(58):
            b = math.tau * n / 58; cx, sz = math.cos(b), math.sin(b); X_ = 930 * sc * math.copysign(abs(cx) ** 0.8, cx); Z_ = 545 * sc * math.copysign(abs(sz) ** 0.55, sz); q = P(X_, y, Z_)
            if np.linalg.norm(q) < 470 or np.linalg.norm(q) > 1090: continue
            nb = P(cx / 930, 0, sz / 545); fill(w, q, W.unit(W.unit(nb) + UP * (0.12 * (r - 3))), UP, (92 if abs(cx) < 0.93 else 78, 14, 77), W.BLUE if r == 4 or (n * 2 + r * 3) % 17 == 0 else SEAT if r == 0 else CAR, PC, 446, 1130)
    # that is the bonnet, and that is the boot, and they go up at the back, those are fins
    for e in (-1, 1):
        for i in range(6):
            for j_ in range(9):
                x = e * (500 + 82 * i); z = (j_ - 4) * 100; lim = 545 * (max(0, 1 - (abs(x) / 935) ** 2.4)) ** 0.42; q = P(x, 40 + 26 * math.cos(j_ * 0.39 - 1.56) - 9 * i, z)
                if abs(z) > lim - 20 or np.linalg.norm(q) < 474: continue
                fill(w, q, W.unit(P(0.12 * e, 1, 0.1 * (j_ - 4) / 4)), X, (94, 14, 77), W.BLUE if (i + j_) % 7 == 0 else SEAT if j_ == 4 and e > 0 else CAR, PC, 446, 1130)
    for e in (-1, 1):
        for i in range(7): q = P(-880 + 78 * i, 96 + 74 * (1 - i / 7), e * (340 + 26 * i)); fill(w, q, Z * e, W.unit(P(1, -0.14, 0)), (150 - 18 * i, 21, 73), W.BLUE if i == 0 else CAR if i % 2 else SEAT, "and it had got fins like a shark", 446, 1130)
    # there is the glass, and there is the wheel that you steer with, it steers the water as well
    for i in range(9): z = (i - 4) * 96; [fill(w, P(530 - 26 * m - 10 * abs(i - 4), 100 + 84 * m, z), W.unit(P(1, 0.35, 0)), UP, (24 if 0 < i < 8 and m < 3 else 90, 14, 80), W.BLUE if (i + m) % 3 else SEAT, "you steered it with the front wheels", 446, 1130) for m in range(4) if np.linalg.norm(P(530 - 26 * m - 10 * abs(i - 4), 100 + 84 * m, z)) > 474]
    # and those are its feet, no, wheels, and there are the two little propellers
    for (x, e) in ((-560, -1), (560, -1), (-560, 1), (560, 1)):
        o = P(x, -400, e * 560); [fill(w, o + P(math.cos(b), math.sin(b), 0) * R, P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (74, 26, math.tau * R / k * 0.88), W.BLUE if R < 90 else SEAT, "you steered it with the front wheels", 446, 1130) for (R, k) in ((74, 9), (138, 16)) for n in range(k) for b in [math.tau * n / k]]; [fill(w, o + P(math.cos(b) * 32, math.sin(b) * 32, e * 30), Z * e, P(math.cos(b), math.sin(b), 0), (36, 15, 40), CAR, "you steered it with the front wheels", 446, 1130) for b in [math.tau * n / 5 for n in range(5)]]
    for e in (-1, 1): o = P(-935, -390, e * 170); [fill(w, o + (UP * math.cos(b) + Z * math.sin(b)) * 58, W.unit(-X + (UP * -math.sin(b) + Z * math.cos(b)) * 0.7), UP * math.cos(b) + Z * math.sin(b), (56, 15, 84), W.BLUE if n % 2 else SEAT, "it had two little propellers under the bumper", 446, 1130) for n in range(4) for b in [math.tau * n / 4 + 0.4]]
    # that is them, they are soldiers, and that one has got a paddle, just in case
    for (x, z, C, k_) in ((330, -470, SEA, 0), (-330, -480, SEAT, 1), (-250, 500, SEA, 2), (300, 500, SEAT, 3)):
        c = P(x, 26, z); sit(w, c, X, C, 1.85, ((1.0, 1.5), (0.9, 1.7)), "they had paddles in case"); hd(c + UP * 226, 50, X, W.BLUE, CAR, "they had paddles in case", False); fill(w, c + UP * 276, UP, X, (92, 24, 100), C, "they had paddles in case", 446, 1130)
        if k_ in (1, 2): e = -1 if z < 0 else 1; rod(c + P(90, 190, e * 30), c + P(40, -330, e * 250), 22, CAR, "they had paddles in case", 54, 3); [fill(w, c + P(36, -370 - 60 * g, e * (268 + 24 * g)), W.unit(P(0, 0.4, e)), UP, (74, 17, 56), SEAT, "they had paddles in case", 446, 1130) for g in range(2)]
    # that is the other one, it has stopped, and they have got it on a rope
    c = P(-130, -505, -900); c = P(-170, -520, -850); f = W.unit(P(1, 0.15, 0.05)); u = W.unit(P(-0.15, 1, 0)); PO = "the other one had stopped and they had to pull it"
    for r in range(3):
        for n in range(22): b = math.tau * n / 22; q = c + f * 215 * math.copysign(abs(math.cos(b)) ** 0.8, math.cos(b)) + Z * 100 * math.copysign(abs(math.sin(b)) ** 0.55, math.sin(b)) + u * (40 * r - 20); fill(w, q, W.unit(f * math.cos(b) * 0.4 + Z * math.sin(b)), f if abs(math.sin(b)) > 0.4 else Z, (37, 14, 50), W.BLUE if r == 2 else SEAT if (n + r) % 5 else CAR, PO, 446, 1130)
    [fill(w, c + f * (e * (120 + 50 * i)) + u * 80 + Z * (j_ - 1) * 56, u, f, (52, 14, 46), W.BLUE if (i + j_) % 3 == 0 else SEAT, PO, 446, 1130) for e in (-1, 1) for i in range(2) for j_ in range(3)]
    for (x, C) in ((-50, CAR), (50, CAR)): sit(w, c + f * x + u * 30, f, C, 1.1, ((0.9, 2.6), (0.8, 2.7)), PO); hd(c + f * x + u * 168, 35, f, W.BLUE, SEAT, PO, False)
    for i in range(14): t = i / 13; q = (c + f * 225) * (1 - t) + P(620, -330, -600) * t - UP * 70 * math.sin(math.pi * t); fill(w, q, UP, W.unit(P(470, 100 * math.cos(math.pi * t), 250)), (15, 15, 36), W.BLUE if i % 2 else SEAT, PO, 446, 1130)
    # and that is the sea, and it is a storm, and they have still got their feet dry
    for i in range(24):
        for j_ in range(24):
            x, z = (i - 11.5) * 88, (j_ - 11.5) * 88; y = -560 + 58 * math.sin(x / 150 + z / 260) + 34 * math.sin(z / 120 - x / 400); ex = (abs(x) / 900) ** 2.4 + (abs(z) / 520) ** 2.4; q = P(x, y + (70 * max(0, 1.5 - ex) if ex > 1 else 0), z)
            if ex < 0.75 and False or np.linalg.norm(q) > 1105 or np.linalg.norm(q) < 474: continue
            sl = 58 / 150 * math.cos(x / 150 + z / 260) - 34 / 400 * math.cos(z / 120 - x / 400); st = 58 / 260 * math.cos(x / 150 + z / 260) + 34 / 120 * math.cos(z / 120 - x / 400); fill(w, q, W.unit(P(-sl, 1, -st)), W.unit(P(1, sl, 0)), (82, 7, 86), W.BLUE if y > -495 or 1 < ex < 1.35 and (i + j_) % 2 else SEA, "it was a storm and they kept going", 446, 1130)
    # and that is a policeman, and he is in France, and he does not know what to do
    c = P(700, -330, 560); [fill(w, c + P((i - 2) * 86, -100 - 40 * abs(i - 2) * 0.4, (j_ - 1) * 86), UP, X, (81, 60, 81), W.BLUE if (i + j_) % 4 == 0 else SEAT, "he said have you got anything to declare", 446, 1130) for i in range(5) for j_ in range(3) if np.linalg.norm(c + P((i - 2) * 86, -100, (j_ - 1) * 86)) < 1100]; f = W.unit(P(-0.4, 0, -1)); man(w, c - UP * 60, UP, f, SEA, 1.9, ((0.9, 2.9), (0.2, 0.4)), 0.1, part="he said have you got anything to declare"); h = c + UP * 312; hd(h, 54, f, W.BLUE, SEAT, "he said have you got anything to declare", False); [fill(w, h + UP * (48 + 30 * m), UP, X, (104, 27, 104), SEA if m % 2 == 0 else CAR, "he said have you got anything to declare", 446, 1130) for m in range(2)]
    # it is raining on them, and those are the gulls, they are laughing
    for i in range(9):
        a = i * W.GOLDEN; R = 420 + 330 * ((i * 0.618) % 1); q = P(math.cos(a) * R, 560 + 200 * ((i * 0.7549) % 1), math.sin(a) * R); ball(q, P(64, 27, 27), W.BLUE, "and the gulls came to have a look", 24, 12); [fill(w, q + Z * e * (56 + 62 * g) + UP * (34 - 24 * g * g + 20 * g), W.unit(P(0, 1, e * (0.5 * g - 0.4))), Z, (52 - 14 * g, 12, 66), SEA if g else CAR, "and the gulls came to have a look", 446, 1130) for e in (-1, 1) for g in range(2)]
    for i in range(80): a = i * W.GOLDEN; R = 500 + 440 * ((i * 0.618) % 1); q = P(math.cos(a) * R, -300 + 1000 * ((i * 0.7549) % 1), math.sin(a) * R); (fill(w, q, X, W.unit(P(0.35, -1, 0)), (12, 12, 82), W.BLUE if i % 3 == 0 else SEA, "it was a storm and they kept going", 446, 1130) if np.linalg.norm(q) < 1080 and q[2] > -480 and not (abs(q[2]) < 600 and q[1] < 130) else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they had paddles in case", "he said have you got anything to declare", "the other one had stopped and they had to pull it", "you steered it with the front wheels")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "car": eye([350, 550, -1950], [0, -120, 0], 70),
    "rope": eye([250, -150, -1900], [-60, -470, -760], 44),
    "france": eye([1500, 500, -900], [500, -200, 400], 56),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Buoys", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Torpedo", "Time", 4), ("Tridacna", "Space", 4), ("SpinyLobster", "Mass", 4), ("Mola", "Charge", 2), ("Porpita", "Mass", 4))]
HIVES = []
