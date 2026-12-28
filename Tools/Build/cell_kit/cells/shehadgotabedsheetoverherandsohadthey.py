"""It is all snow and there is somebody in it, and you can not see her.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadgotabedsheetoverherandsohadthey"
SEED = 3780
NAME = "They Were Looking for Somebody Who Did Not Look Like Snow"
DESCRIPTION = "There were two people who wanted to be in charge, and they were cousins. And she had nearly been. And they had had the crown out ready, and then the people in London had rung all the bells and run at the house, and she had left her dinner. And now she was in a castle, and he was all round it. And it had been three months. And there was not anything left to eat, and there was a hole in the roof. And it was nearly Christmas. And it snowed. And it snowed all day, and it was up to the window. And the river had gone hard. And she looked at it. And she said, have we got any sheets. And she put a white one on, and there were three knights, and they had a white one each. And they let them down the wall on a rope. And it was very quiet. And there were all his men, and they had fires, and they were stamping, and one of them blew a trumpet for something else. And four bits of the snow went past. And one of the soldiers looked up. And he said, did you see that. And the other one said, what. And they went across the river, on the top of it, and it creaked. And their feet did not even get wet. And they walked six miles, and she fell over a good many times. And then there was a horse. And in the morning somebody opened the gate and he went in, and he was very pleased. And he looked in all the rooms. And there was a bed, and it had not got any sheets."
SUBJECT = "The Empress Matilda's escape from the besieged Oxford Castle over the frozen Thames in a white cloak in December 1142."
ORIGIN = {
    "maker": "a lady who had nearly been the queen",
    "today": "four bits of the snow are going past",
    "needs": "another sheet, there is not one on the bed",
}
RIVER, CASTLE, FIRE = W.TEAMS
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
    # she was in a castle, and the core is the last light in it
    for i in range(12):
        a = math.radians(-20 + 200 * (i + 0.5) / 12); 
    def tower(cx, cz, R, y0, H, win=True):
        k = max(8, round(math.tau * R / 74))
        for m in range(round(H / 72)):
            for n in range(k): a = math.tau * (n + 0.5 * (m % 2)) / k; o = P(math.cos(a), 0, math.sin(a)); q = P(cx, y0 + 72 * m, cz) + o * R; (fill(w, q, o, UP, (math.tau * R / k * 0.9, 7, 67), FIRE if win and ((m % 4 == 3 and n % 3 == 1) or (m % 4 == 1 and n % 3 == 2)) else W.BLUE if (n * 3 + m) % 8 == 0 else CASTLE, "she was in a castle and he was all round it", 446, 1130) if 470 < np.linalg.norm(q) < 1090 else None)
        for n in range(k): a = math.tau * n / k; q = P(cx, y0 + 72 * round(H / 72) + 6, cz) + P(math.cos(a), 0, math.sin(a)) * (R + 14); (fill(w, q, P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / k * 0.8, 14, 62), FIRE, "she was in a castle and he was all round it", 446, 1130) if n % 2 and np.linalg.norm(q) < 1100 else None)
    tower(-640, -60, 190, -470, 1080); tower(640, 120, 150, -470, 720); tower(-300, 640, 150, -470, 900); tower(330, 660, 140, -470, 720)
    for (x0, z0), (x1, z1), H in (((-640, -60), (-300, 640), 5), ((-300, 640), (330, 660), 6), ((330, 660), (640, 120), 5)):
        d = P(x1 - x0, 0, z1 - z0); L = np.linalg.norm(d); d = d / L; nn = np.cross(UP, d); nn = nn if nn @ P(x0 + x1, 0, z0 + z1) > 0 else -nn
        for i in range(round((L - 300) / 80)): [fill(w, P(x0, -440 + 74 * m, z0) + d * (190 + 80 * i), nn, UP, (75, 7, 69), W.BLUE if (i + 2 * m) % 5 == 0 or m == H else CASTLE, "she was in a castle and he was all round it", 446, 1130) for m in range(H + 1) if m < H or i % 2]
    # and they let them down the wall on a rope, and she has got a sheet on, and so have they
    r0 = P(-560, 600, -270); r1 = P(-470, -520, -420); rod(r0, r1, 12, FIRE, "let them down the wall on a rope", 52)
    def ghost(b, g, k_, C_, part, face):
        for m in range(6): R = (74, 64, 55, 48, 45, 32)[m] * k_; y = (18, 62, 106, 150, 194, 232)[m] * k_; [fill(w, b + UP * y + P(math.cos(v), 0, math.sin(v)) * R * (1 + 0.08 * math.sin(4 * v + m)), W.unit(P(math.cos(v), 0.2 + 0.12 * m, math.sin(v))), UP, (math.tau * R / 9 * 0.88, 10, 41 * k_), C_ if (P(math.cos(v), 0, math.sin(v)) @ g) < 0.92 or m != 4 else face, part, 446, 1130) for v in np.linspace(0, math.tau, 9, endpoint=False) + math.atan2(g[2], g[0])]
        fill(w, b + UP * 252 * k_, UP, X, (44 * k_, 10, 44 * k_), C_, part, 446, 1130)
    ghost(P(-500, -130, -350), W.unit(P(0.4, 0, -1)), 0.95, W.BLUE, "let them down the wall on a rope", CASTLE)
    for n, (x, z, k_) in enumerate(((-300, -700, 1.45), (-60, -640, 1.25), (170, -720, 1.25))): g = W.unit(P(0.75, 0, -0.65)); ghost(P(x, -660, z), g, k_, W.BLUE, "four bits of the snow went past", FIRE if n == 0 else RIVER); [fill(w, P(x, -664, z) - g * (90 + 52 * j_) + np.cross(UP, g) * (20 if j_ % 2 else -20), UP, g, (18, 9, 32), CASTLE, "their feet did not even get wet", 446, 1130) for j_ in range(3)]
    # and the river had gone hard
    for i in range(18):
        for r in range(5): x = -1020 + 120 * i; z = -800 + 112 * r; q = P(x + 40 * (r % 2), -680, z + 60 * math.sin(x / 260)); (fill(w, q, W.unit(UP + 0.05 * P(math.sin(3 * i), 0, math.cos(5 * r))), W.unit(P(1, 0, 0.23 * math.cos(x / 260))), (106, 12, 114), W.BLUE if (i * 3 + r) % 7 == 0 else RIVER, "and the river had gone hard", 446, 1130) if np.linalg.norm(q) < 1105 else None)
    # there were all his men, and they had fires, and they were stamping
    for n, (x, z) in enumerate(((560, -520), (780, -250), (-820, -330))):
        c = P(x, -650, z); [tube(w, [c + P(math.cos(v), 0, math.sin(v)) * 58, c + P(math.cos(v), 0, math.sin(v)) * 14 + UP * 60], [13, 11], CASTLE, "they had fires and they were stamping", 5, 34) for v in np.linspace(0, math.tau, 6, endpoint=False)]; [tube(w, [c + P(math.cos(v) * 22, 40, math.sin(v) * 22), c + P(math.cos(v) * 30, 100, math.sin(v) * 30), c + P(math.cos(v) * 8, 170 + 34 * (i % 2), math.sin(v) * 8)], [20, 24, 5], FIRE if i % 3 else W.BLUE, "they had fires and they were stamping", 5, 34) for i, v in enumerate(np.linspace(0.3, math.tau + 0.3, 5, endpoint=False))]
        for j_ in range(3): v = 2.1 * j_ + 0.6; b = c + P(math.cos(v), 0, math.sin(v)) * 170 - UP * 10; g = W.unit(P(-math.cos(v), 0, -math.sin(v))); (man(w, b, UP, g, FIRE, 1.1, ((1.1, 1.4), (1.1, 1.4)), 0.4, part="there were all his men"), hd(b + UP * 216, 38, g, W.BLUE, CASTLE, "there were all his men"), tube(w, [b + UP * 232, b + UP * 256, b + UP * 296], [42, 38, 6], CASTLE, "there were all his men", 7, 26), rod(b + np.cross(UP, g) * 66 + UP * 6, b + np.cross(UP, g) * 66 + UP * 320, 9, RIVER, "there were all his men", 52)) if np.linalg.norm(b) < 1080 and np.linalg.norm(b + UP * 200) > 520 else None
    # it snowed all day
    for i in range(130): a = i * 2.399963; R = 560 + 460 * ((i * 0.7549) % 1); q = P(math.cos(a) * R, -420 + 1300 * ((i * 0.5698) % 1), math.sin(a) * R); (fill(w, q, W.unit(P(math.sin(i), 1, math.cos(3 * i))), X, (19, 10, 19), W.BLUE if i % 4 else RIVER, "it snowed all day", 446, 1130) if 520 < np.linalg.norm(q) < 1090 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "four bits of the snow went past", "let them down the wall on a rope", "they had fires and they were stamping", "she was in a castle and he was all round it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sheets": eye([0, -350, -1700], [-60, -500, -660], 46),
    "rope": eye([-300, 150, -1600], [-520, 0, -300], 46),
    "fires": eye([600, -250, -1650], [600, -520, -420], 46),
}
PARTS = {"nucleus": "Candles", "membrane": "Climbers", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "MossCampion", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Saiga", "Space", 4), ("Waxwing", "Space", 3), ("Narwhal", "Charge", 2), ("Goose", "Time", 5), ("Owl", "Space", 2))]
HIVES = []
