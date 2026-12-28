"""It is a house and it is all ice and it has got a bed in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theywarmeditupwithanelephant"
SEED = 3598
NAME = "There Were Ice Pillows and There Was an Ice Clock"
DESCRIPTION = "She was in charge of Russia and she was bored, and it was the coldest winter that anybody could remember. And she had got a prince, and she was cross with him, because he had married somebody without asking. So she made him be a jester, and he had to sit on a nest and be a chicken. And then she said, I have found you a new wife. And they built them a house. And it was on the river, and it was as high as a church, and it was made of ice, and they stuck it together with water. And there were ice trees, and there were ice oranges on them, and there were ice birds. And there were six cannons, and they really went off. And there was an elephant, and it was ice, and there was a man in it who blew the trumpet, and in the night it squirted fire. And there was a bed, and it had got ice curtains and it had got ice pillows and it had got two ice nightcaps. And there was a fireplace, and the logs were ice, and they put something on them and they burned. And they got married. And they went there on a real elephant, and they were in a cage on the top, and everybody else came on camels and reindeer and pigs. And they put them in the ice bed, and there was a man on the door. And she had got a pearl necklace, and she gave it to the man, and he gave her his coat. And so they were all right. And they had two boys. And the house melted, and it was the end of March, and the last bit to go was the wall."
SUBJECT = "The ice palace built on the Neva at Saint Petersburg in the winter of 1740 for Empress Anna Ivanovna by Pyotr Yeropkin, for the mock wedding of Prince Mikhail Golitsyn and Avdotya Buzheninova; the elephant spouting burning oil; described by Georg Krafft."
ORIGIN = {
    "maker": "a very cold winter",
    "today": "it has started to drip",
    "needs": "the end of March",
}
HUT, ICE, FIRE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for e in (-1, 1):                                                         # and there was an elephant: it stands over the front, and the core is in the house behind it
        pass
    for i in range(-8, 9):                                                    # they built them a house, and it was made of ice, and they stuck it together with water
        for r in range(11):
            x = i * 100; y = -560 + 100 * r; door = abs(i) < 5 and r < 10 and math.hypot(x, y) < 520; win = abs(i) in (6, 7) and r in (3, 4, 7, 8)
            if door: continue
            p = P(x, y, -120 if abs(i) > 5 else -160); (fill(w, p, P(0, 0, -1), UP, (93, 20, 93), FIRE if win else W.BLUE if (i + r) % 2 == 0 and r in (0, 10) else HUT if (i * 3 + r * 5) % 7 == 0 else ICE, "it was made of ice and they stuck it together with water", 446, 1130) if 485 < np.linalg.norm(p) < 1106 else None)
    for i in range(-8, 9): [fill(w, P(i * 98, 560 + 62 * m + 22 * (i % 2) * (m == 0), -140), P(0, 0, -1), X, (56, 60 - 14 * m, 90 - 20 * (m == 0) * (i % 2)), W.BLUE if m or i % 2 else HUT, "it was as high as a church", 446, 1130) for m in range(2) if np.linalg.norm(P(i * 98, 600 + 62 * m, -140)) < 1100]
    for m in range(7): [fill(w, P(math.cos(q) * (230 - 26 * m), 700 + 50 * m, 40 + math.sin(q) * (230 - 26 * m)), P(math.cos(q), 0.5, math.sin(q)), P(-math.sin(q), 0, math.cos(q)), (54, 22, math.tau * (230 - 26 * m) / 12 * 0.93), W.BLUE if (z + m) % 4 == 0 else HUT if m == 0 else ICE, "it was as high as a church", 446, 1130) for z in range(12) for q in [math.tau * z / 12] if np.linalg.norm(P(math.cos(q) * (230 - 26 * m), 730 + 50 * m, 40 + math.sin(q) * (230 - 26 * m))) < 1106]
    for e in (-1, 1):
        for k_ in range(7): [fill(w, P(e * 850, -560 + 130 * r, -60 + 100 * k_), P(e, 0, 0), UP, (94, 18, 122), FIRE if r in (3, 4) and k_ in (1, 2, 4, 5) else W.BLUE if (r + k_) % 3 == 0 else ICE, "it was made of ice and they stuck it together with water", 446, 1130) for r in range(8) if np.linalg.norm(P(850, -560 + 130 * r, -60 + 100 * k_)) < 1104]
    el = P(-520, -560, -560)                                                  # and it was ice, and in the night it squirted fire
    ball(el, (200, 150, 140), HUT, "there was an elephant and it squirted fire", 50, 17, lambda q: W.BLUE if (int(q[0] * 6) + int(q[1] * 6)) % 5 == 0 else HUT); [tube(w, [el + P(110 * a, -80, 70 * b), el + P(120 * a, -270, 76 * b)], [62, 56], HUT, "there was an elephant and it squirted fire", 9, 48, lambda t, k: W.BLUE if t > 0.85 else HUT) for a in (-1, 1) for b in (-1, 1) if np.linalg.norm(el + P(120 * a, -270, 76 * b)) < 1104]
    eh = el + P(236, 90, -20); ball(eh, (112, 120, 108), HUT, "there was an elephant and it squirted fire", 38, 15); [ball(eh + P(-50, 16, 116 * g), (86, 104, 22), HUT, "there was an elephant and it squirted fire", 34, 12, lambda q: W.BLUE if q[1] < -0.5 else HUT) for g in (-1, 1)]; tube(w, [eh + P(84, -30, 0), eh + P(180, -90, -10), eh + P(250, 10, -20), eh + P(260, 150, -20)], [52, 40, 32, 28], HUT, "there was an elephant and it squirted fire", 9, 42, lambda t, k: W.BLUE if k % 3 == 0 else HUT)
    tr = eh + P(262, 180, -20)
    for n in range(9):
        for m in range(7): u = m / 6; a = (n - 4) * 0.16; p = tr + P(math.sin(a) * 330 * u + 60 * u, 60 + 330 * math.sin(u * 2.1), -30 * u * (n % 3) - 60 * u); (fill(w, p, P(0, 0, -1), P(math.sin(a), 1.2 - 1.6 * u, 0), (36 + 14 * u, 15, 62), W.BLUE if (m + n) % 4 == 0 else FIRE, "in the night it squirted fire", 446, 1130) if 485 < np.linalg.norm(p) < 1104 else None)
    sit(w, el + UP * 160, W.unit(P(0.7, 0.1, -0.7)), FIRE, 1.6, ((1.3, 1.5), (1.2, 1.2)), "they were in a cage on the top"); hd(el + UP * 384, 54, P(0.6, 0.1, -0.8), W.BLUE, FIRE, "they were in a cage on the top")
    bd = P(330, -640, -540)                                                   # and there was a bed
    [fill(w, bd + P(78 * i, 0, 80 * j), UP, X, (76, 44, 74), W.BLUE if (i + j) % 2 else ICE, "there were ice pillows", 446, 1130) for i in range(-2, 3) for j in range(-1, 2)]; [fill(w, bd + P(-150 + 0 * j, 46, 78 * j), P(0.4, 1, 0), Z, (74, 34, 68), FIRE, "there were ice pillows", 446, 1130) for j in (-0.6, 0.6)]
    for a in (-1, 1):
        for b in (-1, 1): rod(bd + P(190 * a, 20, 116 * b), bd + P(190 * a, 330, 116 * b), 26, ICE, "it had got ice curtains", 50, 3) if np.linalg.norm(bd + P(190 * a, 330, 116 * b)) > 500 else None
    [fill(w, bd + P(76 * i, 352, 78 * j), UP, X, (74, 20, 72), W.BLUE if (i + j) % 2 else FIRE, "it had got ice curtains", 446, 1130) for i in range(-2, 3) for j in range(-1, 2) if np.linalg.norm(bd + P(76 * i, 352, 78 * j)) > 490]
    for n, x in enumerate((-60, 70)): c = bd + P(x, 60, -20 + 10 * n); ball(c + UP * 20, (52, 62, 50), (FIRE, HUT)[n], "they got married", 25, 13); hd(c + UP * 110, 44, P(0.1 - 0.2 * n, 0, -1), W.BLUE, (HUT, FIRE)[n], "they got married"); [fill(w, c + UP * (152 + 30 * m), UP, X, (62 - 18 * m, 26, 62 - 18 * m), (ICE, W.BLUE)[m % 2], "they got married", 446, 1130) for m in range(3)]
    for n in range(2):                                                        # ice trees, and there were ice oranges on them
        t0 = P((-1, 1)[n] * 700, -560, -390 + 0 * n) if n else P(790, -560, -300); t0 = P(780, -570, -330) if n else P(-860, -560, -230); tube(w, [t0, t0 + UP * 170, t0 + P(0, 300, 0)], [36, 30, 22], ICE, "there were ice trees and there were ice oranges on them", 8, 50) if np.linalg.norm(t0) < 1090 else None
        for v in range(30): q = W.unit(np.array(W.fibonacci(30)[v], float)); p = t0 + UP * 380 + q * P(130, 130, 120); (fill(w, p, q, W.tangent_pair(q)[0], (52, 12, 66), W.BLUE if v % 3 == 0 else ICE, "there were ice trees and there were ice oranges on them", 446, 1130), ball(p + q * 34, 20, FIRE, "there were ice trees and there were ice oranges on them", 14, 11) if v % 5 == 1 else None) if 485 < np.linalg.norm(p) < 1060 else None
    for r in range(9):
        for i in range(-9, 10): x = i * 100; z = -800 + 140 * r; p = P(x, -880 + 10 * math.sin(i * 2.2 + r), z); (fill(w, p, P(0.1 * math.sin(i * 1.7), 1, 0.1 * math.sin(r * 2.1)), X, (130, 11, 92), W.BLUE if (i * 5 + r * 3) % 4 == 0 else HUT if (i + r * 2) % 9 == 0 else ICE, "it was on the river", 446, 1130) if np.linalg.norm(p) < 1106 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "in the night it squirted fire", "they got married", "they were in a cage on the top", "there was an elephant and it squirted fire", "there were ice pillows", "it had got ice curtains", "there were ice trees and there were ice oranges on them", "it was as high as a church", "it was made of ice and they stuck it together with water")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "house": eye([0, 100, -2050], [0, 0, 0], 82),
    "elephant": eye([-640, -160, -1560], [-200, -200, -60], 68),
    "bed": eye([480, -260, -1560], [160, -240, -60], 66),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Icicles", "cytoplasm": ("Icicle", "even"), "sky": "Snowfirs"}
FLORA = [
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owl", "Space", 2), ("YetiCrab", "Mass", 4), ("Narwhal", "Charge", 2), ("Megaloceros", "Time", 2), ("Bear", "Mass", 2))]
HIVES = []
