"""He is a pirate and his beard is on fire on purpose.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hisbeardwasonfireonpurpose"
SEED = 3260
NAME = "He Did It So That Nobody Would Want a Fight"
DESCRIPTION = "He was ever so tall, and he had got a black beard, and it started just under his eyes and it went all the way down, and he did it in plaits, with ribbons. And when there was going to be a fight he got bits of rope, the slow burning kind that you use for a cannon, and he tucked them in under his hat, and he lit them. So there he was, with smoke coming out from all round his face. And he had got six pistols on, in a row. And the other ship would look at him, and they would say, all right, you can have it. And that was the idea. Nobody can find anybody that he hurt, not until the very last day. He shut a whole town in once with four ships, and he had got all these important people off the boats, and he said what he wanted. And it was a box of medicine. And at the end there was a navy man who hid all of his sailors downstairs. And they say that he swam round the boat three times afterwards. And he had not got his head on."
SUBJECT = "Blackbeard, Edward Teach the pirate: the huge face with a plaited black beard tied in ribbons and lit slow match smoking under his hat, his bandolier of pistols, the Queen Anne's Revenge, the blockade of Charleston for a chest of medicine, 1718"
ORIGIN = {
    "maker": "a man who would rather not have a fight",
    "today": "he has asked for some medicine",
    "needs": "one of his six pistols",
}
COAT, BEARD, FUSE = W.TEAMS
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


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
    for q in W.fibonacci(330):                                               # it started just under his eyes
        if q[2] < -0.34 and math.hypot(q[0] / 0.80, (q[1] + 0.06) / 0.74) < 1: continue
        if q[1] > 0.9: continue
        fill(w, q * P(490, 510, 490), q, UP - q * q[1], (74, 22, 74), W.BLUE if q[1] > 0.45 and q[2] < 0 else BEARD, "it started just under his eyes", 446, 1130)
    for i in range(42):                                                      # and a big moustache
        a = math.tau * i / 42; v = P(math.cos(a) * 0.80, math.sin(a) * 0.74 - 0.06, 0); up = math.sin(a) > 0.1; [fill(w, P(v[0] * (505 + 52 * g), v[1] * (505 + 52 * g), -320 - 26 * g), -Z + v * 0.5, P(-v[1], v[0], 0) + v * 0.3 * (1 if math.cos(a) > 0 else -1), (56, 34, 62), W.BLUE if (i + g) % 6 == 0 else BEARD, "it started just under his eyes", 446, 1130) for g in range(2 if up else 1)]
    for e in (-1, 1):
        ey = P(e * 176, 446, -350)                                           # the other ship would look at him
        ball(ey, 50, W.BLUE, "the other ship would look at him", 24, 14, lambda q: FUSE if q[2] < -0.7 else W.BLUE)
        for i in range(5): fill(w, ey + P(e * (-70 + 38 * i), 66 + 15 * i - 3 * i * i, -14), -Z, X * e + UP * (0.4 - 0.16 * i), (38, 34, 42), BEARD, "the other ship would look at him", 446, 1130)
    tube(w, [P(0, 470, -350), P(0, 420, -430), P(0, 372, -450)], [32, 44, 52], FUSE, "the other ship would look at him", 9, 34)
    for m in range(6):                                                       # and it went all the way down
        R = 545 + 66 * m; sp = 1.36 - 0.13 * m; n = round(2 * sp * R / 66)
        for i in range(n): a = -math.pi / 2 - sp + 2 * sp * (i + 0.5) / n; v = P(math.cos(a), math.sin(a), 0); fill(w, v * R + Z * (-150 - 9 * m), -Z + v * 0.25, v, (2 * sp * R / n * 0.95, 18, 62), W.BLUE if (i * 3 + m) % 11 == 0 else BEARD, "it went all the way down", 446, 1130)
    for j in range(9):                                                       # he did it in plaits with ribbons
        a = -math.pi / 2 + (j - 4) * 0.33; L = 540 - 30 * abs(j - 4); v = P(math.cos(a), math.sin(a), 0); wob = 26 * (-1) ** j; k = round(L / 40)
        for m in range(k):
            t = m / (k - 1); c = v * (500 + L * t) + Z * (-330 + 36 * abs(j - 4) + 60 * t) + P(-v[1], v[0], 0) * wob * math.sin(3 * t); r = 88 * (1 - 0.42 * t); rb = m in (4, 5) or m == k - 3
            if np.linalg.norm(c) > 1090: break
            for g in (-1, 1): fill(w, c + P(-v[1], v[0], 0) * g * r * 0.50 + v * g * 9, -Z + P(-v[1], v[0], 0) * g * 0.5, v + P(-v[1], v[0], 0) * g * (0.35 if m % 2 else -0.35), (r * 0.84, 46, 36), W.BLUE if rb and m != 5 else COAT if rb else BEARD, "he did it in plaits with ribbons", 446, 1130)
        for g in (-1, 1): c = v * (500 + 176) + Z * (-380 + 36 * abs(j - 4) - 30); fill(w, c + P(-v[1], v[0], 0) * g * 66, -Z, P(-v[1], v[0], 0) + v * 0.5 * g, (34, 16, 46), COAT if j % 2 else FUSE, "he did it in plaits with ribbons", 446, 1130)
    for i in range(46):                                                      # he tucked them in under his hat
        a = math.tau * i / 46; v = P(math.cos(a), 0, math.sin(a)); lift = 170 * abs(math.cos(1.5 * (a + math.pi / 2))) ** 1.5
        for m in range(4): t = m / 3; R = 430 + 215 * t; fill(w, v * R + UP * (530 + lift * t * t - 20 * t), UP - v * 0.5 * lift / 170 * t, v + UP * lift / 260 * t, (math.tau * R / 46 * 0.95, 17, 84), W.BLUE if m == 3 and i % 2 else COAT, "he tucked them in under his hat", 446, 1130)
    for m in range(5):
        r = 400 - 44 * m; n = round(math.tau * r / 70)
        for i in range(n): a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); fill(w, v * r + UP * (580 + 62 * m), v + UP * 0.3, UP, (math.tau * r / n * 0.95, 22, 62), FUSE if m == 0 else W.BLUE if (i + m) % 9 == 0 else COAT, "he tucked them in under his hat", 446, 1130)
    for g in range(3):                                                       # a bone or two on the front
        for j in (-1, 1): fill(w, P(j * (28 + 46 * g), 700 + j * 0 + (26 * g - 26), -300 + 20 * g), -Z, X + UP * 0.6 * j, (17, 20, 48), W.BLUE, "he tucked them in under his hat", 446, 1130); fill(w, P(j * (28 + 46 * g), 700 - (26 * g - 26), -304 + 20 * g), -Z, X - UP * 0.6 * j, (17, 20, 48), W.BLUE, "he tucked them in under his hat", 446, 1130)
    for e in (-1, 1):                                                        # and he lit them
        for j in range(4):
            b = P(e * (450 + 50 * j), 470 - 60 * j, -330 + 130 * j); ps = [b, b + P(e * 90, -40, -46), b + P(e * 170, 24, -30), b + P(e * 236, -10 + 20 * j, 10)]
            tube(w, ps, [17, 16, 15, 14], COAT, "bits of rope, the slow burning kind", 5, 36, lambda t, k: W.BLUE if int(t * 10) % 3 == 0 else COAT); ball(ps[-1], 34, FUSE, "and he lit them", 18, 13)
            for m in range(8): t = m / 7; c = ps[-1] + P(e * 46 * math.sin(4 * t + j) + e * 30 * t, 60 + 330 * t, 30 * math.cos(5 * t + j)); fill(w, c, P(math.sin(m), 0.3, -1), UP + X * math.cos(4 * t + j), (22 + 26 * t, 13, 44), W.BLUE if m % 3 else FUSE, "with smoke coming out from all round his face", 446, 1130) if np.linalg.norm(c) < 1100 else None
    for e in (-1, 1):                                                        # he had got six pistols on
        for j in range(3):
            c = P(e * (560 + 34 * j), -330 - 200 * j, -300 + 40 * j); d = W.unit(P(-e * 0.9, 0.42, -0.2)); n = W.unit(np.cross(d, Z)); n = n if n[1] > 0 else -n
            rod(c + n * 14, c + d * 176 + n * 14, 32, COAT, "he had got six pistols on in a row", 40, 3); fill(w, c + d * 188 + n * 14, d, n, (44, 20, 44), FUSE, "he had got six pistols on in a row", 446, 1130)
            for m in range(4): fill(w, c - d * (18 + 30 * m) - n * (6 + 20 * m), np.cross(d, n), d + n * 0.7, (38 + 3 * m, 34, 38), W.BLUE if m == 3 else FUSE, "he had got six pistols on in a row", 446, 1130)
            for i in range(6): b = math.tau * i / 6; fill(w, c + d * 24 - n * 32 + (d * math.cos(b) + n * math.sin(b)) * 26, np.cross(d, n), d * math.sin(b) - n * math.cos(b), (12, 14, 25), W.BLUE, "he had got six pistols on in a row", 446, 1130)
    sh = P(-120, -820, 560); f = W.unit(P(1, 0, 0.1)); s = np.cross(UP, f)      # he shut a whole town in with four ships
    for (sx, sz, k) in ((-560, 560, 1.0), (560, 560, 1.0), (0, 780, 1.2)):
        sh = P(sx, -640, sz)
        for i in range(-5, 6):
            for m in range(3): [fill(w, sh + (f * 40 * i + UP * (1.3 * i * i + 38 * m) + s * g * (60 - 1.8 * i * i + 6 * m)) * k, s * g, f, (39 * k, 18, 39 * k), W.BLUE if m == 2 else FUSE if m == 1 and i % 2 else COAT, "he shut a whole town in with four ships", 446, 1130) for g in (-1, 1)]
        for j in (-3, 0, 3):
            b = sh + (f * 42 * j + UP * 100) * k; rod(b, b + UP * 330 * k, 17, BEARD, "he shut a whole town in with four ships", 50); [fill(w, b + UP * (70 + 100 * m) * k, f, s, (92 * k, 15, (190 - 40 * m) * k), W.BLUE if m == 2 else BEARD, "he shut a whole town in with four ships", 446, 1130) for m in range(3)]
    bx = P(0, -930, 60)
    for i in range(-14, 15):
        for k in range(-3, 15):
            p = P(68 * i, -700 + 22 * math.sin(i * 0.8 + k * 0.6), 68 * k)
            if np.linalg.norm(p) < 1112 and p[2] > 100: fill(w, p, UP - X * 0.3 * math.cos(i * 0.8 + k * 0.6), X, (64, 13, 64), W.BLUE if (i * 2 + k) % 7 == 0 else COAT, "he swam round the boat three times", 446, 1130)
    mb = P(-440, -830, -330)                                                 # and it was a box of medicine
    for i in range(-1, 2):
        for m in range(2): [fill(w, mb + P(58 * i, 50 * m, g * 62), Z * g, UP, (55, 18, 48), W.BLUE if i == 0 else FUSE, "it was a box of medicine", 446, 1130) for g in (-1, 1)]
        fill(w, mb + P(58 * i, 120, 74), Z - UP * 0.4, UP, (55, 18, 80), FUSE, "it was a box of medicine", 446, 1130); ball(mb + P(56 * i, 104, 0), (20, 34, 20), COAT if i else W.BLUE, "it was a box of medicine", 17, 13)
    for g in (-1, 1): fill(w, mb + P(88 * g, 25, 0), X * g, UP, (110, 18, 98), FUSE, "it was a box of medicine", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the other ship would look at him", "and he lit them", "he had got six pistols on in a row", "bits of rope, the slow burning kind", "it was a box of medicine", "he did it in plaits with ribbons", "with smoke coming out from all round his face", "it went all the way down", "it started just under his eyes", "he tucked them in under his hat", "he shut a whole town in with four ships", "he swam round the boat three times")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "eyes": eye([-420, 420, -1200], [0, 240, 0], 84),
    "beard": eye([560, -560, -1080], [40, -200, 0], 88),
    "ships": eye([-820, -420, 1000], [0, -300, 200], 92),
}
PARTS = {"nucleus": "Jaws", "membrane": "Swords", "cytoplasm": ("Cinders", "even"), "sky": "Heavysea"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crab", "Mass", 4), ("Lantern", "Charge", 5), ("Swift", "Space", 2))]
HIVES = []
