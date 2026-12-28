"""She has just put a pin in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheputapininitandtheytookawaythenumbers"
SEED = 3830
NAME = "She Had Got a Ship on Her Head and She Could Not Sit Up"
DESCRIPTION = "It is some hair and there is a ship on top of it. It was in Paris, in 1778. There had been a battle, and there was a ship in it called the Belle Poule, and she had not really won, but she had not lost. And all the ladies wanted one. So the man came, and he had a ladder. And he put a cushion on her head, and it was stuffed with horse hair, and he put her own hair over it, and then he put some more that was somebody else's. And he stuck it with some fat, and he blew flour all over it with some bellows, and she held a paper cone on her face. And then he put on the sea, that was curls. And then he put on the ship. She had three masts, and there was all the string, and there were little guns, and some of them had a little sailor. And she could not get in her carriage. She had to kneel on the floor, with her head out of the window. And she could not lie down, for three weeks, she had to go to sleep sitting up. And there was something living in it. You could get a little stick for that, it was ivory, and it had a hand on the end. And there was a fire, at a party, because the lights hung down. And the Queen had one with a garden on it. Her mother wrote her a letter."
SUBJECT = "coiffure a la belle poule, 1778 french hairstyle with a ship, marie antoinette and leonard"
ORIGIN = {
    "maker": "a hairdresser with a ladder",
    "today": "it is nearly up, there is only the flag",
    "needs": "somebody to open both the doors",
}
SEA, HAIR, SHIP = W.TEAMS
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
    # the core is her face, and he put a cushion on her head, and then he put her hair over it
    for m in range(13):
        t = m / 12; y = -120 + 730 * t; R = 560 + 60 * math.sin(math.pi * t) - 200 * t ** 3; k = round(math.tau * R / 74)
        for n in range(k):
            a = math.tau * (n + 0.5 * (m % 2)) / k; o = P(math.cos(a), 0, math.sin(a)); q = o * P(R, 0, R * 0.95) + UP * y
            if (y < 300 and o[2] < -0.45 - 0.001 * max(0, y)) or np.linalg.norm(q) < 465: continue
            fill(w, q, W.unit(o + UP * (0.1 + 0.6 * t ** 3)), UP, (math.tau * R / k * 0.9, 10, 76), W.BLUE if n % 6 == 0 else HAIR, "he put her own hair over it and somebody else's", 446, 1130)
    # rolls, three on each side
    for e in (-1, 1):
        for i in range(4): c = P(640 * e, 330 - 170 * i, -170); [fill(w, c + P(0, math.sin(v) * 72, math.cos(v) * 72) + X * e * 52 * j_, W.unit(P(0, math.sin(v), math.cos(v))), X, (39, 13, 49), W.BLUE if (n + i) % 5 == 0 else HAIR, "he stuck it with some fat", 446, 1130) for n, v in enumerate(np.linspace(0, math.tau, 11, endpoint=False)) for j_ in (-1, 0, 1)]; disc(c + X * e * 82, X * e, 44, SHIP, "he stuck it with some fat", 28, 11)
    # and then he put on the sea, that was curls
    for i in range(17):
        v = math.tau * i / 17; R = 430; c = P(math.cos(v) * R, 640 + 16 * math.sin(3 * v), math.sin(v) * R); t_ = P(-math.sin(v), 0, math.cos(v))
        for j_ in range(9): u = j_ / 8; b_ = -0.6 + u * 4.6; r_ = 70 * (1 - 0.6 * u); q = c + t_ * r_ * math.cos(b_) + UP * r_ * math.sin(b_); (fill(w, q, W.unit(t_ * math.cos(b_) + UP * math.sin(b_)), W.unit(P(math.cos(v), 0, math.sin(v))), (r_ * 0.56, 12, 104), W.BLUE if j_ > 5 else SEA, "he put on the sea and that was curls", 446, 1130) if np.linalg.norm(q) < 1080 else None)
    for r in range(3): R = 90 + 110 * r; k = max(5, round(math.tau * R / 100)); [fill(w, P(math.cos(a) * R, 640 + 12 * math.sin(3 * a + r), math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (102, 13, math.tau * R / k * 0.9), W.BLUE if (n + r) % 4 == 0 else SEA, "he put on the sea and that was curls", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k]]
    # and there is the ship, she had three masts and there were little guns
    for i in range(-5, 6):
        for m in range(3):
            for z in (-1, 1): x = 66 * i; q = P(x, 690 + 50 * m + 34 * (abs(i) / 5) ** 2 * m, z * (70 + 20 * m) * (1 - 0.6 * (abs(i) / 5) ** 2.6)); fill(w, q, W.unit(P(0.12 * i * (abs(i) / 5) ** 2, -0.2, z)), X, (47, 13, 62), W.BLUE if m == 1 and i % 2 else SHIP, "she had three masts and there were little guns", 446, 1130)
    for x, tp in ((-200, 1000), (0, 1055), (200, 1000)):
        rod(P(x, 800, 0), P(x, tp, 0), 14, SHIP, "she had three masts and there were little guns", 36); [fill(w, P(x + 78 * (j_ - 0.5), 850 + 64 * m, -30 - 10 * (j_ == 0)), W.unit(P(0.15 * (j_ - 0.5), 0.2, -1)), UP, (60, 9, 74 - 8 * m), W.BLUE if m % 2 == 0 else SHIP, "she had three masts and there were little guns", 446, 1130) for m in range(2 if x else 3) for j_ in (0, 1) if 850 + 64 * m < tp - 20]
    fill(w, P(26, 1066, 0), Z, X, (22, 9, 44), SEA, "there is only the flag", 446, 1130)
    # her ear rings and her neck and her frock
    for e in (-1, 1): [ball(P(430 * e, -250 - 74 * i, -330), 32 - 4 * i, SEA if i % 2 else SHIP, "she held a paper cone on her face", 19, 10) for i in range(3)]
    tube(w, [P(0, -470, 0), P(0, -560, 0)], [230, 250], W.BLUE, "she could not lie down for three weeks", 24, 50, lambda t, k: SHIP if k % 3 == 0 else W.BLUE); [fill(w, P(math.cos(a) * (270 + 104 * m), -600 - 52 * m - 12 * m * m, math.sin(a) * (240 + 90 * m)), W.unit(P(math.cos(a) * 0.7, 1, math.sin(a) * 0.7)), P(-math.sin(a), 0, math.cos(a)), (108, 12, math.tau * (260 + 97 * m) / k * 0.9), W.BLUE if n % 5 == 0 else SEA if m % 2 else SHIP, "she could not lie down for three weeks", 446, 1130) for m in range(5) for k in [round(math.tau * (260 + 97 * m) / 100)] for n in range(k) for a in [math.tau * (n + 0.5 * (m % 2)) / k] if np.linalg.norm(P(math.cos(a) * (270 + 104 * m), -600 - 52 * m - 12 * m * m, math.sin(a) * (240 + 90 * m))) < 1105]
    # so the man came and he had a ladder
    p0, p1 = P(860, -640, -330), P(690, 420, -330); [rod(p0 + Z * 52 * e, p1 + Z * 52 * e, 20, SHIP, "the man came and he had a ladder", 60) for e in (-1, 1)]; [rod(p0 + (p1 - p0) * u - Z * 46, p0 + (p1 - p0) * u + Z * 46, 15, W.BLUE, "the man came and he had a ladder", 42) for u in np.linspace(0.05, 0.96, 12)]
    b = p0 + (p1 - p0) * 0.62 + X * 74; g = W.unit(P(-0.95, 0, -0.3)); man(w, b, UP, g, SEA, 1.55, ((1.2, 2.7), (1.2, 2.4)), 0.5, part="the man came and he had a ladder"); hd(b + UP * 304, 47, W.unit(P(-0.7, 0, -0.7)), W.BLUE, HAIR, "the man came and he had a ladder", True)
    # and he blew flour all over it with some bellows
    b = P(-860, -420, -300); [fill(w, b + P(64 * i, -16, 64 * j_), UP, X, (60, 18, 60), SHIP, "he blew flour all over it with some bellows", 446, 1130) for i in (-1, 0, 1) for j_ in (-1, 0, 1)]; g = W.unit(P(0.8, 0, -0.35)); s_ = np.cross(UP, g); man(w, b, UP, g, SHIP, 1.6, ((1.2, 2.1), (1.2, 1.8)), 0.3, part="he blew flour all over it with some bellows"); hd(b + UP * 314, 48, W.unit(P(0.6, 0, -0.8)), W.BLUE, HAIR, "he blew flour all over it with some bellows"); q = b + g * 150 + UP * 270; [disc(q + s_ * 0 + UP * 24 * e + g * 0, W.unit(UP * e - g * 0.25), 60, SEA, "he blew flour all over it with some bellows", 28, 12) for e in (-1, 1)]; tube(w, [q + g * 60, q + g * 120], [17, 9], SHIP, "he blew flour all over it with some bellows", 6, 30)
    for i in range(46): u = (i * 0.618) % 1; a = i * 2.39996; c = q + g * (140 + 130 * u) + UP * (40 + 260 * u) + P(0.3 * math.cos(a), math.sin(a), math.cos(a)) * 110 * u; (fill(w, c, W.unit(P(math.sin(i), math.cos(2 * i), -1)), X, (15, 9, 15), W.BLUE, "he blew flour all over it with some bellows", 446, 1130) if 470 < np.linalg.norm(c) < 1080 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the man came and he had a ladder", "he blew flour all over it with some bellows", "she had three masts and there were little guns", "he put on the sea and that was curls")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ladder": eye([750, 100, -1750], [700, 60, -330], 46),
    "bellows": eye([-700, 0, -1750], [-740, -200, -330], 44),
    "ship": eye([-200, 1000, -1650], [0, 780, 0], 50),
}
PARTS = {"nucleus": "Meander", "membrane": "Festmasks", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SeaSpider", "Space", 3), ("Heterocentrotus", "Mass", 4), ("Gurnard", "Charge", 4), ("Chiton", "Time", 4), ("Guitarfish", "Time", 4))]
HIVES = []
