"""That is not Mrs Mills, Mrs Mills has gone home.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shepaintedhiseyebrowsandhehadabeard"
SEED = 3873
NAME = "She Kept Taking Ladies In and Then She Took Him Out as One"
DESCRIPTION = "It is the Tower and her husband is in it, and it is tomorrow. And she had come all the way from Scotland on a horse in the snow. And she went to see him and she brought some friends with her. And one of them was fat and one of them was thin. And the thin one had got two frocks on. And they kept going in and out, and crying, and coming back, and they all had their hankies up. And nobody could say how many of them there were. And she painted his eyebrows, and she put some powder on his beard, there was not time to shave it. And she took him out and she said goodbye Mrs Mills. And then she went back in, and she talked to him, and she did his voice as well. And he was not there."
SUBJECT = "Lady Nithsdale rescues Lord Nithsdale from the Tower of London in 1716 dressed as a woman, Jacobite escape, Mrs Mills, painted eyebrows, hood and handkerchief"
ORIGIN = {
    "maker": "a guard at the Tower, who was trying to count them",
    "today": "goodbye Mrs Mills, thank you for coming",
    "needs": "a hanky, hold it up like this",
}
TOWER, LADIES, HANKIES = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it is the Tower and it has got four corners
    def tw(cx, cz, R, y0, y1, C, part):
        rows = round((y1 - y0) / 78); k = round(math.tau * R / 66)
        for r in range(rows):
            for n in range(k): b = math.tau * (n + 0.5 * (r % 2)) / k; q = P(cx + math.cos(b) * R, y0 + 78 * (r + 0.5), cz + math.sin(b) * R); (fill(w, q, P(math.cos(b), 0, math.sin(b)), UP, (math.tau * R / k * 0.9, 6, 71), HANKIES if (r % 5 == 3 and n % 4 == 0) else W.BLUE if (n * 3 + r) % 6 == 0 else C, part, 446, 1130) if 460 < np.linalg.norm(q) < 1100 else None)
        for n in range(8): b = math.tau * n / 8; q = P(cx + math.cos(b) * R, y1 + 28, cz + math.sin(b) * R); (fill(w, q, P(math.cos(b), 0, math.sin(b)), UP, (math.tau * R / 16 * 0.9, 13, 50), W.BLUE, part, 446, 1130) if np.linalg.norm(q) < 1105 else None)
        for m in range(4): t = m / 4; Rr = R * 0.8 * (1 - t) + 10; q0 = P(cx, y1 + 60 + 62 * m, cz); [fill(w, q0 + P(math.cos(b), 0, math.sin(b)) * Rr, W.unit(P(math.cos(b), 0.8, math.sin(b))), W.unit(P(-math.cos(b) * 0.8, 1, -math.sin(b) * 0.8)), (math.tau * Rr / 9 * 0.86, 10, 66), HANKIES if m % 2 else C, part, 446, 1130) for n in range(9) for b in [math.tau * n / 9] if np.linalg.norm(q0) < 1070]
    for (x, z) in ((-640, -120), (640, -120), (-560, 480), (560, 480)): tw(x, z, 128, -740, 480, TOWER, "it was the Tower of London")
    for r in range(16):
        y = -700 + 76 * r
        for i in range(11):
            x = (i - 5) * 96; q = P(x, y, 500); 
            if 470 < np.linalg.norm(q) < 1100 and r < 14: fill(w, q, -Z, X, (70, 6, 89), HANKIES if (r % 4 == 2 and i % 3 == 1) else W.BLUE if (i * 2 + r) % 6 == 0 else TOWER, "it was the Tower of London", 446, 1130)
        for i in range(10):
            x = (i - 4.5) * 100; q = P(x, y, -330)
            if np.linalg.norm(q) > 470 and (r < 3 or 13 < r < 15) : fill(w, q, -Z, X, (70, 6, 93), W.BLUE if (i + r) % 6 == 0 else TOWER, "it was the Tower of London", 446, 1130)
    # there is his window, it has got bars, and it is the core that is in there
    for m in range(2): [fill(w, P(math.cos(b) * R, math.sin(b) * R, -330 - 30 * m), W.unit(P(-math.cos(b) * m, -math.sin(b) * m, -1)), P(-math.sin(b), math.cos(b), 0), (62, 15, math.tau * R / 34 * 0.92), W.BLUE if n % 2 == 0 else TOWER, "her husband was in there and it was tomorrow", 446, 1130) for R in [470 + 62 * m] for n in range(34) for b in [math.tau * n / 34]]
    for e in (-1, 0, 1): x = e * 230; H = math.sqrt(470 ** 2 - x * x); [fill(w, P(x, y, -470), W.unit(P(0, 0, -1)), UP, (22, 17, 62), HANKIES, "her husband was in there and it was tomorrow", 446, 1130) for y in np.arange(-H + 40, H - 20, 68)]
    # they kept going in and out and crying, and nobody could count them
    FY = -800
    for r in range(6):
        for i in range(15): x, z = -700 + 100 * i, -700 + 96 * r; q = P(x, FY, z); (fill(w, q, UP, X, (93, 9, 89), W.BLUE if (i + 2 * r) % 7 == 0 else HANKIES if (i + r) % 2 else TOWER, "it was cold and there was snow", 446, 1130) if np.linalg.norm(q) < 1115 else None)
    for i in range(9):
        a = math.radians(196 + 18.5 * i); R = 640 + 44 * (i % 2); c = P(math.cos(a) * R, FY + 8, math.sin(a) * R); f = W.unit(P(1, 0, -0.35)) if i != 4 else -Z; him = i == 4; k = 1.75 if him else (0.95, 1.2, 1.05, 1.3)[i % 4]; fat = (1.0, 1.5, 0.75, 1.15)[i % 4] if not him else 1.0; C = LADIES
        man(w, c, UP, f, C, k, ((0.75, 2.15), (0.4, 0.4)), 0.1, part="they all had their hankies up" if not him else "goodbye Mrs Mills"); s_ = W.unit(np.cross(UP, f)); hy = c + UP * 196 * k; hd(hy, 28 * k, f, W.BLUE, HANKIES if him else C, "they all had their hankies up" if not him else "goodbye Mrs Mills", not him)
        [fill(w, c + UP * (18 + 27 * m) * k + (f * math.cos(b) + s_ * math.sin(b)) * (74 - 12 * m) * k * fat, W.unit(f * math.cos(b) + s_ * math.sin(b) + UP * 0.4), UP, (math.tau * (74 - 12 * m) * k * fat / 10 * 0.88, 9, 27 * k), W.BLUE if m == 0 and n % 2 else C, "they all had their hankies up" if not him else "goodbye Mrs Mills", 446, 1130) for m in range(4) for n in range(10) for b in [math.tau * n / 10]]
        [fill(w, hy + (f * math.cos(b) * -1 + s_ * math.sin(b)) * 36 * k + UP * 10 * k * (m - 0.5) * 2, W.unit(f * math.cos(b) * -1 + s_ * math.sin(b)), UP, (22 * k, 9, 22 * k), C, "they all had their hankies up" if not him else "goodbye Mrs Mills", 446, 1130) for m in range(2) for b in (-1.3, -0.65, 0, 0.65, 1.3)]
        fill(w, hy + f * 44 * k - s_ * 30 * k - UP * 10 * k, f, W.unit(P(0, 1, 0)), (42 * k, 13, 46 * k), HANKIES, "they all had their hankies up", 446, 1130)
        if him: [ball(hy - UP * (30 + 17 * m) + f * 46 + s_ * 16, P(26 - 5 * m, 14, 14), HANKIES, "she had put some powder on his beard", 13, 9) for m in range(3)]; [fill(w, hy + s_ * e * 22 + UP * 16 + f * 50, f, s_, (13, 13, 27), HANKIES, "she painted his eyebrows", 446, 1130) for e in (-1, 1)]
    for i in range(70): a = i * W.GOLDEN; q = P(math.cos(a) * 780 * math.sqrt((i * 0.7549) % 1), -650 + 1300 * ((i * 0.618) % 1), math.sin(a) * 780 * math.sqrt((i * 0.7549) % 1)); (fill(w, q, W.unit(P(math.cos(i), 0.4, math.sin(i))), UP, (15, 13, 15), HANKIES if i % 2 else W.BLUE, "it was cold and there was snow", 446, 1130) if 520 < np.linalg.norm(q) < 1080 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "goodbye Mrs Mills", "she painted his eyebrows", "she had put some powder on his beard", "they all had their hankies up", "her husband was in there and it was tomorrow")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tower": eye([0, 150, -1950], [0, 0, 0], 66),
    "mills": eye([-150, -450, -1650], [10, -600, -600], 42),
    "over": eye([1000, 700, -1300], [0, -150, 0], 58),
}
PARTS = {"nucleus": "Candles", "membrane": "Gaslights", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Catfish", "Charge", 4), ("MuskOx", "Space", 2), ("Crocodile", "Mass", 1), ("Walrus", "Mass", 2), ("Moose", "Mass", 2))]
HIVES = []
