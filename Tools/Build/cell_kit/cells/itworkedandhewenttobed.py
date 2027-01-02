"""It is a nightshirt and it is a bit on fire.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itworkedandhewenttobed"
SEED = 3580
NAME = "He Said to the Hiccups, I Will Frighten You Off"
DESCRIPTION = "He was very rich and he had not got any sense. And he went out in the snow to look for ducks, and he had got no clothes on, because they rustle. And he had two thousand dogs, and some of them had livery and some of them had champagne. And he had a horse called Baronet, and it came in and lay down by the fire with him. And he had a bear, and it was called Nell, and one night he had people round for dinner and he came in riding on it, and he had got a hunting coat on. And everybody got on the furniture. And it was going very well until he kicked it. And he said to a man in a carriage, have you ever been tipped up, and the man said, no, and he said, what a slow sort of person you must have been. And he drove it up the bank. And then there was the night when he had the hiccups. And they went on and on. And he had got his nightshirt on, and he was in France. And he said, blow the hiccups, I will frighten them. And there was a candle. And it was cotton. And it went up like a curtain, and two people had to roll him about on the floor and tear it. And he stood up, and he was all black, and he listened. And there was nothing. And he said, they have gone, and he went to bed. And in the morning he came down and he wanted to shake hands with everybody."
SUBJECT = "Mad Jack Mytton, John Mytton of Halston Hall in Shropshire, 1796 to 1834, Regency squire who rode a bear into dinner and set his nightshirt alight at Calais to cure his hiccups; his Life by Nimrod with plates by Henry Alken."
ORIGIN = {
    "maker": "a great deal of dinner",
    "today": "it is going up nicely",
    "needs": "somebody with a blanket",
}
BEAR, SHIRT, FIRE = W.TEAMS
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
    for i in range(17):                                                       # and it went up like a curtain
        a = math.radians(-52 + 284 * i / 16); L = 430 + 110 * math.sin(i * 2.3); o = P(math.cos(a), math.sin(a), 0); t = P(-math.sin(a), math.cos(a), 0); up = W.unit(o * 0.75 + UP * 0.55)
        if 0.86 < math.sin(a): continue
        for lay, (sc, dm) in enumerate(((1.0, FIRE), (0.62, W.BLUE))):
            for m in range(8):
                u = (m + 0.5) / 8; wd = 118 * sc * math.sin(math.pi * (0.16 + 0.84 * u)) ** 0.8; c = o * 505 + up * L * sc * u + t * 62 * math.sin(u * 5.0 + i) * u + P(0, 0, 60 - 170 * lay + 50 * (i % 2))
                for v in ((-0.5, 0.5) if wd > 60 else (0,)): p = c + t * wd * v; (fill(w, p, P(0.25 * v, 0, -1), up, (wd * 0.55 if v else wd, 15, L * sc / 8 * 0.94), FIRE if lay and m < 2 else dm, "it went up like a curtain", 446, 1130) if 485 < np.linalg.norm(p) < 1108 else None)
    for r in range(5):                                                        # and he had got his nightcap on: the core is his face
        R = 420 - 64 * r; k = max(6, round(math.tau * R / 88)); cc = P(34 * r ** 1.4, 360 + 92 * r, 20)
        for j in range(k): a = math.tau * j / k; p = cc + P(math.cos(a) * R, 0, math.sin(a) * R * 0.92); (fill(w, p, P(math.cos(a), 0.55, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (86, 14, 82), W.BLUE if r % 2 == 0 else SHIRT, "he had got his nightshirt on", 446, 1130) if 485 < np.linalg.norm(p) < 1108 else None)
    tube(w, [P(240, 760, 10), P(420, 800, -40), P(560, 680, -120), P(600, 500, -170)], [118, 88, 60, 30], SHIRT, "he had got his nightshirt on", 11, 48, lambda t, k: W.BLUE if int(t * 10) % 2 else SHIRT); ball(P(606, 430, -180), 58, W.BLUE, "he had got his nightshirt on", 23, 13)
    for r in range(6):                                                        # and it was cotton
        for i in range(-8, 9):
            a = i * 0.155; R = 520 + 58 * r; p = P(math.sin(a) * R * 1.12, -330 - 98 * r + 0.00012 * (math.sin(a) * R) ** 2 * 0 - 20 * math.cos(i * 1.5), -math.cos(a) * R * 0.80 + 40); p = p * max(1, 490 / np.linalg.norm(p))
            if np.linalg.norm(p) < 1106: fill(w, p, P(math.sin(a), 0.22, -math.cos(a)), P(0, -1, -0.2), (R * 0.155, 12, 92), FIRE if r == 5 and i % 2 else W.BLUE if i % 4 == 0 else SHIRT, "it was cotton", 446, 1130)
    for e in (-1, 1): tube(w, [P(e * 440, -430, 20), P(e * 690, -330, -80), P(e * 860, -90, -200), P(e * 830, 110, -320)], [120, 116, 124, 132], SHIRT, "it was cotton", 13, 54, lambda t, k: W.BLUE if t > 0.92 or k % 4 == 0 else SHIRT, 13); [tube(w, [P(e * 826, 130, -330), P(e * (800 + 26 * g), 210, -360 + 8 * g), P(e * (780 + 50 * g), 280, -380)], [30, 24, 14], W.BLUE, "two people had to roll him about", 6, 32) for g in (-1, 0, 1)]
    ca = P(170, -800, -640); disc(ca - UP * 70, UP, 82, W.BLUE, "there was a candle", 34, 15, lambda t: BEAR if t > 0.8 else W.BLUE); tube(w, [ca - UP * 60, ca + UP * 60], [30, 28], W.BLUE, "there was a candle", 7, 40); tube(w, [ca + UP * 76, ca + UP * 126, ca + UP * 186], [16, 34, 7], FIRE, "there was a candle", 7, 28)
    b = P(-640, -720, -480)                                                   # and he had a bear and it was called Nell, and he came in riding on it
    ball(b + UP * 60, (196, 132, 118), BEAR, "he had a bear and it was called Nell", 44, 15, lambda q: W.BLUE if (int(q[0] * 7) + int(q[1] * 7)) % 6 == 0 else BEAR); [tube(w, [b + P(120 * a, 0, 60 * g), b + P(130 * a, -150, 66 * g)], [54, 50], BEAR, "he had a bear and it was called Nell", 8, 44, lambda t, k: W.BLUE if t > 0.8 else BEAR) for a in (-1, 1) for g in (-1, 1) if np.linalg.norm(b + P(130 * a, -150, 66 * g)) < 1100]
    bh = b + P(226, 136, -40); ball(bh, 92, BEAR, "he had a bear and it was called Nell", 31, 14, lambda q: W.BLUE if q[0] > 0.8 else BEAR); ball(bh + P(80, -26, -30), (52, 38, 40), W.BLUE, "he had a bear and it was called Nell", 22, 13); ball(bh + P(134, -14, -40), 17, FIRE, "he had a bear and it was called Nell", 14, 12); [disc(bh + P(-10 + 30 * g * 0, 84, 48 * g), P(0.3, 0.3, -1), 30, BEAR, "he had a bear and it was called Nell", 20, 15) for g in (-1, 1)]
    rd = b + P(-30, 190, 0); sit(w, rd, W.unit(P(0.8, 0.1, -0.6)), FIRE, 1.7, ((1.3, 2.2), (1.2, 1.0)), "he came in riding on it"); hd(rd + UP * 240, 58, P(0.7, 0.1, -0.7), FIRE, W.BLUE, "he came in riding on it"); [fill(w, rd + UP * (290 + 30 * v), UP, X, (100 - 40 * v, 14 + 30 * v, 100 - 40 * v), BEAR if v else W.BLUE, "he came in riding on it", 446, 1130) for v in (0, 1)]
    for n, x in enumerate((560, 740)): c = P(x, -800 + 60 * n, -420 + 120 * n); [fill(w, c + P(56 * i, 0, 56 * j), UP, X, (54, 26, 54), W.BLUE if (i + j) % 2 else BEAR, "everybody got on the furniture", 446, 1130) for i in (-1, 0, 1) for j in (-1, 0, 1)]; [fill(w, c + P(56 * i, 56 + 56 * m, 84), P(0, 0, -1), UP, (52, 18, 54), BEAR, "everybody got on the furniture", 446, 1130) for i in (-1, 1) for m in range(4)]; man(w, c + UP * 18, UP, W.unit(P(-0.8, 0.1, -0.5)), (SHIRT, FIRE)[n], 1.5, ((1.2, 2.3), (1.2, 2.2)), 0.1, part="everybody got on the furniture"); hd(c + UP * 312, 50, P(-0.7, 0, -0.7), (SHIRT, FIRE)[n], W.BLUE, "everybody got on the furniture")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a candle", "he came in riding on it", "he had a bear and it was called Nell", "everybody got on the furniture", "he had got his nightshirt on", "two people had to roll him about", "it was cotton")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "whole man": eye([0, 100, -2050], [0, 0, 0], 82),
    "bear": eye([-700, -200, -1550], [-240, -200, -40], 68),
    "sleeve": eye([900, 260, -1300], [200, 0, -40], 74),
}
PARTS = {"nucleus": "Allthebettertohear", "membrane": "Flames", "cytoplasm": ("Candle", "even"), "sky": "Candlelight"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wisp", "Charge", 4), ("Actias", "Time", 4), ("Vipera", "Mass", 4), ("Nightjar", "Space", 3), ("Bathypterois", "Space", 4))]
HIVES = []
