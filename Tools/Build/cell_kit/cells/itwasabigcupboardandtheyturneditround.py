"""There was an elephant in there, and he has opened it, and there is not.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasabigcupboardandtheyturneditround"
SEED = 3768
NAME = "There Was an Elephant and She Had a Blue Ribbon On"
DESCRIPTION = "He could get out of anything. He could get out of handcuffs, and he could get out of a milk can, and he could get out of a box in a river. And people had seen that. So he thought that he would do something else. And he got an elephant, and she was called Jennie. And it was the biggest stage in the world, and there were five thousand people, and a band. And she came on, and she had a blue ribbon round her neck, and she had an alarm clock on her back leg, tied on like a wrist watch, so that she would know when it was dinner time. And he gave her some sugar. And there was a big box on wheels. And she walked up the plank, and she went in it, and they shut the doors. And twelve men turned it round, and it was hard work. And he said, watch. And they opened it at the front, and they opened it at the back. And you could see right through. And there was only the curtain. And everybody held their breath. And there was a gun went off. And nobody knew. And the people at the side said, I did not see, and the people in the middle said, neither did we. And somebody said that it went in quite quickly for twelve men and it came out quite slowly. And there was a man who wrote it down in his notebook, and the page is missing. And he did it for nineteen weeks. And every night there was a smell of elephant, and they all looked at each other. And somewhere at the back an alarm clock went off."
SUBJECT = "Harry Houdini vanishing the elephant Jennie at the New York Hippodrome on 7 January 1918."
ORIGIN = {
    "maker": "a man who could get out of anything",
    "today": "they have opened the front, and they have opened the back",
    "needs": "the elephant, she wants her dinner",
}
BOX, STAGE, ELEPHANT = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # there was a big box on wheels, and you could see right through
    X0, Y0, Y1, Z0 = 520, -430, 520, 470
    for e in (-1, 1):
        for i in range(8):
            for m in range(9): q = P(X0 * e, Y0 + 106 * (m + 0.5), -Z0 + 940 * (i + 0.5) / 8); fill(w, q, X * e, UP, (108, 11, 97), W.BLUE if m in (0, 8) or i in (0, 7) else ELEPHANT if (i + m) % 5 == 0 and abs(m - 4) < 3 else BOX, "there was a big box on wheels", 446, 1130)
    for i in range(8):
        for j_ in range(9): fill(w, P(-X0 + 1040 * (j_ + 0.5) / 9, Y1 + 20, -Z0 + 940 * (i + 0.5) / 8), UP, X, (108, 9, 106), W.BLUE if (i + j_) % 4 == 0 else BOX, "there was a big box on wheels", 446, 1130); fill(w, P(-X0 + 1040 * (j_ + 0.5) / 9, Y0 - 24, -Z0 + 940 * (i + 0.5) / 8), -UP, X, (108, 9, 106), W.BLUE if (i + j_) % 4 == 0 else BOX, "there was a big box on wheels", 446, 1130)
    for e in (-1, 1):
        for z in (-1, 1):
            hg = P(X0 * e, 0, Z0 * z); d = W.unit(P(0.86 * e, 0, 0.5 * z)); [fill(w, hg + d * (62 + 100 * j_) + UP * (Y0 + 106 * (m + 0.5)), np.cross(UP, d), UP, (94, 11, 97), W.BLUE if m in (0, 8) else ELEPHANT if m == 4 and j_ == 1 else BOX, "they opened it at the front and at the back", 446, 1130) for j_ in range(3) for m in range(9) if np.linalg.norm(hg + d * (62 + 100 * j_) + UP * (Y0 + 106 * (m + 0.5))) < 1060]
            q = P(420 * e, Y0 - 100, 400 * z); [fill(w, q + (X * math.cos(v) + UP * math.sin(v)) * 58, X * math.cos(v) + UP * math.sin(v), -X * math.sin(v) + UP * math.cos(v), (24, 14, math.tau * 58 / 10 * 0.88), ELEPHANT, "there was a big box on wheels", 446, 1130) for v in np.linspace(0, math.tau, 10, endpoint=False)]
    # there was an elephant, and she had a blue ribbon round her neck, and an alarm clock on her back leg
    f = W.unit(P(0.92, 0.16, 0.10)); u = W.unit(UP - f * f[1]); s_ = np.cross(u, f); c = P(-560, -390, -660)
    ball(c, P(150, 118, 108), ELEPHANT, "she was called Jennie", 92, 13); hh = c + f * 188 + u * 62; ball(hh, P(82, 86, 74), ELEPHANT, "she was called Jennie", 46, 11)
    tube(w, [hh + f * 70 - u * 10, hh + f * 128 - u * 70, hh + f * 136 - u * 150, hh + f * 180 - u * 170, hh + f * 206 - u * 120], [36, 30, 24, 19, 15], ELEPHANT, "she was called Jennie", 8, 32, lambda t, k: W.BLUE if k % 4 == 2 else ELEPHANT)
    for e in (-1, 1): [fill(w, hh - f * 34 + s_ * e * (84 + 12 * i) + u * (30 - 44 * m) - f * 26 * i, W.unit(s_ * e + f * 0.6), u, (46, 11, 42), W.BLUE if i == 1 and m == 1 else ELEPHANT, "she was called Jennie", 446, 1130) for i in range(2) for m in range(3)]
    for e in (-1, 1):
        for z in (-1, 1): tube(w, [c + f * 88 * z + s_ * 60 * e - u * 70, c + f * (92 + 20 * e) * z + s_ * 62 * e - u * 218], [46, 42], ELEPHANT, "she was called Jennie", 9, 38, lambda t, k: W.BLUE if t > 0.85 else ELEPHANT)
    [fill(w, c + f * 118 + u * 30 + (s_ * math.cos(v) + W.unit(u * 0.9 - f * 0.4) * math.sin(v)) * 122, s_ * math.cos(v) + u * math.sin(v), W.unit(-s_ * math.sin(v) + u * math.cos(v)), (36, 13, math.tau * 122 / 16 * 0.9), W.BLUE, "she had a blue ribbon round her neck", 446, 1130) for v in np.linspace(0, math.tau, 16, endpoint=False)]
    q = c - f * 100 - s_ * 116 - u * 150; q = q if q[2] < c[2] else c - f * 100 + s_ * 116 - u * 150; disc(q, -Z, 40, BOX, "an alarm clock on her back leg", 18, 13, lambda t: W.BLUE if t < 0.6 else BOX)
    # twelve men turned it round, and it was hard work
    for n in range(8):
        a = math.radians((-28, -8, 12, 34, 146, 168, 188, 208)[n]); o = P(math.cos(a), 0, math.sin(a)); b = P(o[0] * 800, -640, o[2] * 700); g = W.unit(P(-o[0], 0, -o[2] * 0.6)); ld = W.unit(UP + g * 0.5); man(w, b, ld, W.unit(g - ld * (g @ ld)), STAGE if n % 2 else ELEPHANT, 1.15, ((1.3, 1.5), (1.3, 1.5)), 0.9, part="twelve men turned it round"); hd(b + ld * 225, 40, g, W.BLUE, STAGE, "twelve men turned it round") if np.linalg.norm(b) < 1080 else None
    # and he said, watch
    b = P(520, -640, -700); g = W.unit(P(-0.35, 0, -1)); man(w, b, UP, g, STAGE, 1.75, ((0.3, 2.5), (0.3, 2.3)), 0.0, part="he could get out of anything"); hd(b + UP * 343, 58, g, W.BLUE, BOX, "he could get out of anything"); [fill(w, b + g * 46 + UP * (215 + 32 * m), g, UP, (54, 10, 30), W.BLUE, "he could get out of anything", 446, 1130) for m in range(2)]
    # the biggest stage in the world, and the curtain
    for r in range(8):
        for i in range(15): x = -924 + 132 * i; z = -860 + 118 * r; q = P(x, -664, z); (fill(w, q, UP, X, (109, 11, 126), W.BLUE if (i + 2 * r) % 5 == 0 else STAGE, "it was the biggest stage in the world", 446, 1130) if np.linalg.norm(q) < 1110 else None)
    for n in range(24):
        x = -920 + 80 * n; z = 640 + 34 * math.sin(n * 1.6); [fill(w, P(x, 560 - 82 * m, z), W.unit(P(-0.6 * math.cos(n * 1.6), 0, -1)), UP, (74, 11, 76), W.BLUE if m == 13 else STAGE if n % 3 else ELEPHANT, "and there was only the curtain", 446, 1130) for m in range(14) if np.linalg.norm(P(x, 560 - 82 * m, z)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she was called Jennie", "she had a blue ribbon round her neck", "he could get out of anything", "twelve men turned it round")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "elephant": eye([-350, -150, -1650], [-520, -410, -640], 46),
    "through": eye([0, 50, -2100], [0, -40, 0], 54),
    "watch": eye([350, -200, -1650], [500, -440, -690], 46),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Gaslights", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Flytrap", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Grapevine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Crocodile", "Mass", 1), ("Tadpole", "Space", 4), ("Minnow", "Charge", 5), ("Sunbittern", "Time", 4), ("Egret", "Space", 4))]
HIVES = []
