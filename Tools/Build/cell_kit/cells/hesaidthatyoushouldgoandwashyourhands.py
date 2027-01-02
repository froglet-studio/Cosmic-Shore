"""Do not go in there. No, there is not anybody in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidthatyoushouldgoandwashyourhands"
SEED = 3940
NAME = "There Was One in the Bath and He Did Not Tell the Visitors"
DESCRIPTION = "It is a bath and there is an alligator in it. And a man came to stay, and he was French, and he had been a hero in the war. And everywhere he went people gave him things. And somebody gave him that. And he had such a lot of luggage, so he left it with the president, and the president said that it could go in the bathroom, the one in the big room that was not finished. And it was there for months. And when there were visitors the president said, do you want to wash your hands, it is just through there. And then he waited. And they came out ever so fast. And he had not got many jokes, but he had that one."
SUBJECT = "John Quincy Adams, alligator in the White House bath in the East Room, gift from the Marquis de Lafayette, 1826"
ORIGIN = {
    "maker": "a visitor, he has come out ever so fast",
    "today": "do wash your hands, it is just through there",
    "needs": "soap, he has eaten the soap",
}
TILES, ALLIGATOR, BATH = W.TEAMS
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
    # it is a bath, and he is in it, and he goes all the way round, and the core is the bit in the middle
    BY = -430
    for r in range(8):
        y = BY + 62 * r; k = 34
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a), 0, math.sin(a)); A, B = 560 + 34 * r, 470 + 26 * r; q = P(d[0] * A, y, d[2] * B)
            if np.linalg.norm(q) < 468: continue
            fill(w, q, W.unit(P(d[0] / A, -0.0008, d[2] / B) ), W.unit(P(-d[2] * A, 0, d[0] * B)), (59, 13, math.tau * 540 / k * 0.9 * math.hypot(d[2] * A, d[0] * B) / 540), W.BLUE if (2 * n + 3 * r) % 11 == 0 else TILES if r == 5 else BATH, "it is a bath and it is not empty", 446, 1130)
    for n in range(38): a = math.tau * n / 38; d = P(math.cos(a), 0, math.sin(a)); fill(w, P(d[0] * 850, BY + 505, d[2] * 700), UP, W.unit(P(-d[2] * 850, 0, d[0] * 700)), (74, 27, math.tau * math.hypot(d[2] * 850, d[0] * 700) / 38 * 0.9), W.BLUE if n % 5 == 0 else BATH, "it is a bath and it is not empty", 446, 1130)
    for (x, z) in ((-430, -330), (430, -330), (-430, 330), (430, 330)): tube(w, [P(x, BY - 20, z), P(x * 1.2, BY - 130, z * 1.2), P(x * 1.12, BY - 230, z * 1.12), P(x * 1.28, BY - 300, z * 1.3)], [60, 52, 38, 50], BATH, "it has got feet as well", 8, 48, lambda t, k: W.BLUE if k == 3 else BATH)
    # there he is, and he has got a smile, and that is his tail over the side
    th = lambda t: math.radians(255 - 330 * t); PA = "there was an alligator in it"
    for i in range(44):
        t = i / 43; a = th(t); d = P(math.cos(a), 0, math.sin(a)); T = P(math.sin(a), 0, -math.cos(a)); rr = 122 * math.sin(math.pi * min(1, 0.30 + 0.62 * t)) * (1 if t < 0.55 else 1 - 0.8 * (t - 0.55) / 0.45); R = 640; y = BY + 560 + 26 * math.sin(i * 0.5)
        for n in range(max(5, round(math.tau * rr / 52))):
            K = max(5, round(math.tau * rr / 52)); b = math.tau * n / K; e = d * math.cos(b) + UP * math.sin(b); q = P(d[0] * 730, y, d[2] * 610) + e * rr; (fill(w, q, e, T, (math.tau * rr / K * 0.88, 12, 70), W.BLUE if (n + i) % 7 == 0 else BATH if math.sin(b) < -0.7 else ALLIGATOR, PA, 446, 1130) if 470 < np.linalg.norm(q) < 1105 else None)
        q = P(d[0] * 730, y + rr + 26, d[2] * 610); (fill(w, q, d, W.unit(UP + T * -0.4), (17, 40, 46), W.BLUE if i % 4 == 0 else TILES, PA, 446, 1130) if i % 2 == 0 and 2 < i < 40 else None)
    H = P(-190, BY + 640, -700); hf = W.unit(P(0.85, 0.18, -0.52)); hs = W.unit(np.cross(UP, hf)); hu = np.cross(hf, hs)
    for g in (1, -1): [fill(w, H + hf * (-40 + 66 * m) + hs * j_ * (62 - 4 * m) + hu * g * (38 + (16 * m if g > 0 else 9 * m)), W.unit(hu * g - hf * 0.22 * g), hf, (56 - 3 * m, 21, 61), W.BLUE if (m + j_) % 5 == 0 else ALLIGATOR, "he has got ever such a lot of teeth", 446, 1130) for m in range(6) for j_ in (-1, 0, 1)]; [fill(w, H + hf * (24 + 44 * m) + hs * e * (76 - 4 * m) + hu * g * (14 + 11 * m), hs * e, W.unit(hu), (19, 15, 30), W.BLUE, "he has got ever such a lot of teeth", 446, 1130) for m in range(7) for e in (-1, 1)]
    for e in (-1, 1): ball(H - hf * 20 + hs * e * 62 + hu * 92, P(38, 36, 34), ALLIGATOR, "he has got ever such a lot of teeth", 24, 12); ball(H + hf * 14 + hs * e * 68 + hu * 100, P(15, 17, 13), TILES, "he has got ever such a lot of teeth", 14, 11)
    # there are the taps, and there is the soap, and there is the water
    for e in (-1, 1): tube(w, [P(700 + 0 * e, BY + 540, e * 90), P(720, BY + 640, e * 90), P(700, BY + 720, e * 70), P(620, BY + 720, e * 60)], [24, 24, 24, 22], TILES, "those are the taps", 6, 42, lambda t, k: W.BLUE if k % 3 == 0 else TILES); [fill(w, P(720, BY + 660, e * 90) + P(math.cos(b), 0, math.sin(b)) * 56, UP, P(math.cos(b), 0, math.sin(b)), (24, 20, 46), W.BLUE, "those are the taps", 446, 1130) for b in (0, 1.57, 3.14, 4.71)]
    # that is a visitor, and he has come out, and that is the president, he is waiting
    FY = BY - 320; c = P(430, FY + 14, -690); f = W.unit(P(0.7, 0, -0.6)); man(w, c, UP, f, TILES, 1.8, ((0.2, 3.0), (0.4, 2.9)), 0.9, part="and he came out ever so fast"); hd(c + UP * 353, 52, f, W.BLUE, BATH, "and he came out ever so fast", False)
    c = P(-560, FY + 14, -560); f = W.unit(P(0.9, 0, -0.3)); man(w, c, UP, f, ALLIGATOR, 1.65, ((0.6, 0.6), (0.5, 0.5)), 0.05, part="the president was waiting outside"); hd(c + UP * 324, 48, f, W.BLUE, BATH, "the president was waiting outside", False)
    for r in range(10): R = 60 + 92 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (86, 13, math.tau * R / k * 0.9), W.BLUE if (n + r) % 4 == 0 else TILES if (n + r) % 2 else BATH, "it was the big room and it was not finished", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he has got ever such a lot of teeth", "and he came out ever so fast", "the president was waiting outside", "those are the taps", "it has got feet as well")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bath": eye([0, 600, -1900], [0, 40, 0], 66),
    "smile": eye([350, 500, -1750], [-60, 200, -680], 40),
    "above": eye([200, 1800, -700], [0, 0, 0], 60),
}
PARTS = {"nucleus": "Druse", "membrane": "Kites", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Phoenicopterus", "Charge", 4), ("Matamata", "Mass", 4), ("Sunbittern", "Space", 4), ("Catfish", "Time", 4), ("Gerris", "Mass", 4))]
HIVES = []
