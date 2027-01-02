"""It is quite a cold chicken, that is the whole idea.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hegotoutofthecarriageandheboughtahen"
SEED = 3913
NAME = "He Put Some Snow in a Chicken to See if It Would Keep"
DESCRIPTION = "It is a chicken and it is full of snow. And he was a lord and he was very clever, and he had been thinking about it. And he was in a carriage, going up a hill in London, and it was snowing. And he said, does snow do the same as salt. And his friend said, I do not know. And he said, stop. And he got out, and he went to a poor lady's house at the bottom of the hill, and he bought a hen, and she did it for him. And then he got down on his knees and he stuffed it with snow, with his own hands. And it did work. And he got ever such a cold. And there is a ghost, and it is not him, it is the chicken, and it has only got half its feathers on, and it goes round in circles."
SUBJECT = "Francis Bacon stuffs a hen with snow on Highgate Hill in 1626, frozen food, the ghost chicken of Pond Square, John Aubrey"
ORIGIN = {
    "maker": "a very clever lord, who has got out in the snow",
    "today": "hold it still, there is room for some more",
    "needs": "some of it, in about a month",
}
HEN, SNOW, COACH = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it is a chicken and it is upside down and it is full of snow, and the core is the snow
    for r in range(14):
        ph = -1.33 + 0.205 * r; k = max(5, round(math.tau * 540 * math.cos(ph) / 90))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a) * math.cos(ph), math.sin(ph), math.sin(a) * math.cos(ph)); q = P(d[0] * 600, d[1] * 510 - 20 * d[0] * d[0], d[2] * 560); 
            if d[2] < -0.3 and math.hypot(d[0], d[1] * 1.05) < 0.66 or np.linalg.norm(q) < 466: continue
            j1 = math.sin(n * 2.1 + r * 1.3); fill(w, q, W.unit(d + P(0.05 * j1, 0, 0)), W.unit(P(-d[2], 0, d[0])), (94, 9, math.tau * 540 * math.cos(ph) / k * 0.96), W.BLUE if (2 * n + 3 * r) % 9 == 0 else COACH if (n + 2 * r) % 13 == 0 else HEN, "it is quite a cold chicken", 446, 1130)
    for n in range(24): b = math.tau * n / 24; q = P(math.cos(b) * 392, math.sin(b) * 330, -420); (ball(q * (478 / np.linalg.norm(q)) + P(0, 0, -44 - 10 * (n % 3)), P(48, 42, 46), W.BLUE if n % 3 == 0 else SNOW, "he stuffed it with his own hands", 26, 11))
    for e in (-1, 1):
        tube(w, [P(e * 440, 260, -200), P(e * 600, 460, -330), P(e * 640, 640, -400), P(e * 600, 790, -420)], [170, 150, 90, 56], HEN, "its legs are up in the air", 13, 60, lambda t, k: W.BLUE if k % 5 == 0 else HEN); ball(P(e * 590, 850, -425), P(74, 56, 70), COACH, "its legs are up in the air", 30, 13); [fill(w, P(e * 590 + math.cos(b) * 70, 806, -425 + math.sin(b) * 70), W.unit(P(math.cos(b), -0.6, math.sin(b))), UP, (38, 12, 54), W.BLUE if n % 2 else SNOW, "its legs are up in the air", 446, 1130) for n in range(9) for b in [math.tau * n / 9]]
        [fill(w, P(e * (610 + 40 * m), 60 - 90 * j_ + 20 * m, -160 + 70 * j_), W.unit(P(e, 0.2, -0.4)), W.unit(P(e * 0.3, -1, 0.5)), (62, 15, 84), W.BLUE if m == 1 and j_ % 2 else HEN, "it is quite a cold chicken", 446, 1130) for m in range(3) for j_ in range(4) if np.linalg.norm(P(e * (610 + 40 * m), 60 - 90 * j_ + 20 * m, -160 + 70 * j_)) < 1080]
    # that is him, he has got down on his knees, and that is his friend in the coach
    FY = -760; c = P(-260, FY + 20, -640); f = W.unit(P(0.5, 0, 0.6)); sit(w, c, f, COACH, 1.9, ((1.0, 2.4), (1.0, 2.1)), "he stuffed it with his own hands"); hd(c + UP * 232, 52, W.unit(f + UP * 0.4), W.BLUE, COACH, "he stuffed it with his own hands", False); [fill(w, c + UP * (284 + 30 * m), UP, f, (120 if m == 0 else 74, 26, 120 if m == 0 else 74), W.BLUE if m == 1 else COACH, "he stuffed it with his own hands", 446, 1130) for m in range(3)]; [fill(w, c + UP * 176 + P(math.cos(b), 0, math.sin(b)) * 62, W.unit(UP + P(math.cos(b), 0, math.sin(b)) * 0.3), P(math.cos(b), 0, math.sin(b)), (36, 13, 44), W.BLUE, "he stuffed it with his own hands", 446, 1130) for b in [math.tau * n / 11 for n in range(11)]]
    c = P(400, FY + 170, -470); [fill(w, c + n_ * 118 + s_ * (i - 1) * 78 + UP * (j_ - 1.5) * 76, n_, UP, (72, 13, 72), W.BLUE if (i + j_) % 4 == 0 else SNOW if j_ == 2 and i == 1 else COACH, "his friend was in the coach", 446, 1130) for n_ in (X, -X, Z, -Z) for s_ in [P(-n_[2], 0, n_[0])] for i in range(3) for j_ in range(4)]; [fill(w, c + P(e * 90 + math.cos(b) * 66, -160 + math.sin(b) * 66, g * 146), P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (26, 18, 36), W.BLUE if n % 3 == 0 else COACH, "his friend was in the coach", 446, 1130) for e in (-1, 1) for g in (-1, 1) for n in range(10) for b in [math.tau * n / 10]]
    beast(w, P(660, FY + 20, -470), UP, W.unit(P(0.6, 0, -0.8)), COACH, 1.05, legs=88, neck=(70, 80), ears=30, nose=48, tail=((-20, -10), (-26, -58)), part="his friend was in the coach")
    # and that is the ghost, and it is not him, it is the chicken
    c = P(-40, 830, 60); [fill(w, c + P(math.cos(b) * R, y, math.sin(b) * R * 0.8), W.unit(P(math.cos(b), 0.3, math.sin(b))), UP, (max(16, math.tau * R / k * 0.84), 12, 46), W.BLUE if (n + j_) % 2 else SNOW, "and that is a ghost and it is the chicken", 446, 1130) for (j_, y, R, k) in ((0, -60, 86, 9), (1, -8, 104, 11), (2, 44, 84, 9)) for n in range(k) for b in [math.tau * n / k]]; tube(w, [c + P(-80, 60, 0), c + P(-120, 130, -10), c + P(-130, 180, -10)], [44, 34, 30], SNOW, "and that is a ghost and it is the chicken", 7, 40, lambda t, k: W.BLUE if k % 2 else SNOW); [fill(w, c + P(-176 - 20 * m, 184, -10), Z, X, (22 - 6 * m, 20, 20), COACH, "and that is a ghost and it is the chicken", 446, 1130) for m in range(2)]
    # it is all snow
    for i in range(60): a = i * W.GOLDEN; y = -640 + 1500 * ((i * 0.7549) % 1); R = 720 + 210 * ((i * 0.5698) % 1); q = P(math.cos(a) * R, y, math.sin(a) * R); (fill(w, q, W.unit(P(math.sin(i), 1, math.cos(i))), W.unit(P(math.cos(i * 1.3), 0, math.sin(i * 1.3))), (40, 12, 40), W.BLUE if i % 3 == 0 else SNOW, "it was snowing", 446, 1130) if 640 < np.linalg.norm(q) < 1080 and not (q[2] < -300 and abs(q[0]) < 420) else None)
    for r in range(9): R = 60 + 92 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, W.unit(P(0.16 * math.sin(4 * a), 1, 0.16 * math.cos(3 * a + r))), P(-math.sin(a), 0, math.cos(a)), (87, 13, math.tau * R / k * 0.92), W.BLUE if (n + 2 * r) % 5 == 0 else COACH if (n // 2 + r) % 6 == 0 else SNOW, "it was snowing", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY + 16 * math.sin(3 * a + r), math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he stuffed it with his own hands", "his friend was in the coach", "and that is a ghost and it is the chicken")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "chicken": eye([0, 200, -1950], [0, 20, 0], 66),
    "lord": eye([-850, -150, -1700], [-120, -480, -560], 44),
    "ghost": eye([500, 1100, -1350], [0, 740, 0], 46),
}
PARTS = {"nucleus": "Druse", "membrane": "Icicles", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Elasmotherium", "Charge", 2), ("Bison", "Mass", 2), ("Waxwing", "Space", 3), ("Narwhal", "Charge", 2), ("Stag", "Time", 2))]
HIVES = []
