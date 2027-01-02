"""Somebody has got up early and made everything.

It is the only meal that is mostly made of circles.
"""
import math

import numpy as np

import land
import world as W

KEY = "breakfast"
SEED = 1409
NAME = "Before It Goes Cold"
DESCRIPTION = "Breakfast for a giant is laid out all round the world. Hoops of cereal rain into a bowl and every hoop is wide enough to fly through. Slices of toast stand in their rack like a row of doors, honey comes off the dipper in one long rope and coils where it lands, and the yolk is still soft."
ORIGIN = {
    "maker": "a colony whose every part is somebody else's favourite",
    "today": "one fruit at a time (Pomegranate), or tea for giants and nothing to eat with it",
    "needs": "a table with nobody at it yet",
}
H = W.frame([0.58, 0.49, 0.65], [0.9, -0.3, -0.3])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(8)]


def axes(k, turn=0.0):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 0.9 * k + turn
    x = a * math.cos(t) + b * math.sin(t)
    return d, x, np.cross(d, x)


def turned(w, c, A, prof, team, thick=7, fill=0.92, size=27, skip=None, inside=False):
    """A thing thrown on a wheel: hoops of panels between the points of an outline of (radius, height)."""
    for j, ((r0, h0), (r1, h1)) in enumerate(zip(prof, prof[1:])):
        L = math.hypot(r1 - r0, h1 - h0)
        m = max(1, round(L / size))
        for q in range(m):
            f = (q + 0.5) / m
            r, h = r0 + (r1 - r0) * f, h0 + (h1 - h0) * f
            if r < 7:
                continue
            slope = (r1 - r0) / L
            n = max(5, round(math.tau * r / size))
            low = r - abs(slope) * L / m / 2 * 0.94
            for i in range(n):
                e = math.tau * (i + 0.5 * (q % 2)) / n
                if skip and skip(e, h):
                    continue
                o = A[0] * math.cos(e) + A[1] * math.sin(e)
                up = W.unit(o * (r1 - r0) + A[2] * (h1 - h0))
                t = team(j, i, h, e) if callable(team) else team
                w.plate(c + o * r + A[2] * h, np.cross(np.cross(A[2], o), up), up, (math.tau * max(5, low) / n * fill, thick, L / m * 0.94), t)


def hoop(w, c, ax, r, fat, team, n=10, m=5):
    """A little ring of dough."""
    a, b = W.tangent_pair(ax)
    for i in range(n):
        e = math.tau * i / n
        o = a * math.cos(e) + b * math.sin(e)
        t = np.cross(ax, o)
        for j in range(m):
            f = math.tau * j / m
            u = o * math.cos(f) + ax * math.sin(f)
            w.plate(c + o * r + u * fat, u, t, (math.tau * fat / m * 0.86, 4, math.tau * (r + fat * math.cos(f)) / n * 0.86), team)


def plate(w, k, r, hue, h=0):
    d, x, y = axes(k)
    w.part = "dish"
    turned(w, d * (G0 + h), np.array([x, y, d]), [(r * 0.30, 9), (r * 0.62, 9), (r * 0.78, 18), (r, 27)], lambda j, i, h, e: hue if j == 2 else W.BLUE, 6)


def cereal(w, k):
    d, x, y = axes(k)
    A = np.array([x, y, d])
    a, b, c3 = (W.TEAMS[(k + i) % 3] for i in range(3))
    c = d * G0
    w.part = "bowl"
    turned(w, c, A, [(62, 6), (70, 22), (128, 62), (158, 112), (170, 166)], lambda j, i, h, e: a if j == 3 and h > 140 else b if j == 2 and i % 4 < 2 else W.BLUE, 8)
    w.part = "milk"
    for r in (24, 52, 80, 108, 136):
        n = int(math.tau * r / 28)
        for i in range(n):
            e = math.tau * i / n
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(c + o * r + d * (118 + 3 * math.sin(r / 9)), d, np.cross(d, o), (25, 5, math.tau * (r - 12) / n * 0.95), W.BLUE)
    rng = np.random.default_rng(SEED)
    w.part = "loop"
    put = []
    for i in range(3000):                                         # floating, and falling
        fall = len(put) >= 4
        e, r = rng.uniform(0, math.tau), rng.uniform(0, 115) if not fall else rng.uniform(0, 95)
        h = 128 if not fall else rng.uniform(215, 640)
        p = c + (x * math.cos(e) + y * math.sin(e)) * r * (0.8 if not fall else 0.7 + h / 330) + d * h
        if any(np.linalg.norm(p - q) < 92 for q in put):
            continue
        put.append(p)
        ax = W.unit(d + (0.12 if not fall else 0.9) * rng.normal(size=3))
        hoop(w, p, ax, 33.0, 9.0, (a, b, c3)[len(put) % 3])
        if len(put) == 27:
            break
    s = c + x * 60 + d * 130                                     # a spoon, leaning on the rim
    g = W.unit(x * 0.80 + d * 0.62)
    w.part = "spoon"
    w.rod([s + g * 20, s + g * 290], 13, 7, 30, c3, normal=np.cross(g, y), fill=0.94)
    for i in range(12):
        e = math.tau * i / 12
        o = g * math.cos(e) * 44 + y * math.sin(e) * 30
        w.plate(s - g * 24 + o, W.unit(np.cross(g, y) + W.unit(o) * 0.6), W.unit(-g * 44 * math.sin(e) + y * 30 * math.cos(e)), (18, 5, 19), c3)


def toast(w, k):
    """Six slices, each a crust round a crumb, standing in a wire rack. One has been bitten."""
    d, x, y = axes(k)
    a, b, c3 = (W.TEAMS[(k + i) % 3] for i in range(3))
    P = []                                                       # the shape of a loaf from the end
    for u, v in ((-78, 0), (78, 0), (78, 118), (92, 138), (90, 166), (66, 186), (0, 194), (-66, 186), (-90, 166), (-92, 138), (-78, 118)):
        P.append((u, v))
    P = np.array(P, float)
    for s in range(6):
        c = d * (G0 + 48) + y * (s - 2.5) * 64
        bit = s == 4
        w.part = "crust"
        Q = W.resample(np.array([[*p, 0.0] for p in [*P, P[0]]]), 25)[:, :2]
        for p, q in zip(Q, Q[1:]):
            m, g = (p + q) / 2, q - p
            if bit and math.hypot(m[0] - 88, m[1] - 158) < 62:
                continue
            g3 = W.unit(x * g[0] + d * g[1])
            w.plate(c + x * m[0] + d * m[1], np.cross(y, g3), g3, (24, 9, np.linalg.norm(g) * 0.92), a if s % 2 else b)
        w.part = "crumb"
        for j in range(6):                                       # the crumb is left open in the middle, where the butter went through
            v = 15 + 29 * j
            wide = 66 if v < 118 else 78 if v < 165 else 58
            for i in range(-2, 3):
                u = i * wide * 0.42
                if (abs(i) < 2 and 1 <= j <= 4) or (bit and math.hypot(u - 88, v - 158) < 76):
                    continue
                w.plate(c + x * u + d * v, y, x, (26.5, 8, wide * 0.42 * 0.93), W.BLUE)
    w.part = "rack"
    for z in (1, -1):
        w.rod([d * (G0 + 38) + x * z * 62 - y * 205, d * (G0 + 38) + x * z * 62 + y * 205], 9, 9, 32, c3, normal=d, fill=0.95)
        for f in (1, -1):
            w.plate(d * (G0 + 14) + x * z * 62 + y * f * 170, x, d, (14, 14, 38), c3)
    for s in range(7):
        u = [d * (G0 + 47) + y * (s - 3) * 64 + x * math.cos(e) * 46 + d * math.sin(e) * 120 for e in np.linspace(0.08, math.pi - 0.08, 12)]
        w.rod(W.resample(np.array(u), 25), 6, 6, 25, c3, normal=y, fill=0.92)


def eggs(w, k):
    """Two, fried, in a pan. The whites have run together."""
    d, x, y = axes(k)
    a, b, c3 = (W.TEAMS[(k + i) % 3] for i in range(3))
    A = np.array([x, y, d])
    c = d * (G0 + 12)
    w.part = "pan"
    turned(w, c, A, [(150, 2), (172, 26), (196, 60)], lambda j, i, h, e: a if j else W.BLUE, 9)
    turned(w, c - d * 4, A, [(148, 0), (24, 0)], a, 6)
    g = W.unit(x + d * 0.30)
    w.rod([c + x * 200 + d * 48, c + x * 200 + d * 48 + g * 250], 26, 13, 34, b, normal=np.cross(g, y), fill=0.95)
    for i in range(12):
        e = math.tau * i / 12
        p = c + x * 200 + d * 48 + g * 262
        o = g * math.cos(e) + y * math.sin(e)
        w.plate(p + o * 27 + g * 14, o, np.cross(np.cross(g, y), o), (13, 7, 13), b)
    for z, r in ((1, 40), (-1, 44)):
        m = c + y * z * 68 - x * 12 * z
        w.part = "yolk"
        turned(w, m + d * 14, A, [(r, 0), (r * 0.94, r * 0.36), (r * 0.66, r * 0.72), (r * 0.10, r * 0.88)], c3, 8, 0.90, 21)
    w.part = "white"
    for i, p in enumerate(W.fibonacci(4200)):                    # one skirt round both, thick near the yolk and frilled at the edge
        if p[2] < 0.93:
            continue
        u, v = p[0] * 420, p[1] * 420
        q = min(math.hypot(u + 12 * z, v - 68 * z) for z in (1, -1))
        e = math.atan2(v, u)
        edge = 92 + 11 * math.sin(3 * e) + 9 * math.sin(7 * e + 1)
        if 50 < q < edge:
            w.plate(c + x * u + y * v + d * (11 + 2 * math.sin(q / 9)), d, W.unit(x * -math.sin(e) + y * math.cos(e)), (18, 6, 19), W.BLUE)


def honey(w, k):
    """A dipper held high over a jar with the lid off. Honey is so thick that it does not splash, it coils, like rope let down on a deck."""
    d, x, y = axes(k)
    a, b, c3 = (W.TEAMS[(k + i) % 3] for i in range(3))
    A = np.array([x, y, d])
    c = d * G0
    w.part = "jar"
    turned(w, c, A, [(96, 6), (112, 22), (112, 60)], a, 8)
    for i in range(14):                                          # glass, so only its ribs
        e = math.tau * i / 14
        o = x * math.cos(e) + y * math.sin(e)
        w.rod([c + o * 112 + d * 64, c + o * 112 + d * 158, c + o * 92 + d * 190], 9, 6, 32, W.BLUE, normal=np.cross(d, o), fill=0.94)
    turned(w, c, A, [(94, 192), (94, 222)], b, 8)
    w.part = "level"
    turned(w, c, A, [(94, 104), (28, 104)], c3, 7)
    lid = W.unit(d * G0 + x * 215) * (G0 + 12)
    turned(w, lid, A, [(98, 0), (98, 26)], b, 8)
    turned(w, lid, A, [(98, 30), (24, 30)], lambda j, i, h, e: b if i % 3 else W.BLUE, 7)
    q = 0.42                                                     # the dipper
    g = d * math.cos(q) - x * math.sin(q)
    s = np.cross(y, g)
    m = d * (G0 + 420) - x * 10
    B = np.array([s, y, g])
    w.part = "dipper"
    for j in range(6):
        r = 58 * math.sqrt(1 - ((j - 2.5) / 3.6) ** 2)
        turned(w, m + g * (j - 2.5) * 25, B, [(r, -6), (r, 7)], b if j % 2 else a, 9)
        turned(w, m + g * (j - 2.5) * 25, B, [(r - 6, 0), (r - 26, 0)], W.BLUE, 8)
    w.rod([m - g * 72, m + g * 330], 15, 15, 34, W.BLUE, normal=y, fill=0.95)
    w.part = "honey"
    low = m - g * 80
    T = [low * (1 - f) + (c + d * 214) * f + (x * math.sin(5 * f) + y * math.cos(4 * f)) * 5 for f in np.linspace(0, 1, 12)]
    T += [c + d * (206 - 30 * f) + (x * math.cos(f * 26) + y * math.sin(f * 26)) * (14 + 38 * f) for f in np.linspace(0.02, 1, 90)]
    T = W.resample(np.array(T), 23)
    for i in range(len(T) - 1):
        u = W.unit(T[i + 1] - T[i])
        n = d if abs(u @ d) < 0.7 else y
        w.plate((T[i] + T[i + 1]) / 2, n, u, (13, 9, 21.5), c3)
    for i in range(5):
        w.plate(m - g * 74 + (s * math.cos(1.26 * i) + y * math.sin(1.26 * i)) * 24, g, s * math.cos(1.26 * i) + y * math.sin(1.26 * i), (20, 13, 24), c3)


def cakes(w, k):
    """A stack of seven, syrup down the sides, butter on top."""
    d, x, y = axes(k)
    a, b, c3 = (W.TEAMS[(k + i) % 3] for i in range(3))
    plate(w, k, 208, b)
    A = np.array([x, y, d])
    rng = np.random.default_rng(SEED + 5)
    for j in range(7):
        off = 9 * rng.normal(size=2)
        c = d * (G0 + 30 + 41 * j) + x * off[0] + y * off[1]
        w.part = "cake"
        turned(w, c, A, [(119, 0), (131, 17), (119, 34)], a, 8)
        if j in (0, 6):
            turned(w, c, A, [(119, 35 if j else 0), (40, 38 if j else 0)], a if j else W.BLUE, 7)
    top = d * (G0 + 30 + 41 * 7)
    w.part = "syrup"
    for i in range(11):
        e = math.tau * i / 11 + 0.2
        o = x * math.cos(e) + y * math.sin(e)
        n = 1 + int(4.5 * abs(math.sin(2.3 * i + 0.6)))
        w.plate(top + o * 122 + d * 5, W.unit(d + 0.5 * o), np.cross(d, o), (30, 8, 27), c3)
        for z in range(n):
            w.plate(top + o * 146 - d * (18 + 31 * z), o, d, (22 - 2 * z, 9, 28.5), c3)
        w.plate(top + o * 146 - d * (18 + 31 * n - 6), o, d, (13, 13, 13), c3)
    w.part = "butter"
    for u in (-1, 1):
        for v in (-1, 1):
            w.plate(top + d * 24 + x * u * 16 + y * v * 16, d, x, (29, 26, 29), b)


def boiled(w, k):
    """In a cup, with its hat off, and soldiers waiting."""
    d, x, y = axes(k)
    a, b, c3 = (W.TEAMS[(k + i) % 3] for i in range(3))
    A = np.array([x, y, d])
    c = d * G0
    w.part = "cup"
    turned(w, c, A, [(78, 5), (60, 16), (26, 40), (30, 70), (84, 112), (98, 160)], lambda j, i, h, e: a if j in (0, 4) else W.BLUE if j % 2 else b, 8)
    w.part = "egg"
    turned(w, c, A, [(92, 172), (90, 206), (78, 240)], W.BLUE, 8)
    turned(w, c, A, [(66, 238), (52, 236), (34, 226)], c3, 8)
    turned(w, c, A, [(26, 216), (10, 214)], c3, 7, 0.9, 18)
    lid = c + x * 205 + d * 40                                   # the hat, lying where it fell
    n = W.unit(d * 0.55 + x * 0.8)
    s = W.unit(np.cross(y, n))
    turned(w, lid, np.array([s, np.cross(n, s), n]), [(74, 0), (62, 34), (38, 58), (10, 68)], lambda j, i, h, e: b if j == 0 else W.BLUE, 7)
    w.part = "crust"
    for i, (e, tip, up) in enumerate(((2.2, 0.0, 0), (3.1, 0.0, 0), (4.0, 0.0, 0), (0.95, 0.75, 1))):
        o = x * math.cos(e) + y * math.sin(e)
        t = np.cross(d, o)
        if up:                                                   # this one is in
            p, g = c + o * 34 + d * 238, W.unit(d + 0.62 * o)
        else:
            p, g = c + o * 150 + d * 22, o
        m = np.cross(g, t)
        for j in range(5):
            for z in (1, -1):
                w.plate(p + g * (15 + 29 * j) + t * z * 13, m, g, (24, 23, 27), (a, W.BLUE)[(j + (z > 0)) % 2] if j else c3)


def juice(w, k):
    """A tall glass, a straw to go down, half an orange, and a slice on the rim."""
    d, x, y = axes(k)
    a, b, c3 = (W.TEAMS[(k + i) % 3] for i in range(3))
    A = np.array([x, y, d])
    c = d * G0 - x * 60
    w.part = "glass"
    for i in range(12):
        e = math.tau * i / 12
        o = x * math.cos(e) + y * math.sin(e)
        w.rod([c + o * 72 + d * 10, c + o * 98 + d * 330], 7, 6, 36, W.BLUE, normal=o, fill=0.95)
    for h, r in ((10, 72), (330, 98)):
        turned(w, c, A, [(r + 1, h - 6), (r + 2, h + 8)], a, 7)
    w.part = "juice"
    for h in (40, 96, 152, 208):
        r = 60 + 26 * h / 330
        turned(w, c, A, [(r - 2, h), (r + 1, h + 26)], c3, 6)
    turned(w, c, A, [(74, 238), (22, 238)], c3, 6)
    g = W.unit(d + 0.32 * y)
    w.part = "straw"
    P = [c - y * 44 + d * 40 + g * 34 * i for i in range(13)]
    for i in range(12):
        for z in range(6):
            e = math.tau * z / 6
            o = x * math.cos(e) + np.cross(g, x) * math.sin(e)
            w.plate((P[i] + P[i + 1]) / 2 + o * 20, o, g, (18.5, 4, 32), b if (i + z) % 3 else W.BLUE)

    def slice_(m, n, u, r):
        v = np.cross(n, u)
        w.part = "orange"
        cnt = int(math.tau * r / 25)
        for i in range(cnt):
            e = math.tau * i / cnt
            o = u * math.cos(e) + v * math.sin(e)
            w.plate(m + o * r, o, np.cross(n, o), (26, 8, math.tau * r / cnt * 0.92), a)
        for i in range(8):
            e = math.tau * (i + 0.5) / 8
            o = u * math.cos(e) + v * math.sin(e)
            for f in (0.42, 0.72):
                w.plate(m + o * r * f, n, np.cross(n, o), (r * 0.27, 9, math.tau * r * (f - 0.13) / 8 * 0.82), c3)
    slice_(c + d * 352 + x * 98, W.unit(y + 0.2 * d), x, 62)
    slice_(c + x * 235 + d * 70, W.unit(d * 0.45 + x * 0.7 + y * 0.4), W.tangent_pair(W.unit(d * 0.45 + x * 0.7 + y * 0.4))[0], 88)


def berries(w, k):
    """A heap that has rolled: some in a small dish, the rest getting away."""
    d, x, y = axes(k)
    a, b, c3 = (W.TEAMS[(k + i) % 3] for i in range(3))
    A = np.array([x, y, d])
    w.part = "bowl"
    turned(w, d * G0, A, [(56, 6), (120, 44), (146, 88)], lambda j, i, h, e: b if j else W.BLUE, 8)
    spots = [(0, 0, 78, 40)] + [(math.cos(t) * 78, math.sin(t) * 78, 84, 36) for t in np.arange(6) * math.tau / 6] + [(math.cos(t) * 40, math.sin(t) * 40, 142, 36) for t in np.arange(3) * math.tau / 3 + 0.4] + [(0, 0, 200, 37)]
    spots += [(215, 40, 36, 38), (185, -110, 34, 34), (-215, 70, 36, 38), (-120, -200, 34, 36), (60, 225, 34, 35), (300, -20, 30, 36)]
    for i, (u, v, h, r) in enumerate(spots):
        q = math.hypot(u, v)
        n = d if q < 1e-6 or q < 150 else W.unit(d * G0 + x * u + y * v)
        c = d * (G0 + h) + x * u + y * v if q < 150 else n * (G0 + h)
        hue = (a, c3, a)[i % 3]
        s, t = W.tangent_pair(W.unit(n + 0.5 * math.sin(i) * x + 0.5 * math.cos(i) * y))
        g = np.cross(s, t)
        w.part = "berry"
        rows = 5
        for j in range(rows):
            f = math.pi * (j + 0.55) / (rows + 0.1)
            wide = r * 0.93 * math.sin(f)
            cnt = max(4, round(math.tau * wide / 24))
            for z in range(cnt):
                e = math.tau * (z + 0.5 * (j % 2)) / cnt
                o = g * math.cos(f) + (s * math.cos(e) + t * math.sin(e)) * math.sin(f)
                w.plate(c + o * r * 0.93, o, t * math.cos(e) - s * math.sin(e), (math.pi * r / rows * 0.80, 6, math.tau * wide / cnt * 0.80), W.BLUE if j == 0 else hue)


def ground(w):
    """A checked cloth."""
    for i, d in enumerate(W.fibonacci(2300) @ H.T):
        k = int(np.argmax([s @ d for s in SPOTS]))
        c, x, y = axes(k, 0.4)
        u, v = math.atan2(d @ x, d @ c) * G0, math.atan2(d @ y, d @ c) * G0
        p, q = int(math.floor(u / 62)) % 2, int(math.floor(v / 62)) % 2
        w.part = "cloth"
        g = W.unit(x - d * (x @ d))
        w.plate(d * (G0 - 14), d, g, (25, 5, 28), W.TEAMS[(k + 1) % 3] if p and q else W.BLUE)
        if i % 37 == 0 and math.hypot(u, v) > 215:
            w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 37) % 3])


MENU = (cereal, eggs, toast, honey, cakes, boiled, juice, berries)


def build(w):
    for k, make in enumerate(MENU):
        make(w, k)
    ground(w)
    land.first(w, "loop", "butter", "syrup", "yolk", "crust", "crumb", "honey", "dipper", "straw", "orange", "berry", "cake", "egg", "cup", "jar", "level", "bowl", "pan", "white", "juice", "glass", "spoon", "rack", "milk", "dish", "cloth")


def by(k, u, v, h, look=130, fov=80, lu=0):
    d, x, y = axes(k)
    return {"pos": (d * (G0 + h) + x * u + y * v).tolist(), "target": (d * (G0 + look) + x * lu).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "cereal": by(0, -150, 430, 330, 230),
    "eggs": by(1, -120, 260, 330, 20, 84),
    "toast": by(2, 300, 330, 300, 130),
    "honey": by(3, 60, 470, 360, 260),
    "cakes": by(4, 200, 340, 300, 170),
    "boiled": by(5, 60, 390, 360, 130),
    "juice": by(6, 120, 430, 290, 190),
    "berries": by(7, 120, 340, 260, 90),
}
PARTS = {"nucleus": "Feast", "membrane": "Setittofour", "cytoplasm": ("Bakery", "streams"), "sky": "Undertheotherarm"}
FLORA = [
    {"species": "Barley", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Tendril", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 6), ("Hummingbird", "Charge", 5), ("Silkmoth", "Space", 4), ("Swallow", "Time", 4))]
HIVES = []
