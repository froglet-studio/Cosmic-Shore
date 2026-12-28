"""A moon by the eye. A ship on the cheek. Too many? Never.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theystuckthemoonontheirfacetohideaspot"
SEED = 4151
NAME = "If It Was on the Left You Did Not Like the Prime Minister"
DESCRIPTION = "It is a face, and it is all white, and it has got a black moon on it, and some stars, and a coach with six horses. And they are made of silk, and you lick them and stick them on. And it was because of spots. And if you had a spot then you put a dot over it, and then nobody could see, and they said, what a pretty dot. And then ladies who had not got any spots wanted one. And they had a tiny box with a mirror in it, and a brush, and they carried it to the opera, in case one fell off. And it meant things. And if it was by your eye it meant that you were exciting. And if it was in the middle of your cheek, then you were being good. And there were two sorts of people for the government, and one lot had it on the left side, and the other lot had it on the right side, and they sat on different sides and they did not speak. And there was one lady and she really had got a mole, and it was on the wrong side, and she had to put a patch by it to say sorry. And the men had them too. And one fell in the soup. And he ate it, and it was a coach and six horses."
SUBJECT = "Beauty patches, mouches, face patches of silk and velvet, Whig and Tory ladies 1711 Spectator, patch box"
ORIGIN = {
    "maker": "her nose, it is the best bit and there is nothing on it",
    "today": "lick, pat, lick, pat, tap tap, oh, plop",
    "needs": "one shaped like the reader",
}
PATCH, WIG, SKIN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is her face, it is as big as a palace, it is all white and the core is her nose, and that is the wig
    PF = "that is her face and she has not got one single spot"; FY = -800
    def spot(x, y):
        if math.hypot(x + 640, y + 60) < 112 and math.hypot(x + 596, y + 30) > 92: return True
        if abs(x - 610) < 34 and abs(y + 190) < 34: return True
        return False
    for i in range(-9, 10):
        for j in range(-10, 11):
            x, y = i * 84, j * 84; e = (x / 790) ** 2 + (y / 880) ** 2
            if e > 1 or math.hypot(x, y) < 500: continue
            if math.hypot((abs(x) - 370) / 1.7, y - 560) < 104 or math.hypot(x / 2.4, y + 660) < 104: continue
            z = 150 + 330 * e; q = P(x, y, z)
            if np.linalg.norm(q) > 1085: continue
            fill(w, q, W.unit(P(x / 1500, y / 1500, -1)), UP, (79, 9, 79), W.BLUE if (3 * i + 5 * j) % 23 == 0 else SKIN, PF, 446, 1130)
    for e in (-1, 1):
        c = P(e * 370, 560, 90); ball(c + P(0, 0, 0), P(158, 92, 50), W.BLUE, "and that is her eye and she is looking at the mirror", 30, 13); [fill(w, c + P(math.cos(b) * 34, math.sin(b) * 34, -66), -Z, P(math.cos(b), math.sin(b), 0), (44, 20, 58), PATCH, "and that is her eye and she is looking at the mirror", 446, 1130) for n in range(5) for b in [math.tau * n / 5]]; [fill(w, c + P(e * 50 * (n - 3), 168 - 6 * (n - 3) ** 2, -20), -Z, X, (44, 24, 47), PATCH, "that is her eyebrow", 446, 1130) for n in range(7)]
    [fill(w, P(210 * math.cos(b), -640 + 70 * math.sin(b) + 40 * abs(math.cos(b)) ** 2, 120), -Z, W.unit(P(-210 * math.sin(b), 70 * math.cos(b), 0)), (64, 28, 66), PATCH, "and that is her mouth", 446, 1130) for n in range(16) for b in [math.tau * n / 16]]
    # those are the patches, that is the moon by her eye, that is the star, that is the ship, and that is the coach and six
    PP = "that is the moon and it means that she is exciting"; m0 = P(-640, 90, 110)
    for n in range(26): b = math.radians(60 + 240 * n / 25); wdt = 52 * math.sin(math.pi * (n + 0.6) / 26.2) + 12; fill(w, m0 + P(math.cos(b), math.sin(b), 0) * 96, -Z, P(-math.sin(b), math.cos(b), 0), (wdt, 22, 15), PATCH, PP, 446, 1130)
    s0 = P(610, 60, 120); [fill(w, s0 + P(math.cos(b), math.sin(b), 0) * (30 + 44 * g), -Z, P(math.cos(b), math.sin(b), 0), (40 - 14 * g, 24, 42), PATCH, "and that is the star and it is for being kind", 446, 1130) for g in range(3) for n in range(5) for b in [math.pi / 2 + math.tau * n / 5]]
    PC = "that is the coach and six and he ate it"; o = P(-560, -330, 130); [fill(w, o + P(-70 + 44 * i, 30 + 40 * j, -20), -Z, UP, (40, 24, 36), W.BLUE if (i, j) == (1, 1) else PATCH, PC, 446, 1130) for i in range(3) for j in range(3)]; [fill(w, o + P(-70 + 88 * k + 34 * math.cos(b), -26 + 34 * math.sin(b), -20), P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (24, 14, 32), PATCH, PC, 446, 1130) for k in range(2) for n in range(6) for b in [math.tau * n / 6]]
    for h in range(3): q = o + P(110 + 66 * h, 0, -20); fill(w, q + UP * 10, -Z, X, (30, 24, 52), PATCH, PC, 446, 1130); fill(w, q + P(34, 42, 0), -Z, W.unit(P(0.6, 1, 0)), (18, 22, 40), PATCH, PC, 446, 1130); [fill(w, q + P(dx, -32, 0), -Z, UP, (10, 20, 40), PATCH, PC, 446, 1130) for dx in (-18, 18)]
    PW = "that is her wig and there is a mouse in it"
    for i in range(34):
        a = math.radians(-36 + 252 * i / 33); r = 930 if i % 2 else 850; c = P(math.cos(a) * r * 0.98, math.sin(a) * r * 1.02 + 20, 230 - 60 * (i % 2)); n0 = P(math.cos(a), math.sin(a), 0)
        if np.linalg.norm(c) > 1010: c = c * 1010 / np.linalg.norm(c)
        [fill(w, c + P(math.cos(b) * R, math.sin(b) * R, 0), P(math.cos(b), math.sin(b), 0), Z, (math.tau * R / m * 0.86, 13, 124), W.BLUE if (k_ + i) % 7 == 0 else WIG, PW, 446, 1130) for (R, m) in ((62, 8),) for k_ in range(m) for b in [math.tau * k_ / m]]
    ball(P(250, 920, 60), P(44, 34, 34), PATCH, PW, 16, 12)
    # those are the ladies, one lot has got it on the left, and one lot has got it on the right, and they are not speaking
    for i in range(16):
        s_ = -1 if i % 2 else 1; g = i // 2; c = P(s_ * (180 + 74 * g), FY - 20 + 14 * (g % 2) + 10 * g, -640 + 52 * g - 20 * (g % 2)); f = W.unit(P(-s_, 0, -0.9)); C = PATCH if s_ < 0 else WIG; k = 1.5; PL = "those are the ladies and they are not speaking to the other ones"
        if np.linalg.norm(c) > 1070: c = c * 1070 / np.linalg.norm(c)
        [fill(w, c + UP * y + P(math.cos(b), 0, math.sin(b)) * R, W.unit(P(math.cos(b), 0.5, math.sin(b))), UP, (R * 0.72, 12, 84), W.BLUE if n % 4 == 0 else C, PL, 446, 1130) for (y, R) in ((44, 96), (120, 66)) for n in range(8) for b in [math.tau * n / 8]]; [fill(w, c + UP * (196 + 34 * h) , f, UP, (74 - 24 * (h == 1), 40, 32), C, PL, 446, 1130) for h in range(2)]; ball(c + UP * 284, P(36, 42, 36), W.BLUE, PL, 21, 12); [fill(w, c + UP * (340 + 34 * h), f, UP, (84 - 16 * h, 60 - 12 * h, 31), C, PL, 446, 1130) for h in range(3)]; fill(w, c + UP * 280 + f * 44 + np.cross(UP, f) * s_ * 14, f, UP, (15, 11, 15), PATCH, PL, 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is her mouth", "that is the moon and it means that she is exciting", "and that is the star and it is for being kind", "that is the coach and six and he ate it", "that is her eyebrow")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-60, 60, -1950], [0, 0, 0], 92),
    "ladies": eye([-300, -300, -1950], [0, -640, -560], 54),
    "coach": eye([-900, -200, -1500], [-520, -250, 130], 40),
}
PARTS = {"nucleus": "Dice", "membrane": "Festmasks", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MoonMoth", "Space", 4), ("BarnOwl", "Mass", 4), ("Owl", "Space", 2), ("Caligo", "Time", 4), ("Firefish", "Charge", 4))]
HIVES = []
