"""One o'clock, that is one. Two o'clock, that is one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hedidonemileeveryhourandhefellasleepstandingup"
SEED = 3969
NAME = "A Thousand Miles in a Thousand Hours and He Got Thinner"
DESCRIPTION = "It is a man and he is walking, and he is nearly asleep. And there was a bet, and it was an enormous one. And he had to do a mile, every hour, for a thousand hours, and that is six weeks. And you could not do two and have a rest, it had to be one in every hour, and it was all night as well. And so he did one at the end of the hour, and then he did the next one straight away, and then he had a sleep. And there were gas lamps so that he could see, and he had pistols, because people had bet that he would not. And his man had to hit him with a stick to get him up. And it was in front of the inn, and they had thousands of people, and there was not a bed. And he lost two stone. And he did it, and he had fifteen minutes left. And then he had a bath."
SUBJECT = "Captain Robert Barclay Allardice, a thousand miles in a thousand successive hours, Newmarket 1809, pedestrianism, wager"
ORIGIN = {
    "maker": "a man, he is asleep, no, he is walking, it is both",
    "today": "come on, captain, that is another one, up you get",
    "needs": "a chicken leg, he can eat it going along",
}
MOON, WALKER, ROAD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it is six weeks, and those are all of the moons, and the core is the next hour, it is always the next hour
    PM = "it was a thousand hours and it was all night as well"
    for i in range(42):
        a = math.tau * i / 42 - math.pi / 2; ph = i / 42 * 1.42 % 1; c = P(math.cos(a) * 780, math.sin(a) * 690 + 90, 260 - 60 * math.sin(a)); 
        if c[1] < -420 or np.linalg.norm(c) > 1010: continue
        lit = math.cos(math.tau * ph); sg = 1 if ph < 0.5 else -1
        ball(c, P(49, 49, 40), MOON, PM, 25, 13, lambda q: MOON if q[0] * sg > lit * math.sqrt(max(0, 1 - q[1] ** 2)) else W.BLUE)
    # that is where he walks, it is half a mile and then you turn round, and it goes right round and round
    tl = 0.30; ex = P(1, 0, 0); ey = W.unit(P(0, tl, 1)); en = W.unit(np.cross(ey, ex)); cy = P(0, -120, 0)
    for g in range(4):
        R = 560 + 78 * g; k = round(math.tau * R / 82)
        for n in range(k):
            a = math.tau * n / k; q = cy + (ex * math.cos(a) + ey * math.sin(a)) * R
            if np.linalg.norm(q) > 474: fill(w, q, en, -ex * math.sin(a) + ey * math.cos(a), (74, 19, math.tau * R / k * 0.92), W.BLUE if (n + 2 * g) % 9 == 0 else MOON if g in (0, 3) and n % 3 == 0 else ROAD, "it was one mile and then it was another one", 446, 1130)
    # there he is, that is the first week, and that is the last one, look how thin he is
    for i in range(10):
        a = math.radians(-128 + 33 * i); d = ex * math.cos(a) + ey * math.sin(a); T = -ex * math.sin(a) + ey * math.cos(a); t = i / 9; c = cy + d * 678 + en * 20; u = W.unit(en + T * (0.10 + 0.75 * t)); K = 1.65; PW = "he fell asleep and he was still walking"
        man(w, c, u, T, WALKER, K, ((1.0, 0.5 + 0.9 * (1 - t)), (0.8, 0.4)), 0.85 - 0.3 * t, part=PW); h = c + u * 322 + T * 26 * t; hd(h, 47, W.unit(T - u * 0.8 * t), W.BLUE, ROAD, PW, False)
        rr = 78 * (1 - t) + 6; ([fill(w, c + u * (178 + 38 * m) + (T * math.cos(b) + d * math.sin(b)) * rr * (1, 0.9)[m % 2], T * math.cos(b) + d * math.sin(b), u, (math.tau * rr / 9 * 0.9, 13, 35), W.BLUE if (n + m) % 5 == 0 else WALKER, PW, 446, 1130) for m in range(3) for n in range(9) for b in [math.tau * n / 9]] if rr > 44 else None); [fill(w, h + u * (40 + 26 * m), u, T, ((88, 52)[m], 17, (88, 52)[m]), WALKER if m else W.BLUE, PW, 446, 1130) for m in range(2)]
        if i % 3 == 1: m_ = c - T * 150 + d * 40; man(w, m_, u if t < 0.6 else en, T, ROAD, 1.35, ((0.9, 2.8), (0.4, 0.6)), 0.6, part="his man had to hit him with a stick to get him up"); hd(m_ + (u if t < 0.6 else en) * 264, 42, T, W.BLUE, MOON, "his man had to hit him with a stick to get him up", False); rod(m_ + (u if t < 0.6 else en) * 300 + T * 60, m_ + (u if t < 0.6 else en) * 330 + T * 190, 16, MOON, "his man had to hit him with a stick to get him up", 44, 2)
    # those are the lamps, so that he can see, and nobody can jump out
    for i in range(8): a = math.radians(-106 + 45 * i); d = ex * math.cos(a) + ey * math.sin(a); c = cy + d * 880; rod(c - en * 20, c + en * 210, 24, ROAD, "there were gas lamps because people had bet that he would not", 54, 4); ball(c + en * 260, P(44, 54, 44), MOON, "there were gas lamps because people had bet that he would not", 26, 13); fill(w, c + en * 330, en, ex, (74, 22, 74), ROAD, "there were gas lamps because people had bet that he would not", 446, 1130)
    # and that is the inn, and there is not a bed left, they are sleeping on the roof
    FY = -800
    for (hx, z0, wd, ht, C) in ((-430, -430, 4, 3, ROAD), (0, -560, 5, 3, WALKER), (430, -430, 4, 3, ROAD)):
        for m in range(ht):
            for i in range(wd): q = P(hx + (i - (wd - 1) / 2) * 86, FY + 60 + 82 * m, z0); (fill(w, q, -Z, UP, (81, 21, 77), W.BLUE if (i + m) % 2 and m == 1 else C, "they came to look and there was not a bed left", 446, 1130) if 474 < np.linalg.norm(q) < 1100 else None)
        for e in (-1, 1): [fill(w, P(hx + (i - (wd - 1) / 2) * 86, FY + 60 + 82 * ht - 8 + 40 * (1 if e < 0 else 0) + 0, z0 + 40 + 50 * e * 0.8 + 20), W.unit(P(0, 1, -0.8 if e < 0 else 0.8)), X, (100, 17, 81), W.BLUE if (i + e) % 4 == 0 else MOON, "they came to look and there was not a bed left", 446, 1130) for i in range(wd)]
    for i in range(24):
        a = math.tau * ((i * 0.618) % 1); R = 560 + 270 * ((i * 0.7549) % 1); q = P(math.cos(a) * R, FY + 14, math.sin(a) * R)
        if (q[2] < -330 and abs(q[0]) < 640 and q[2] > -620) or np.linalg.norm(q) > 1060: continue
        f2 = W.unit(P(-q[0], 0, -q[2])); C = (WALKER, ROAD, MOON)[i % 3]; [fill(w, q + UP * (34 + 50 * g) + P(math.cos(b), 0, math.sin(b)) * (46 - 8 * g), P(math.cos(b), 0, math.sin(b)), UP, (46, 13, 46), C, "there were thousands of people and they had all got money on it", 446, 1130) for g in range(2) for b in [math.tau * n / 6 for n in range(6)]]; hd(q + UP * 150, 36, f2, W.BLUE, (ROAD, MOON, WALKER)[i % 3], "there were thousands of people and they had all got money on it", i % 4 == 0); fill(w, q + UP * 196, UP, f2, (66, 22, 66), C, "there were thousands of people and they had all got money on it", 446, 1130)
    for r in range(11): R = 50 + 88 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, W.unit(P(0.1 * math.sin(n * 2.1), 1, 0.1 * math.cos(n * 1.7 + r))), P(-math.sin(a), 0, math.cos(a)), (82, 11, math.tau * R / k * 0.9), W.BLUE if (n * 2 + r) % 9 == 0 else WALKER if (n + r) % 3 == 0 else ROAD if (n + r) % 3 == 1 else MOON, "it was grass and it was wet in the night", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY + 6 * math.sin(n * 2.7 + r), math.sin(a) * R)] if np.linalg.norm(q) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he fell asleep and he was still walking", "his man had to hit him with a stick to get him up", "there were gas lamps because people had bet that he would not", "it was a thousand hours and it was all night as well")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "round": eye([0, 350, -1950], [0, -60, 0], 72),
    "walking": eye([-300, 250, -1750], [-250, -200, -480], 46),
    "moons": eye([700, -500, -1500], [0, 100, 100], 66),
}
PARTS = {"nucleus": "Clocks", "membrane": "Gaslights", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Orthocone", "Space", 4), ("Platypus", "Mass", 1), ("Lemur", "Mass", 3), ("Axolotl", "Time", 3), ("Acherontia", "Charge", 4))]
HIVES = []
