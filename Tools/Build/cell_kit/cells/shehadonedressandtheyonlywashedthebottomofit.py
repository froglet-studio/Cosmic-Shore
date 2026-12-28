"""Do not turn the light on. Do you know what that costs?
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadonedressandtheyonlywashedthebottomofit"
SEED = 3975
NAME = "She Had All the Money in New York and Had Cold Porridge"
DESCRIPTION = "It is a lady in a black dress and she is sat on the floor of a bank. And she was the richest lady in the whole world. And she had a hundred million dollars. And she only had one dress, and she wore it until it went green. And she told them just to wash the bit at the bottom, where it was dirty, because then it was not so much soap. And she had her office on the floor in the bank, all round her in trunks, because then she did not have to pay any rent. And she had a pie, it was fifteen cents. And she put her oats on the radiator, and they went warm, a bit. And once she looked for a stamp all night, it was a two cent one. And when New York had run out of money, she lent it some."
SUBJECT = "Hetty Green, the Witch of Wall Street, Chemical National Bank, black dress, oatmeal heated on the office radiator"
ORIGIN = {
    "maker": "a very rich lady, do not ask her for anything",
    "today": "is that your light on, is anybody in there with it",
    "needs": "some porridge, it is nearly warm",
}
DRESS, MONEY, BANK = W.TEAMS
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
    # that is her dress, it is the only one that she has got, and the core is all of the money, and she is sat on it
    PD = "she only had one dress and it had gone green"; FY = -790
    prof = [(-700, 860), (-615, 830), (-530, 792), (-445, 750), (-360, 706), (-275, 662), (-190, 620), (-105, 584), (-20, 556), (65, 536), (150, 520), (235, 500), (320, 470), (400, 420), (472, 340), (530, 240), (580, 150)]
    for r, (y, R) in enumerate(prof):
        k = max(8, round(math.tau * R / 92))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a), 0, math.sin(a)); fold = 26 * math.sin(a * 13) * max(0, 1 - r / 13); q = d * (R + fold) + UP * y
            if np.linalg.norm(q) < 470 or np.linalg.norm(q) > 1108 or (d[2] < -0.4 and abs(q[0]) < 396 and -330 < y < 400 and abs(q[0]) < 400 - 0.0012 * y * y + 60): continue
            fill(w, q, W.unit(d + UP * 0.25 + P(-d[2], 0, d[0]) * 0.4 * math.cos(a * 13) * max(0, 1 - r / 13)), UP, (math.tau * R / k * 0.95, 9, 82), W.BLUE if (r == 1 and n % 2) or (2 * n + 3 * r) % 19 == 0 else BANK if r == 0 else DRESS, PD if r > 1 else "they only washed the bit at the bottom", 446, 1130)
    # and that is her, and that is her hat, and she is counting
    c = P(0, 600, -40); [fill(w, c + P(math.cos(b) * R, 62 * m, math.sin(b) * R * 0.8), W.unit(P(math.cos(b), 0.1, math.sin(b))), UP, (math.tau * R / 13 * 0.9, 14, 57), W.BLUE if n % 6 == 0 else DRESS, "she said that is a lot for a stamp", 446, 1130) for (m, R) in enumerate((134, 138, 132, 104)) for n in range(13) for b in [math.tau * n / 13]]; h = c + P(0, 296, -20); hd(h, 74, W.unit(P(0, -0.2, -1)), W.BLUE, BANK, "she said that is a lot for a stamp", True); disc(h + UP * 62, UP, 118, DRESS, "she said that is a lot for a stamp", 40, 17); [fill(w, h + UP * 92 + P(math.cos(b) * 58, 0, math.sin(b) * 58), P(math.cos(b), 0, math.sin(b)), UP, (42, 17, 50), W.BLUE if n % 3 == 0 else BANK, "she said that is a lot for a stamp", 446, 1130) for n in range(8) for b in [math.tau * n / 8]]
    for e in (-1, 1): tube(w, [P(e * 140, 770, -50), P(e * 290, 640, -160), P(e * 240, 520, -430), P(e * 90, 500, -520)], [58, 52, 42, 34], DRESS, "she said that is a lot for a stamp", 9, 46, lambda t, k: W.BLUE if t > 0.9 else DRESS)
    [fill(w, P((g - 1.5) * 54, 540 + 9 * (g % 2), -560), W.unit(P(0.2 * (g - 1.5), 0.6, -1)), UP, (49, 13, 88), W.BLUE if g % 2 else MONEY, "she said that is a lot for a stamp", 446, 1130) for g in range(4)]
    # it is the bank, and it has got big pillars, and she did not pay any rent
    for i in range(9):
        a = math.radians(-22 + 28 * i); o = P(math.cos(a) * 905, 0, math.sin(a) * 905)
        for m in range(11): y = FY + 40 + 94 * m; R = 50 if 0 < m < 10 else 72; [fill(w, q, P(math.cos(b), 0, math.sin(b)), UP, (math.tau * R / 7 * 0.88, 14, 88), W.BLUE if (n + m) % 9 == 0 else BANK, "it was a bank and she sat on the floor of it", 446, 1130) for n in range(7) for b in [math.tau * n / 7] for q in [o + P(math.cos(b) * R, y, math.sin(b) * R)] if np.linalg.norm(q) < 1100]
    # those are her trunks, and they are all full, and that is her pie
    for (i, (deg, R)) in enumerate(((-128, 930), (-104, 925), (-52, 930), (-28, 930), (208, 930))):
        a = math.radians(deg); d = P(math.cos(a), 0, math.sin(a)); T = P(-math.sin(a), 0, math.cos(a)); o = d * R + UP * (FY + 90)
        if np.linalg.norm(o) > 1075: o = o * 1070 / np.linalg.norm(o)
        [fill(w, o + T * (g - 0.5) * 82 + d * e * 60 + UP * (m * 66 - 40), d * e, UP, (77, 17, 61), W.BLUE if (g + m) % 2 == 0 and i % 2 else MONEY, "it was all in trunks and she had it all round her", 446, 1130) for g in range(2) for e in (-1, 1) for m in range(2)]; [fill(w, o + T * (g - 0.5) * 82 + d * 78 + UP * 100, W.unit(d + UP * 0.4), T, (92, 17, 77), W.BLUE if g else MONEY, "it was all in trunks and she had it all round her", 446, 1130) for g in range(2)]; [fill(w, o + T * (g - 1) * 48 + UP * (44 + 15 * (g % 2)) + d * 10 * g, W.unit(UP - d * 0.3 * (g - 1)), d, (43, 13, 78), BANK if g % 2 else W.BLUE, "it was all in trunks and she had it all round her", 446, 1130) for g in range(3)]
    # that is the radiator, and that is the porridge, and it has been on there since Tuesday
    o = P(0, FY + 150, -905); o = P(20, -560, -905); [fill(w, o + X * (i - 3) * 50 + UP * (j_ - 0.5) * 84 - UP * 60, -Z, UP, (40, 52, 79), W.BLUE if i % 3 == 0 else BANK, "she put her porridge on the radiator and it went a bit warm", 446, 1130) for i in range(7) for j_ in range(2)]; [fill(w, o + P(math.cos(b) * R, 58 + 34 * m, math.sin(b) * R), W.unit(P(math.cos(b), -0.5, math.sin(b))), P(-math.sin(b), 0, math.cos(b)), (36, 14, math.tau * R / 11 * 0.88), W.BLUE if (n + m) % 3 == 0 else MONEY, "she put her porridge on the radiator and it went a bit warm", 446, 1130) for (m, R) in ((0, 52), (1, 76)) for n in range(11) for b in [math.tau * n / 11]]; disc(o + UP * 96, UP, 56, DRESS, "she put her porridge on the radiator and it went a bit warm", 30, 14); rod(o + P(30, 100, 0), o + P(96, 190, -20), 16, W.BLUE, "she put her porridge on the radiator and it went a bit warm", 44)
    for i in range(46):
        a = i * W.GOLDEN; R = 560 + 60 * ((i * 0.7549) % 1); y = -560 + 360 * ((i * 0.618) % 1); q = P(math.cos(a) * 480, y, math.sin(a) * 480)
        if np.linalg.norm(q) < 520: q = q * 530 / np.linalg.norm(q)
        fill(w, q, W.unit(P(math.sin(i), 1, math.cos(i * 1.7))), W.unit(P(math.cos(i), 0.1, math.sin(i))), (52, 14, 92), W.BLUE if i % 4 == 0 else MONEY, "New York had run out and she lent it some", 446, 1130)
    for r in range(11): R = 50 + 88 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (82, 12, math.tau * R / k * 0.9), W.BLUE if (n + r) % 7 == 0 else MONEY if (n + r) % 2 else BANK, "it was a bank and she sat on the floor of it", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY - 6, math.sin(a) * R)] if np.linalg.norm(q) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she said that is a lot for a stamp", "she put her porridge on the radiator and it went a bit warm", "it was all in trunks and she had it all round her")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([200, 350, -1950], [0, 20, 0], 76),
    "porridge": eye([200, -250, -1950], [0, -560, -800], 42),
    "bank": eye([1300, 600, -1300], [0, -60, 0], 62),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Tracery", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Frond", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Argusianus", "Time", 4), ("LaceBug", "Mass", 4), ("Quetzal", "Charge", 4), ("Pteridophora", "Space", 4), ("Lampris", "Charge", 4))]
HIVES = []
