"""It is a man with no legs and he is as big as a field.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theycouldnotseewhatitwasuntiltheygotontheroof"
SEED = 3638
NAME = "He Did the Eyebrows With a Broom and He Ran Out of Ink"
DESCRIPTION = "They had stuck a lot of paper together, and it was a hundred and twenty mats big, and it was in front of the temple. And they had put straw under it. And everybody had come. And he came out, and he had rolled his trousers up. And he had got a tub of ink, and it was a barrel, really. And he had got a broom, and it was made out of reeds. And he dipped it in, and he ran. And he did a line, and he ran round and he did another one. And everybody said, what is it. And somebody said, it is a mountain. And somebody said, it is a boat. And he got a different broom, and he did a bit that was round, and it was as big as a pond. And a horse could have walked through the mouth. And you could not tell. And then somebody got up on the roof. And he shouted. And he said, it is the holy man, the one who sat and looked at a wall for nine years, and his legs dropped off. And they all got up on the roof. And he was looking at them. And he did not look very pleased. And afterwards he did two sparrows on one grain of rice, and nobody could see that one either."
SUBJECT = "Katsushika Hokusai painting a giant Daruma with a broom and barrels of ink on paper of 120 tatami before the Gokokuji temple in Edo, 1804, seen only from the roof."
ORIGIN = {
    "maker": "a man with a broom",
    "today": "somebody has just got up on the roof",
    "needs": "more ink",
}
INK, ROBE, ROOF = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    f0 = -Z                                                                   # it is the holy man, and he is as big as a field: the core is his nose
    def line(pts, wd, D, part, th=24):
        P_ = [np.array(q, float) for q in pts]
        for a, b in zip(P_, P_[1:]): L = b - a; n_ = max(1, round(np.linalg.norm(L) / 80)); [fill(w, a + L * (q + 0.5) / n_, -Z + 0.0 * UP, W.unit(L), (wd * (1 + 0.16 * math.sin(q * 1.9 + a[0])), th, np.linalg.norm(L) / n_ * 1.0), D, part, 446, 1130) for q in range(n_) if 497 < np.linalg.norm(a + L * (q + 0.5) / n_) < 1092]
    arc = lambda cx, cy, rx, ry, a0, a1, z, n=9: [(cx + math.cos(t) * rx, cy + math.sin(t) * ry, z) for t in np.radians(np.linspace(a0, a1, n))]
    for e in (-1, 1):
        for r, (R, wd) in enumerate(((190, 62), (96, 70))): line(arc(500 * e, 130, R * 1.15, R * 0.86, 0, 360, -260 - 30 * r, 13), wd, INK if r == 0 else W.BLUE, "he was looking at them and he did not look very pleased")
        ball(P(500 * e, 120, -330), 58, INK, "he was looking at them and he did not look very pleased", 22, 18)
        line([(170 * e, 380, -340), (360 * e, 500, -310), (600 * e, 510, -250), (810 * e, 370, -170)], 118, INK, "he did the eyebrows with a broom", 30); [line([(230 * e + 130 * e * q, 500 + 40 * math.sin(q * 1.3), -330 + 26 * q), (290 * e + 140 * e * q, 660 + 40 * math.sin(q * 1.3), -300 + 26 * q)], 34, INK, "he did the eyebrows with a broom") for q in range(4)]
        line([(250 * e, -470, -330), (470 * e, -560, -270), (560 * e, -420, -220)], 56, INK, "a horse could have walked through the mouth"); line([(850 * e, 330, 40), (930 * e, 80, 80), (860 * e, -190, 60)], 74, INK, "his legs had dropped off and he did not need them")
        line([(640 * e, 0, -200), (720 * e, -260, -180), (560 * e, -640, -160)], 46, INK, "a horse could have walked through the mouth")
    line(arc(0, -500, 300, 74, 180, 360, -430, 9), 60, INK, "a horse could have walked through the mouth"); line(arc(0, -520, 270, 60, 20, 160, -440, 7), 46, ROBE, "a horse could have walked through the mouth")
    for n in range(23): t = math.radians(188 + 164 * n / 22); q = (math.cos(t) * 470, -470 + math.sin(t) * 210, -250); line([q, (q[0] * 1.12, q[1] - 110, -230)], 26, INK, "a horse could have walked through the mouth", 18)
    for r in range(3):                                                        # and he had his robe up over his head
        for j in range(44): a = math.radians(-62 + 304 * j / 43); R = 1010 - 66 * r; c = P(math.cos(a) * R, math.sin(a) * R * 0.99, 130 - 90 * r); (fill(w, c, W.unit(P(-0.3 * math.cos(a), -0.3 * math.sin(a), -1)), P(-math.sin(a), math.cos(a), 0), (62, 24, 98), W.BLUE if (j + r * 3) % 7 == 0 else ROBE, "he sat and he looked at a wall for nine years", 446, 1130) if np.linalg.norm(c) < 1100 else None)
    for i in range(-9, 10):                                                   # they had stuck a lot of paper together
        for j in range(-9, 10): p = P(112 * i, 112 * j, 500 - 0.0002 * (112 * i) ** 2); (fill(w, p, -Z, X, (108, 10, 108), ROOF if (i * 2 + j) % 7 == 0 else W.BLUE, "they had stuck a lot of paper together", 446, 1130) if 500 < np.linalg.norm(p) < 1080 else None)
    for n in range(10):                                                       # and they all got up on the roof
        x = -780 + 173 * n; y = 0
        [fill(w, P(x + 0, -905 + 34 * m + 14 * abs(n - 4.5), -500 + 62 * m + 40 * abs(n - 4.5) * 0.3), W.unit(P(0, 1, -0.5)), X, (60, 24, 160), W.BLUE if (n + m) % 3 == 0 else ROOF, "they all got up on the roof", 446, 1130) for m in range(4) if np.linalg.norm(P(x, -905 + 34 * m + 14 * abs(n - 4.5), -500 + 62 * m)) < 1090]
        if n in (2, 3, 5, 6, 7): g = P(x, -850 + 14 * abs(n - 4.5), -470); (man(w, g, UP, Z, (ROBE, ROOF)[n % 2], 1.0 + 0.1 * (n % 3), ((1.0, 2.4), (0.4, 0.2)) if n % 2 else ((0.8, 1.4), (0.5, 0.3)), 0.4, part="they all got up on the roof"), hd(g + UP * 205, 36, Z, W.BLUE, ROOF, "they all got up on the roof")) if np.linalg.norm(g) < 1080 else None
    hk = P(690, -560, -480); man(w, hk, UP, W.unit(P(-0.8, 0.1, 0.4)), ROBE, 1.7, ((1.4, 0.9), (1.4, 1.1)), 1.5, part="he got a broom and he dipped it in and he ran"); hd(hk + UP * 330, 54, P(-0.8, 0, 0.3), W.BLUE, INK, "he got a broom and he dipped it in and he ran"); rod(hk + P(-60, 330, -40), hk + P(-300, -30, -20), 22, ROOF, "he got a broom and he dipped it in and he ran", 62); [fill(w, hk + P(-318 - 10 * v, -70 + 6 * v, -20 + 26 * v), P(0, 0, -1), P(0.4, 1, 0), (26, 22, 92), INK, "he got a broom and he dipped it in and he ran", 446, 1130) for v in range(-2, 3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he got a broom and he dipped it in and he ran", "he was looking at them and he did not look very pleased", "he did the eyebrows with a broom", "a horse could have walked through the mouth", "they all got up on the roof")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([0, 40, -2050], [0, -20, 0], 84),
    "broom": eye([860, -340, -1500], [360, -300, -160], 68),
    "roof": eye([-360, -560, -1650], [0, -160, 0], 80),
}
PARTS = {"nucleus": "Drums", "membrane": "Brambles", "cytoplasm": ("Splinter", "streams"), "sky": "Rooftops"}
FLORA = [
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Mass", 4), ("WaterStrider", "Space", 4), ("Jacana", "Charge", 4), ("Triturus", "Time", 4), ("Aix", "Space", 4))]
HIVES = []
