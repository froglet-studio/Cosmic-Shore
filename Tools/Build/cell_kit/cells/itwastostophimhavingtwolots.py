"""You have got to put the big one in first.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwastostophimhavingtwolots"
SEED = 3876
NAME = "You Put a Coin in the Top and You Got a Bit of Holy Water"
DESCRIPTION = "It is a pot and it has got a slot in the top. And it was outside a temple in Egypt, it was two thousand years ago. And you were meant to have a wash before you went in. And people kept taking too much of it. And so a man called Heron made that. And you put your coin in, and it fell on a little tray on the end of a stick, and the tray went down, and the other end went up, and it pulled out the plug. And the water came out. And then the coin slid off, and it all went back, and it stopped. And it had to be a five drachma one, he said. And there was not another one of those for about one thousand eight hundred years, and that one was for postcards."
SUBJECT = "Heron of Alexandria's coin operated holy water dispenser, first vending machine, first century temple, five drachma coin, lever and valve"
ORIGIN = {
    "maker": "a priest, who was fed up with people taking two lots",
    "today": "it is a five one, it does not take the others",
    "needs": "one coin, and hold your hands out underneath",
}
POT, MACHINE, TEMPLE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it is a big pot and somebody has cut the side out so you can see how it goes
    prof = [(-560, 330), (-500, 440), (-380, 540), (-200, 590), (0, 600), (200, 585), (380, 520), (500, 430), (590, 340)]
    for (y0, r0), (y1, r1) in zip(prof, prof[1:]):
        rm = (r0 + r1) / 2; ym = (y0 + y1) / 2; L = math.hypot(y1 - y0, r1 - r0); k = round(math.tau * rm / 78); sub = max(1, round(L / 92))
        for g in range(sub):
            for n in range(k):
                a = math.tau * (n + 0.5 * (g % 2)) / k; d = P(math.cos(a), 0, math.sin(a)); u = (g + 0.5) / sub; q = d * (r0 + (r1 - r0) * u) + UP * (y0 + (y1 - y0) * u)
                if d[2] < -0.42 and -400 < ym < 440: continue
                fill(w, q, W.unit(d * (y1 - y0) - UP * (r1 - r0)), W.unit(UP * (y1 - y0) + d * (r1 - r0)), (math.tau * rm / k * 0.9, 11, L / sub * 0.92), TEMPLE if int(ym) in (-440, 440) and n % 2 else W.BLUE if (abs(d[2] + 0.42) < 0.13 and d[2] < 0) or (n * 2 + g) % 9 == 0 else POT, "it was a pot with a slot in the top", 446, 1130) if np.linalg.norm(q) > 455 else None
    for e in (-1, 1): tube(w, [P(e * 430, 470, 0), P(e * 640, 500, 0), P(e * 720, 330, 0), P(e * 610, 170, 0)], [38, 36, 36, 38], POT, "it was a pot with a slot in the top", 9, 50, lambda t, k: W.BLUE if 0.4 < t < 0.6 and k % 2 else POT)
    for r in range(3): R = 340 - 88 * r; k = round(math.tau * R / 70); [fill(w, P(math.cos(a) * R, 622 + 12 * r, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (80, 13, math.tau * R / k * 0.9), W.BLUE if r == 1 and n % 2 else POT, "it was a pot with a slot in the top", 446, 1130) for n in range(k) for a in [math.tau * n / k] if not (abs(math.cos(a) * R) < 40 and R < 200)]
    # there is the coin and it is going in
    c = P(0, 800, 0); [fill(w, c + P(math.cos(b), math.sin(b), 0) * R, -Z, P(-math.sin(b), math.cos(b), 0), (36, 34, math.tau * max(R, 12) / k * 0.88), W.BLUE if R == 88 and n % 2 else MACHINE, "you put the coin in", 446, 1130) for (R, k) in ((12, 3), (50, 8), (88, 13), (126, 18)) for n in range(k) for b in [math.tau * n / k]]
    tube(w, [P(330, 1000, -60), P(230, 930, -40), P(150, 860, -10)], [44, 40, 32], TEMPLE, "you put the coin in", 8, 46, lambda t, k: W.BLUE if t < 0.4 else TEMPLE)
    # and it falls on the little tray, and the other end goes up, and that is the plug
    pv = P(40, 200, -540); L0 = W.unit(P(1, 0.26, 0)); [fill(w, pv + L0 * (-330 + 64 * i), W.unit(P(-0.26, 1, 0)), L0, (40, 26, 59), W.BLUE if i % 3 == 1 else MACHINE, "the tray went down and the other end went up", 446, 1130) for i in range(11) if np.linalg.norm(pv + L0 * (-330 + 64 * i)) < 1080]
    rod(pv + P(0, 20, 0), pv + P(0, 280, 60), 28, TEMPLE, "the tray went down and the other end went up", 50); ball(pv - Z * 26, P(34, 34, 24), TEMPLE, "the tray went down and the other end went up", 21, 11)
    t0 = pv - L0 * 360; [fill(w, t0 + P(math.cos(b) * R, -16 + 0.0 * R, math.sin(b) * R), UP, P(-math.sin(b), 0, math.cos(b)), (38, 13, math.tau * R / k * 0.88), W.BLUE if R > 60 and n % 2 else MACHINE, "the tray went down and the other end went up", 446, 1130) for (R, k) in ((28, 5), (68, 11)) for n in range(k) for b in [math.tau * n / k] if np.linalg.norm(t0 + P(math.cos(b) * R, -16, math.sin(b) * R)) > 452]; [fill(w, t0 + P(-20 + 14 * j_, 10 + 17 * j_, -6 * j_), UP, X, (54, 14, 54), TEMPLE, "you put the coin in", 446, 1130) for j_ in range(3)]
    e1 = pv + L0 * 330; rod(e1, e1 - UP * 560, 17, MACHINE, "it pulled the plug out", 54); ball(e1 - UP * 600, P(50, 40, 50), W.BLUE, "it pulled the plug out", 25, 11)
    # and the water came out, and you had a wash
    tube(w, [P(330, -430, -390), P(430, -480, -470), P(470, -560, -520)], [52, 44, 36], MACHINE, "the water came out", 9, 42)
    for i in range(5):
        for r in range(6): q = P(476 + 17 * (i - 2) * (1 + 0.1 * r), -610 - 38 * r, -528 - 3 * r); fill(w, q, W.unit(P(0.2 * (i - 2), 0, -1)), UP, (15, 13, 34), W.BLUE if (i + r) % 2 else TEMPLE, "the water came out", 446, 1130) if np.linalg.norm(q) < 1100 else None
    c = P(300, -846, -610); f = W.unit(P(1, 0, 0.35)); man(w, c, UP, f, POT, 1.0, ((1.0, 1.0), (1.0, 0.9)), 0.1, part="you were meant to have a wash"); hd(c + UP * 196, 30, f, W.BLUE, POT, "you were meant to have a wash", False)
    # there was a queue, and it was outside a temple
    FY = -852
    for r in range(8):
        for i in range(15): x, z = -735 + 105 * i, -640 + 105 * r; q = P(x, FY, z); (fill(w, q, UP, X, (98, 10, 98), W.BLUE if (i + 2 * r) % 6 == 0 else TEMPLE if (i + r) % 2 else MACHINE, "it was outside a temple in Egypt", 446, 1130) if np.linalg.norm(q) < 1115 else None)
    for i in range(6): x, z = ((-760, 120), (-740, 420), (-430, 720), (430, 720), (740, 420), (760, 120))[i]; [fill(w, P(x + math.cos(b) * R, -800 + 82 * r, z + math.sin(b) * R), P(math.cos(b), 0, math.sin(b)), UP, (math.tau * R / 9 * 0.9, 9, 77), W.BLUE if r % 5 == 4 else TEMPLE if (r + n) % 3 else MACHINE, "it was outside a temple in Egypt", 446, 1130) for r in range(16) for R in [62 + (22 * (r - 12) if r > 12 else 0)] for n in range(9) for b in [math.tau * n / 9] if 640 < np.linalg.norm(P(x, -800 + 82 * r, z)) < 1060]
    for i in range(7): x = -170 - 92 * i; c = P(x, FY + 8, -600 + 40 * math.sin(i) + 26 * i); C = (TEMPLE, POT, MACHINE)[i % 3]; k = 0.9 + 0.16 * ((i * 0.618) % 1); f = W.unit(P(1, 0, -0.2)); (man(w, c, UP, f, C, k, ((0.6, 0.5), (1.0, 1.2)), 0.2, part="people kept taking too much of it"), hd(c + UP * 196 * k, 28, f, W.BLUE, C, "people kept taking too much of it", i % 3 == 0)) if np.linalg.norm(c) < 1100 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "you put the coin in", "the tray went down and the other end went up", "it pulled the plug out", "you were meant to have a wash", "the water came out", "people kept taking too much of it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pot": eye([0, 200, -1950], [0, 40, 0], 66),
    "tray": eye([-500, 450, -1500], [-60, 180, -450], 46),
    "queue": eye([200, -450, -1750], [60, -700, -500], 48),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Compasses", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Peacock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cassida", "Mass", 3), ("LaceBug", "Time", 4), ("Aphrodita", "Charge", 4), ("Poodle", "Space", 4), ("Pteridophora", "Space", 4))]
HIVES = []
