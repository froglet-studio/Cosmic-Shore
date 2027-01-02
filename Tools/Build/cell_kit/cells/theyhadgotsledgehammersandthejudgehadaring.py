"""Pass me the pedal. Mind your fingers. That was a B flat.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadgotsledgehammersandthejudgehadaring"
SEED = 3979
NAME = "They Got All of It Through a Hole as Big as a Dinner Plate"
DESCRIPTION = "It is a piano and it is going through a hole. And it is a sport. And you have got to be in a team, and you have got a sledgehammer, and there is a piano each. And there is a board, and it has got a hole in it, and it is nine inches. And you have to smash up all of the piano, and you have to pass it through, all of it, the strings and the black ones and the lid and the little wheels. And the ones who finish first win. And the best was one minute and thirty seven seconds. And it was because nobody wanted them any more, everybody had got a wireless, and so there were pianos everywhere and you could not give one away. And it makes a lovely noise, and then it does not make any."
SUBJECT = "Piano smashing contest 1950s and 1960s, sledgehammers, nine inch hole, university rag, village fete, world record"
ORIGIN = {
    "maker": "a man with a hammer, he used to play it",
    "today": "next, come on, that is only the pedal, pass me the lid",
    "needs": "half a pint, and mind the strings",
}
PIANO, BOARD, TEAM = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is the board, and that is the hole, it is nine inches, and the core is where it all has to go
    PB = "it had to go through the hole, all of it, the strings as well"
    for i in range(19):
        for j_ in range(17):
            x, y = (i - 9) * 90, (j_ - 8) * 90 + 20; q = P(x, y, 0)
            if math.hypot(x, y) < 478 or np.linalg.norm(q) > 1080 or y < -760: continue
            fill(w, q, -Z, UP, (85, 17, 87), W.BLUE if (3 * i + 5 * j_) % 19 == 0 else TEAM if (x > 0) == (y > 0) and max(abs(x), abs(y)) > 640 else BOARD, PB, 446, 1130)
    for n in range(32): b = math.tau * n / 32; fill(w, P(math.cos(b) * 446, math.sin(b) * 446, 0), P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (150, 40, 80), W.BLUE if n % 4 == 0 else PIANO, "it was only nine inches and the judge measured it", 446, 1130)
    # there it all goes, it is the white ones and the black ones and the little wheels
    for i in range(104):
        t = i / 103; a = t * math.tau * 3.0 + 0.4; z = -760 + 1520 * t; R = 440 + 330 * abs(2 * t - 1) ** 1.3; q = P(math.cos(a) * R, math.sin(a) * R * 0.9, z)
        if not 500 < np.linalg.norm(q) < 1080 or abs(z) < 120: q = q * 1.0
        if np.linalg.norm(q) < 500 or np.linalg.norm(q) > 1080 or (abs(z) < 110) or q[1] < -650: continue
        d = W.unit(P(-math.cos(a) * (2 * t - 1) * -0.4, -math.sin(a) * (2 * t - 1) * -0.4, 1)); k = i % 5; n_ = W.unit(P(math.cos(a + i), math.sin(a + i), 0.3)); (fill(w, q, n_, W.unit(d + P(0.4 * math.sin(i), 0.3 * math.cos(i * 2), 0)), ((34, 19, 128) if k in (0, 2) else (24, 26, 84) if k in (1, 3) else (76, 24, 110)), W.BLUE if k in (0, 2) else PIANO, "and those are the white ones and the black ones", 446, 1130))
        if i % 9 == 4: u, v = W.tangent_pair(n_); [fill(w, q + n_ * 74 + (u * math.cos(e) + v * math.sin(e)) * 30, u * math.cos(e) + v * math.sin(e), n_, (22, 14, 26), W.BLUE if g % 3 == 0 else TEAM, "and that is one of the little wheels", 446, 1130) for g in range(8) for e in [math.tau * g / 8]]
    # that is what is left of it, and all of its strings are out
    FY = -790
    for (sx, C) in ((-1, PIANO), (1, PIANO)):
        o = P(sx * 560, FY + 20, -470)
        for i in range(6):
            for m in range(7):
                q = o + P((i - 2.5) * 80, 40 + 80 * m, 60)
                if m > 3 + 2.4 * math.sin(i * 1.7 + sx) or np.linalg.norm(q) > 1095 or np.linalg.norm(q) < 474: continue
                fill(w, q, W.unit(P(0.12 * math.sin(i * 2), 0, -1)), UP, (75, 24, 75), W.BLUE if (i + m) % 6 == 0 else C, "it had been in the front room and nobody wanted it", 446, 1130)
        for i in range(12): fill(w, o + P((i - 5.5) * 40, 190, -60), UP, Z, (34, 24, 112), W.BLUE if i % 7 not in (1, 3, 5) or sx > 0 and i % 3 else C, "it had been in the front room and nobody wanted it", 446, 1130)
        for i in range(9): p0 = o + P((i - 4) * 48, 300 + 50 * math.sin(i * 1.7), 40); pts = [p0, p0 + P(30 * math.sin(i), 120, -20), p0 + P(90 * math.sin(i * 1.3 + 1), 210, -70), p0 + P(150 * math.sin(i * 1.3 + 1), 190, -120)]; (tube(w, pts, [10, 9, 9, 8], TEAM, "and all of the strings came out and they went boing", 3, 44, lambda t, k: W.BLUE if k % 3 == 0 else TEAM) if max(np.linalg.norm(p) for p in pts) < 1080 and min(np.linalg.norm(p) for p in pts) > 500 else None)
    # those are the two teams, they have got sledgehammers, and that one is posting
    for i in range(10):
        sx = -1 if i < 5 else 1; j_ = i % 5; x = sx * (230 + 150 * j_ - (j_ == 0) * 0); z = (-700, -760, -560, -330, -160)[j_] - 0; c = P(x, FY + 14, z)
        if np.linalg.norm(c) > 1090: c = c * 1085 / np.linalg.norm(c)
        f = W.unit(P(-sx * 0.2 if j_ < 2 else -sx * 0.7, 0, 0.8)); s_ = P(-f[2], 0, f[0]); C = TEAM if sx < 0 else BOARD; hi = j_ % 2 == 0; man(w, c, UP, f, C, 1.75, ((0.8, 2.9), (0.9, 2.8)) if hi else ((1.0, 1.6), (1.0, 1.5)), 0.4, part="they had got sledgehammers and they were ever so quick"); hd(c + UP * 343, 50, f, W.BLUE, PIANO, "they had got sledgehammers and they were ever so quick", False)
        if hi: p0 = c + UP * 370 + f * 60; p1 = p0 + UP * 150 - f * 130; rod(p0, p1, 20, BOARD if sx < 0 else TEAM, "they had got sledgehammers and they were ever so quick", 48); [fill(w, p1 + s_ * e * 48, s_ * e, W.unit(p1 - p0), (74, 90, 74), W.BLUE if e > 0 else PIANO, "they had got sledgehammers and they were ever so quick", 446, 1130) for e in (-1, 1)]
    # that is the judge, he has got a ring and a watch, and that is the vicar, it is his fete
    c = P(20, FY + 14, -790); man(w, c, UP, W.unit(P(0.2, 0, 1)), PIANO, 1.45, ((0.9, 2.7), (0.8, 1.3)), 0.1, part="that is the judge and he had got a watch"); hd(c + UP * 284, 45, W.unit(P(0.2, 0, 1)), W.BLUE, TEAM, "that is the judge and he had got a watch", False); [fill(w, c + UP * (322 + 24 * m), UP, X, ((100, 60)[m], 21, (100, 60)[m]), PIANO if m else W.BLUE, "that is the judge and he had got a watch", 446, 1130) for m in range(2)]; [fill(w, c + P(60 + math.cos(b) * 52, 420 + math.sin(b) * 52, 60), P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (24, 14, 28), W.BLUE if n % 3 == 0 else TEAM, "that is the judge and he had got a watch", 446, 1130) for n in range(11) for b in [math.tau * n / 11]]
    for i in range(11): a = math.radians(14 + 15.2 * i); c = P(math.cos(a) * 760, FY + 20, math.sin(a) * 760); d = P(-math.cos(a), 0, -math.sin(a)); C = (TEAM, BOARD, PIANO)[i % 3]; [fill(w, c + UP * (34 + 58 * g) + P(math.cos(b), 0, math.sin(b)) * (54 - 8 * g), P(math.cos(b), 0, math.sin(b)), UP, (52, 13, 54), C, "and everybody had come to the fete and it was sunny", 446, 1130) for g in range(2) for b in [math.tau * n / 6 for n in range(6)]]; hd(c + UP * 176, 42, d, W.BLUE, (BOARD, PIANO, TEAM)[i % 3], "and everybody had come to the fete and it was sunny", i % 2 == 0)
    for r in range(11): R = 50 + 88 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, W.unit(P(0.1 * math.sin(n * 2.1), 1, 0.1 * math.cos(n * 1.7 + r))), P(-math.sin(a), 0, math.cos(a)), (82, 12, math.tau * R / k * 0.9), W.BLUE if (n * 2 + r) % 9 == 0 else TEAM if (n + r) % 2 else BOARD, "it was on the grass behind the church", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY + 6 * math.sin(n * 2.7 + r), math.sin(a) * R)] if np.linalg.norm(q) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are the white ones and the black ones", "and that is one of the little wheels", "they had got sledgehammers and they were ever so quick", "that is the judge and he had got a watch")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hole": eye([-300, 250, -1950], [0, -40, 0], 74),
    "teams": eye([350, -200, -1900], [0, -560, -600], 50),
    "side": eye([1500, 400, -1100], [0, -60, 0], 60),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Fiddles", "cytoplasm": ("Note", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tiger", "Mass", 2), ("Agapornis", "Time", 4), ("Theraphosa", "Charge", 4), ("Velociraptor", "Space", 2), ("Kangaroo", "Space", 2))]
HIVES = []
