"""Houston, we can see something. It has got a red suit on.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadsneakeditinandhehadabeardonapparently"
SEED = 3989
NAME = "They Had Got Bells and Nobody Had Looked in Their Pockets"
DESCRIPTION = "It is a rocket and there are two men in it and one of them has got a mouth organ. And it was nearly Christmas. And they had to go and find another rocket and get ever so near it, and nobody had ever done it. And they did, they got as near as a foot. And they were going home, and one of them said, we have an object. It is very low, he said, it is going from north to south, it looks like it might be going to land. There are eight little ones in front, he said, and the pilot has got a red suit on. And everybody on the ground went white. And then there was a noise, and it was jingle bells. And he had got a tiny mouth organ, it was on a bit of string, and the other one had bells, off some boots. And it was the first song that anybody ever did in space. And they are in a museum."
SUBJECT = "Gemini 6, Wally Schirra and Tom Stafford, December 1965, Jingle Bells, harmonica and sleigh bells, first music in space"
ORIGIN = {
    "maker": "a man in a rocket, he is trying not to laugh",
    "today": "Houston, we have an object, it is very low, it is going from north to south",
    "needs": "somebody to say, what did you say",
}
BELL, SANTA, ROCKET = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it is a sleigh bell, it is an enormous one, and the core is what goes ding in it
    PB = "it was a bell, he had taken it off some boots"
    for r in range(13):
        ph = math.radians(-78 + 13 * r); k = max(5, round(math.tau * 545 * math.cos(ph) / 88))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a) * math.cos(ph), math.sin(ph), math.sin(a) * math.cos(ph)); q = d * 545 + P(0, 20, 30)
            if d[2] < -0.1 and (abs(d[1]) < 0.17 and abs(d[0]) < 0.95 or math.hypot(d[0], d[1]) < 0.68 or abs(d[0]) < 0.13): continue
            fill(w, q, d, W.unit(np.cross(P(-math.sin(a), 0, math.cos(a)), d)), (math.tau * 545 * math.cos(ph) / k * 0.93, 11, 112), W.BLUE if (3 * n + r) % 13 == 0 else SANTA if r in (6,) else BELL, PB, 446, 1130)
    for n in range(26): b = math.tau * n / 26; q = P(math.cos(b) * 385, 20 + math.sin(b) * 385, -390); fill(w, q, W.unit(P(math.cos(b) * 0.4, math.sin(b) * 0.4, -1)), P(-math.sin(b), math.cos(b), 0), (44, 34, 82), W.BLUE if n % 4 == 0 else BELL, PB, 446, 1130)
    for i in range(23): a = math.pi * (i / 22); q = P(math.cos(a) * 280, 560 + math.sin(a) * 190, 30); fill(w, q, P(math.cos(a), math.sin(a), 0), Z, (math.pi * 280 / 22 * 0.9, 26, 130), W.BLUE if i % 4 == 0 else SANTA, PB, 446, 1130) if np.linalg.norm(q) > 590 else None
    # those are the two rockets, they are as near as a foot, and nobody had ever done it
    PR = "they got as near as a foot and nobody had ever done it"
    for (e, C, C2) in ((-1, ROCKET, W.BLUE), (1, ROCKET, SANTA)):
        A = W.unit(P(-e, 0.10, 0.12)); u, v = W.tangent_pair(A); o = P(e * 480, -640, -430)
        for i in range(11):
            R = 40 + 17.0 * i if i < 8 else 168; k = max(6, round(math.tau * R / 62)); s0 = -A * (62 * i) + A * 330
            for n in range(k): b = math.tau * n / k; rr = u * math.cos(b) + v * math.sin(b); q = o + s0 + rr * R; fill(w, q, W.unit(rr + A * (0.27 if i < 8 else 0)), W.unit(A - rr * (0.27 if i < 8 else 0)), (math.tau * R / k * 0.9, 13, 57), W.BLUE if (n + i) % 7 == 0 else C2 if i in (3, 8) else BELL if i == 10 else C, PR, 446, 1130) if 490 < np.linalg.norm(q) < 1095 else None
    # that is him, he has got his mouth organ, it is on a bit of string, and the other one has got the bells
    PM = "he had got a mouth organ and it was on a bit of string"
    for (x, C, g_) in ((-300, SANTA, 0), (310, BELL, 1)):
        c = P(x, -500 + 0 * g_, -640); f = W.unit(P(-0.25 * (1 if x > 0 else -1), 0, -1)); man(w, c, UP, f, W.BLUE if 0 else C, 1.7, ((1.0, 1.55), (1.0, 1.55)), 0.2, part=PM); ball(c + UP * 333, P(66, 66, 66), W.BLUE, PM, 34, 13, None, lambda d, f=f: d @ f < 0.55); hd(c + UP * 330 + f * 6, 42, f, W.BLUE, ROCKET, PM, False)
        if g_ == 0: [fill(w, c + UP * (300 + 20 * j_) + f * 100 + np.cross(UP, f) * (i - 2) * 27, f, UP, (24, 26, 17), BELL if (i + j_) % 2 else ROCKET, PM, 446, 1130) for i in range(5) for j_ in range(2)]
        else: [ball(c + UP * (250 - 30 * abs(i - 2)) + f * 118 + np.cross(UP, f) * (i - 2) * 58, P(26, 26, 26), SANTA if i % 2 else BELL, PM, 18, 12) for i in range(5)]
    # and there they go, eight little ones in front, and the pilot has got a red suit on
    PS = "there are eight little ones in front, he said"
    arc = lambda t: P(-880 + 1560 * t, 640 + 330 * math.sin(math.pi * (0.12 + 0.66 * t)) - 40, -270 + 60 * t)
    for i in range(8): t = 0.04 + 0.082 * i; q = arc(t) - UP * 120; f = W.unit(arc(t - 0.02) - arc(t + 0.02)); (beast(w, q, W.unit(UP - f * (UP @ f)), f, (ROCKET, BELL)[i % 2], 0.62, legs=48, neck=(40, 60), ears=16, nose=26, tail=((-12, 14), (-14, 20)), horns=SANTA, part=PS) if np.linalg.norm(q + UP * 90) < 1040 else None)
    o = P(560, 760, -230); f = W.unit(P(-1, 0.05, 0)); PT2 = "and the pilot has got a red suit on, he said"
    [fill(w, o + P((g - 1.5) * 72, -66 + 14 * abs(g - 1.5) ** 2 * (g > 1), s_ * 62), Z * s_, X, (84, 13, 68), W.BLUE if g == 1 else SANTA, PT2, 446, 1130) for g in range(4) for s_ in (-1, 1)]; [fill(w, o + P((g - 2) * 84 - 20, -140 + 24 * (g == 0) + 0, s_ * 56), UP, X, (22, 18, 78), BELL, PT2, 446, 1130) for g in range(5) for s_ in (-1, 1)]; ball(o + P(96, 20, 0), P(78, 88, 64), BELL, PT2, 26, 13); ball(o + P(-36, 10, 0), P(56, 80, 56), SANTA, PT2, 26, 13); hd(o + P(-44, 112, 0), 38, f, W.BLUE, W.BLUE, PT2, False); [fill(w, o + P(-40 + 14 * m, 158 + 30 * m, 0), X, UP, (44 - 12 * m, 40 - 12 * m, 28), W.BLUE if m == 2 else SANTA, PT2, 446, 1130) for m in range(3)]
    # and everybody on the ground went white, that is them, and that is the world, it is ever so far down
    PE = "everybody on the ground had gone white"
    for r in range(9): R = 60 + 100 * r; k = max(6, round(math.tau * R / 96)); [fill(w, q, W.unit(P(math.cos(a) * R / 1500, 1, math.sin(a) * R / 1500)), P(-math.sin(a), 0, math.cos(a)), (93, 13, math.tau * R / k * 0.9), W.BLUE if (r * 2 + n) % 7 == 0 else BELL if math.sin(n * 1.1 + r) + math.sin(r * 1.7 - n * 0.4) > 0.75 else ROCKET, PE, 446, 1130) for n in range(k) for a in [math.tau * n / k + 0.2 * r] for q in [P(math.cos(a) * R, -790 - R * R / 5200, math.sin(a) * R)] if np.linalg.norm(q) < 1105]
    for i in range(6): a = math.radians(30 + 24 * i); c = P(math.cos(a) * 560, -842, math.sin(a) * 560); f = W.unit(P(-math.cos(a), 0.4, -math.sin(a))); [fill(w, c + UP * (30 + 56 * m) + W.unit(P(f[0], 0, f[2])) * 70, W.unit(P(f[0], 0, f[2])), UP, (120, 40, 52), BELL if m else SANTA, PE, 446, 1130) for m in range(2)]; man(w, c, UP, W.unit(P(f[0], 0, f[2])), (SANTA, ROCKET)[i % 2], 1.35, ((0.7, 1.9), (0.7, 1.9)), 0.1, part=PE); hd(c + UP * 264, 42, f, W.BLUE, W.BLUE, PE, False)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got a mouth organ and it was on a bit of string", "there are eight little ones in front, he said", "and the pilot has got a red suit on, he said", "they got as near as a foot and nobody had ever done it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bell": eye([0, 50, -1950], [0, 40, 0], 80),
    "men": eye([-100, -200, -1850], [0, -340, -640], 48),
    "sleigh": eye([450, 1000, -1650], [120, 820, -230], 56),
}
PARTS = {"nucleus": "Bells", "membrane": "Planets", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tiger", "Time", 2), ("Centrocercus", "Charge", 4), ("Kangaroo", "Mass", 1), ("Opisthocomus", "Space", 4), ("Agapornis", "Space", 4))]
HIVES = []
