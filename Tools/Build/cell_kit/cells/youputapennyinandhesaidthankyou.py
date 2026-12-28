"""Put a penny in, he will bark, he says thank you.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youputapennyinandhesaidthankyou"
SEED = 3945
NAME = "He Was on Platform One and He Had Got a Box on His Back"
DESCRIPTION = "It is a dog and he works at the station. And he came when he was so little that he had to be carried in a coat pocket. And he had a box on his back with a slot in it. And if you put a penny in, he barked. And if it was a halfpenny he barked as well, and he took a halfpenny to the shop and he had a biscuit. And it was for the children whose dads had been on the trains and had been killed. And he could do a somersault, and he would go up a ladder. And if you threw a lighted match down he growled and he put it out. And he got a letter from the Queen once, it had got a postal order in it. And he is still there, in a glass case, on platform five."
SUBJECT = "Station Jim, Great Western Railway collecting dog at Slough station, 1894 to 1896, Widows and Orphans Fund"
ORIGIN = {
    "maker": "a dog, he works here",
    "today": "have you got a penny, it is for him, well, it is not for him",
    "needs": "a biscuit, it was a halfpenny",
}
DOG, BRASS, TRAIN = W.TEAMS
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
    # that is him and he is ever so big, and the core is the box, it is where the pennies go
    PD = "he was on platform one and he was on duty"; cx = 0
    for i in range(12):
        x = -470 + 86 * i; R = 470 + 34 * math.sin(i * 0.5); k = 32
        for n in range(k):
            b = math.tau * (n + 0.5 * (i % 2)) / k; q = P(x, math.sin(b) * R * 1.02, math.cos(b) * R); 
            if np.linalg.norm(q) < 470 or (q[2] < -80 and math.hypot(x, q[1]) < 400): continue
            fill(w, q, P(0, math.sin(b), math.cos(b)), X, (math.tau * R / k * 0.94, 9, 79), W.BLUE if (2 * n + 3 * i) % 13 == 0 else BRASS if i in (3, 8) else DOG, PD, 446, 1130)
    for e in (-1, 1):
        for g in (-1, 1): tube(w, [P(e * 400, -420, g * 250), P(e * 430, -580, g * 270), P(e * 430, -740, g * 270), P(e * 430 - 40, -790, g * 270)], [104, 82, 66, 74], DOG, PD, 11, 52, lambda t, k: W.BLUE if k % 4 == 3 else DOG)
    [fill(w, P(560 + 44 * m, 260 + 62 * m, (j_ - 0.5) * 54), W.unit(P(0.8, -0.5, 0)), W.unit(P(0.6, 0.8, 0)), (50, 40, 70), W.BLUE if m == 2 else DOG, PD, 446, 1130) for m in range(5) for j_ in range(2)]
    H = P(-690, 430, -120); tube(w, [P(-500, 200, -40), P(-590, 320, -80)], [230, 190], DOG, PD, 20, 60, lambda t, k: W.BLUE if k == 1 else DOG); ball(H, P(185, 180, 180), DOG, PD, 58, 13); hf = W.unit(P(-0.5, -0.1, -0.85)); hs = W.unit(np.cross(UP, hf)); [fill(w, H + hf * (186 + 50 * m) + hs * j_ * (52 - 8 * m) - UP * (30 + 6 * m) + UP * g * (34 - 6 * m), UP * g, hf, (48 - 6 * m, 27, 48), W.BLUE if g > 0 and j_ == 0 else DOG, PD, 446, 1130) for m in range(3) for j_ in (-1, 0, 1) for g in (-1, 1)]; ball(H + hf * 330 - UP * 34, P(40, 32, 34), TRAIN, PD, 24, 12); [ball(H + hf * 160 + hs * e * 78 + UP * 62, P(27, 30, 22), TRAIN, PD, 20, 12) for e in (-1, 1)]; [fill(w, H + hs * e * (150 + 40 * m) + UP * (150 - 70 * m), W.unit(hs * e + UP * 0.5), W.unit(hs * e * 0.6 - UP), (104 - 18 * m, 21, 80), TRAIN if m else W.BLUE, PD, 446, 1130) for e in (-1, 1) for m in range(3)]
    # and that is the slot, and there goes a penny
    for n in range(28): b = math.tau * n / 28; fill(w, P(math.cos(b) * 405, math.sin(b) * 390, -478), W.unit(P(0.2 * math.cos(b), 0.2 * math.sin(b), -1)), P(-math.sin(b), math.cos(b), 0), (54, 26, 80), W.BLUE if n % 7 == 0 else BRASS, "you put a penny in and he barked", 446, 1130)
    [fill(w, P((i - 2.5) * 84, 545, (j_ - 1.5) * 88), UP, X, (80, 32, 78), BRASS if (i + j_) % 4 else W.BLUE, "you put a penny in and he barked", 446, 1130) for i in range(6) for j_ in range(4) if not (j_ in (1, 2) and i in (1, 2, 3, 4) and False)]
    for i in range(7): c = P(-170 + 62 * i, 650 + 48 * math.sin(i * 1.9) + 44 * (i % 3), -90 + 60 * math.sin(i * 2.6)); n_ = W.unit(P(math.sin(i * 1.7), 0.5, math.cos(i * 2.3))); u = W.unit(np.cross(n_, P(0.3, 1, 0.2))); v = np.cross(n_, u); [fill(w, c + (u * math.cos(b) + v * math.sin(b)) * 34, n_, u * math.cos(b) + v * math.sin(b), (37, 15, 32), W.BLUE if q_ % 3 == 0 else BRASS, "you put a penny in and he barked", 446, 1130) for q_ in range(6) for b in [math.tau * q_ / 6]]
    # that is a little girl, and she has got a penny
    FY = -820; c = P(-130, FY + 14, -700); f = W.unit(P(-0.6, 0, 0.5)); man(w, c, UP, f, TRAIN, 1.2, ((1.0, 2.6), (0.4, 0.5)), 0.1, part="she has got a penny"); hd(c + UP * 235, 40, f, W.BLUE, BRASS, "she has got a penny", True); [fill(w, c + UP * (24 + 38 * m) + P(math.cos(b), 0, math.sin(b)) * (92 - 15 * m), W.unit(P(math.cos(b), 0.4, math.sin(b))), UP, (math.tau * (92 - 15 * m) / 9 * 0.86, 13, 36), W.BLUE if m == 0 else TRAIN, "she has got a penny", 446, 1130) for m in range(3) for b in [math.tau * n / 9 for n in range(9)]]
    c = P(180, FY + 14, -690); man(w, c, UP, W.unit(P(-0.5, 0, 0.6)), TRAIN, 1.75, ((0.5, 0.5), (0.9, 1.5)), 0.1, part="she has got a penny"); hd(c + UP * 343, 50, W.unit(P(-0.5, 0, 0.6)), W.BLUE, BRASS, "she has got a penny", False); [fill(w, c + UP * (398 + 24 * m), UP, X, (86, 21, 86), TRAIN if m == 0 else W.BLUE, "she has got a penny", 446, 1130) for m in range(2)]
    # and there is a train in, and those are the rails
    for i in range(23):
        x = (i - 11) * 90; [fill(w, P(x, FY - 30 * (z > 330), z), UP, X, (88, 15, 86), W.BLUE if (i + int(z / 92)) % 6 == 0 else BRASS if z in (-690 + 92 * 10, -690) else TRAIN if z > 330 or (i + int((z + 690) / 92)) % 2 else BRASS, "and it is the platform", 446, 1130) for z in [-690 + 92 * j_ for j_ in range(16)] if 474 < np.linalg.norm(P(x, FY, z)) < 1110]
    for i in range(17):
        x = (i - 8) * 90
        for m in range(8): y = FY + 130 + 84 * m; z = 700 - (0 if m < 7 else 50); q = P(x, y, z); (fill(w, q, -Z, X, (78, 17, 85), W.BLUE if m in (3, 4) and i % 3 else BRASS if m in (2, 6) else TRAIN, "the train was in and everybody got off", 446, 1130) if np.linalg.norm(q) < 1100 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she has got a penny", "you put a penny in and he barked", "the train was in and everybody got off")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "dog": eye([0, 250, -1950], [-60, -20, 0], 70),
    "penny": eye([350, -150, -1850], [0, -640, -690], 42),
    "face": eye([-1100, 500, -1350], [-650, 380, -120], 46),
}
PARTS = {"nucleus": "Clocks", "membrane": "Signals", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Harvestman", "Space", 4), ("WeaverBird", "Charge", 4), ("Dryocopus", "Time", 4), ("Earwig", "Mass", 4), ("Silverfish", "Space", 5))]
HIVES = []
