"""It is a jug and there is a boy under it with his mouth open.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadstoppeditupwithwax"
SEED = 3449
NAME = "He Could Not See a Thing and He Always Knew"
DESCRIPTION = "He was only little, and his mum had given him to a blind man, to show him where the kerbs were. And the blind man had a bag, and it had got a padlock on it, and he counted everything. And he had a jug of wine, and he never let go of the handle. So the boy got a straw, and it was a long one, and he drank it from over there. And then the blind man put his hand over the top. So the boy made a little hole in the bottom, and he put some wax in it. And when they were by the fire he said that he was cold, and he got in between his knees. And the wax went soft. And it came out, just a thin little bit, and it went right in his mouth. And the blind man said, where does it go. And he felt all round it. And he found the hole. And he did not say anything about it. And the next night the boy got in there again, and he had got his eyes shut, and he was looking up. And the blind man lifted the jug up in both hands. And he let go of it. And he washed his face for him after that, with the wine. And he said, what do you think of that, it made you poorly and now it is making you better."
SUBJECT = "Lazarillo de Tormes, 1554, the first picaresque novel: the boy Lazaro drinks the blind beggar's wine through a rye straw and a hole in the jug stopped with wax, and the blind man smashes the jug on his face, Salamanca."
ORIGIN = {
    "maker": "a man who has counted the grapes",
    "today": "the wax has gone soft",
    "needs": "to move, quite quickly",
}
JUG, MAN, BOY = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    ax_ = W.unit(P(0.30, 0.95, -0.05)); sx_ = W.unit(P(0.95, -0.30, 0)); fz = W.unit(np.cross(sx_, ax_))      # he had a jug of wine
    prof = [(-560, 330), (-480, 440), (-390, 520), (-290, 575), (-180, 610), (-70, 622), (40, 615), (150, 585), (255, 540), (350, 475), (435, 400), (510, 330), (580, 280), (650, 262), (720, 280)]
    for m, (y, R) in enumerate(prof):
        k = max(8, round(math.tau * R / 82)); sl = (prof[min(m + 1, len(prof) - 1)][1] - prof[max(m - 1, 0)][1]) / (prof[min(m + 1, len(prof) - 1)][0] - prof[max(m - 1, 0)][0])
        for i in range(k):
            a = math.tau * (i + 0.5 * (m % 2)) / k; e = sx_ * math.cos(a) + fz * math.sin(a); p = ax_ * y + e * R
            if p[2] < 0 and math.hypot(p[0] / 440, (p[1] + 10) / 415) < 1 or not 452 < np.linalg.norm(p) < 1090: continue
            fill(w, p, e - ax_ * sl, np.cross(ax_, e), (100, 24, math.tau * R / k * 0.95), W.BLUE if m in (4, 11) and i % 2 else MAN if m in (5, 14) else JUG, "he had a jug of wine", 446, 1130)
    for i in range(44): a = math.tau * i / 44; fill(w, P(math.cos(a) * 458, -10 + math.sin(a) * 432, -430 - 30 * abs(math.cos(a))), W.unit(P(math.cos(a) * 0.4, math.sin(a) * 0.4, -1)), P(-math.sin(a), math.cos(a), 0), (48, 34, 58), W.BLUE if i % 2 else JUG, "he never let go of the handle", 446, 1130)
    for r in range(4): R = 60 + 80 * r; k = round(math.tau * R / 80); [fill(w, ax_ * -590 + (sx_ * math.cos(a) + fz * math.sin(a)) * R, -ax_, sx_ * math.cos(a) + fz * math.sin(a), (math.tau * R / k * 0.94, 22, 76), JUG if r else W.BLUE, "he put some wax in it", 446, 1130) for a in [math.tau * z / k for z in range(k)]]
    hn = [ax_ * 470 + sx_ * 400, ax_ * 520 + sx_ * 620, ax_ * 330 + sx_ * 830, ax_ * 60 + sx_ * 850, ax_ * -120 + sx_ * 690]; tube(w, hn, [54, 58, 60, 56, 50], JUG, "he never let go of the handle", 11, 56, lambda t, k: W.BLUE if k % 5 == 4 else JUG, 17)
    for g, base in ((-1, P(-820, 330, -330)), (1, P(860, 560, -200))):        # the blind man lifted the jug up in both hands
        kn = base + P(-g * 180 if g > 0 else 190, -40, -110); tube(w, [base + P(g * 90, 170, 90), base, kn], [120, 104, 92], MAN, "in both hands", 13, 54, lambda t, k: W.BLUE if k == 1 else MAN, 17); [tube(w, [kn + P(0, 70 - 48 * v, -50), kn + P(-g * 110, 60 - 58 * v, -110 + 10 * v), kn + P(-g * 200, 30 - 58 * v, -90 + 14 * v)], [37, 34, 27], MAN, "in both hands", 8, 40, lambda t, k: W.BLUE if t > 0.92 else MAN) for v in range(4)]
    fc = P(-430, 800, -130); rows(fc, (190, 200, 180), 56, 16, "he always knew", lambda q, m, i: W.BLUE if q[1] < -0.45 and q[2] < 0.3 else JUG if q[1] > 0.55 else MAN, lambda q: np.linalg.norm(fc + q * 195) < 1090); [fill(w, fc + P(20 + 76 * g + 22 * v, 26 - 6 * abs(v), -180), P(0, 0.1, -1), X, (15, 22, 27), W.BLUE, "he always knew", 446, 1130) for g in (-1, 1) for v in (-1, 0, 1)]; [fill(w, fc + P(24, -20 - 34 * m, -190 - 14 * m), P(0, 0.4, -1), X, (32, 32, 36 + 10 * m), MAN, "he always knew", 446, 1130) for m in range(3)]; [tube(w, [fc + P(-90 + 44 * n, -120, -130), fc + P(-90 + 46 * n, -230 + 20 * abs(n - 2), -150), fc + P(-70 + 40 * n, -320 + 34 * abs(n - 2), -170)], [34, 32, 11], W.BLUE, "he always knew", 6, 40) for n in range(5)]
    tb = ax_ * -640                                                           # just a thin little bit, and it went right in his mouth
    for m in range(4): fill(w, tb + P(0, -52 * m, -10 * m), -Z, UP, (30 - 3 * m, 26, 48), MAN, "just a thin little bit", 446, 1130)
    bf = P(-260, -880, -330); rows(bf, (330, 130, 330), 62, 18, "he had got his eyes shut", lambda q, m, i: BOY, lambda q: q[1] > -0.5 and math.hypot(q[0] - 0.05, q[2] + 0.0) > 0.30 and np.linalg.norm(bf + q * P(330, 130, 330)) < 1095)
    for i in range(18): a = math.tau * i / 18; fill(w, bf + P(16 + math.cos(a) * 112, 128, math.sin(a) * 100), P(math.cos(a) * 0.3, 1, math.sin(a) * 0.3), P(-math.sin(a), 0, math.cos(a)), (44, 40, 36), JUG if i % 4 else W.BLUE, "it went right in his mouth", 446, 1130)
    [fill(w, bf + P(-150 + 0 * v, 108, -160 * g + 34 * v), P(-0.4, 1, 0), Z, (26, 22, 31), W.BLUE, "he had got his eyes shut", 446, 1130) for g in (-1, 1) for v in (-1, 0, 1)]; [fill(w, bf + P(-330 - 26 * (m % 3), 20 - 40 * (m // 9), -300 + 70 * (m % 9)), P(-1, 0.2, 0), Z, (90, 24, 66), MAN if m % 4 else W.BLUE, "he had got his eyes shut", 446, 1130) for m in range(18) if np.linalg.norm(bf + P(-330 - 26 * (m % 3), 20 - 40 * (m // 9), -300 + 70 * (m % 9))) < 1090]
    bg = P(560, -840, -430); ball(bg, (130, 120, 110), MAN, "it had got a padlock on it", 44, 15, lambda q: W.BLUE if abs(q[1] - 0.6) < 0.12 else MAN); [fill(w, bg + P(36 * x, -10 + 36 * y, -122), -Z, X, (34, 26, 34), BOY, "it had got a padlock on it", 446, 1130) for x in (-1, 0, 1) for y in (-1, 0)]; [fill(w, bg + P(math.cos(q) * 38, 32 + math.sin(q) * 44, -122), P(math.cos(q), math.sin(q), 0), P(-math.sin(q), math.cos(q), 0), (15, 15, 26), W.BLUE, "it had got a padlock on it", 446, 1130) for q in (0.2, 0.9, 1.57, 2.2, 2.9)]
    for n in range(9): a = math.radians(20 + 17 * n); c = P(math.cos(a) * 860, -880, math.sin(a) * 800); tube(w, [c, c + UP * 120, c + P(30 * math.sin(n), 260, 0), c + P(20 * math.sin(n * 2), 390 + 40 * (n % 3), 0)], [90, 100, 70, 18], (JUG, BOY)[n % 2], "when they were by the fire", 11, 54, lambda t, k: W.BLUE if t > 0.9 else (JUG, BOY)[n % 2])
    for x in range(-12, 13): [fill(w, P(x * 88, -975, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else BOY if (x + z) % 2 else MAN, "to show him where the kerbs were", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -975, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "just a thin little bit", "it went right in his mouth", "he had got his eyes shut", "he always knew", "in both hands", "it had got a padlock on it", "he put some wax in it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mouth": eye([-240, -380, -1640], [-120, -560, 0], 66),
    "face": eye([-740, 700, -1240], [-160, 260, 0], 78),
    "handle": eye([1060, 300, -1040], [120, 0, 0], 86),
}
PARTS = {"nucleus": "Barrels", "membrane": "Bottles", "cytoplasm": ("Drop", "even"), "sky": "Undercroft"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GlacierMouse", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Smilodon", "Mass", 2), ("Zeus", "Time", 4), ("Walrus", "Mass", 2), ("Saiga", "Space", 4), ("MuskOx", "Charge", 2))]
HIVES = []
