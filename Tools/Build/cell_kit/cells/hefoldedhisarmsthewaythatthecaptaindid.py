"""He has got the captain's hat on and he is not the captain.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hefoldedhisarmsthewaythatthecaptaindid"
SEED = 3762
NAME = "He Knew How Many Times You Had to Blow the Whistle"
DESCRIPTION = "There was a ship, and it had guns on it, and there was a man who steered it. And he was a slave, and they did not call him the pilot, because they said that a slave could not be one. They called him the wheelman. And he knew where all the sandbanks were. And one night the captain and the other two went home to have a sleep in a bed, and they were not supposed to. And he lit the fire. And he put the captain's coat on. And he put the captain's hat on, and it was a big straw one. And he went along the river a bit, and he stopped, and his wife got on, and his children got on, and some more people. And there were five forts. And you had to go past all of them, and you had to do the whistle, and it was two long ones and a short one. And he did it. And he leaned out of the window, and he folded his arms like the captain. And a man on the fort shouted, blow the Yankees up for us. And he did not say anything. And he went past the last one, and the sun was coming up. And there were all the other side's ships, and they were going to shoot him. And his wife had brought a sheet off the bed. And they put it up on the flag pole. And it was a white one. And somebody on the other ship said, hold on. And he took off his hat, and he said, good morning, sir. I have brought you some of the old guns. And he bought a house, afterwards. And it was the one that he had been a slave in. And he was in Parliament."
SUBJECT = "Robert Smalls steering the Confederate steamer Planter out of Charleston to freedom on 13 May 1862, wearing the captain's straw hat."
ORIGIN = {
    "maker": "a man who knew where all the sand was",
    "today": "he has blown the whistle, and nobody has shot at him yet",
    "needs": "a sheet off the bed, and it has got to be a white one",
}
STEAMER, RIVER, FORTS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # there was a ship and it had guns on it, and there was a man who steered it
    c = P(0, -560, -130); f = X; s_ = -Z; L = 1360
    for i in range(23):
        z = -0.5 + (i + 0.5) / 23; wd = 190 * (1 - abs(2 * z) ** 4) ** 0.5 + 8; top = 30 * (2 * z) ** 2
        for side in (-1, 1): [fill(w, c + f * L * z + s_ * side * (wd - 16 * m) + UP * (top - 47 * m), W.unit(s_ * side - UP * 0.2 * m), f, (44, 13, L / 23 * 0.92), W.BLUE if m == 0 or (m == 1 and i % 4 == 0) else STEAMER, "there was a ship and it had guns on it", 446, 1130) for m in range(3)]
        [fill(w, c + f * L * z + s_ * 62 * j_ + UP * (top - 14), UP, f, (57, 9, L / 23 * 0.92), STEAMER if (i + j_) % 4 else W.BLUE, "there was a ship and it had guns on it", 446, 1130) for j_ in range(-2, 3) if abs(62 * j_) < wd - 30]
    for x in (-520, 520): q = c + P(x, 60, -30); d = W.unit(P(1 if x > 0 else -1, 0.25, -0.4)); tube(w, [q - d * 70, q + d * 40, q + d * 150], [36, 30, 22], FORTS, "I have brought you some of the old guns", 9, 38, lambda t, k: W.BLUE if k % 3 == 1 else FORTS); [fill(w, q - UP * 36 + d * 20 * i, UP, d, (70, 16, 34), STEAMER, "I have brought you some of the old guns", 446, 1130) for i in (-1, 1)]
    # the wheels went round at the side
    q = P(-160, -500, -370)
    for n in range(20): v = math.tau * n / 20; o = X * math.cos(v) + UP * math.sin(v); [fill(w, q + o * R, o, X * -math.sin(v) + UP * math.cos(v), (26, 14, math.tau * R / 20 * 0.9), W.BLUE if n % 5 == 0 else STEAMER if R > 130 else FORTS, "there was a ship and it had guns on it", 446, 1130) for R in (170, 110)]
    for n in range(10): v = math.tau * (n + 0.5) / 10; o = X * math.cos(v) + UP * math.sin(v); fill(w, q + o * 140 - Z * 24, o, Z, (44, 12, 60), RIVER, "there was a ship and it had guns on it", 446, 1130)
    # he lit the fire, and the funnel smoked
    fu = P(-560, -520, 60); tube(w, [fu, fu + UP * 560], [62, 58], FORTS, "he lit the fire", 13, 50, lambda t, k: W.BLUE if 0.72 < t < 0.86 else STEAMER if t > 0.9 else FORTS)
    for n in range(8): z = fu + UP * (640 + 44 * n) + P(-6 * n * n + 60 * n, 0, 40 * n); (ball(z, 42 + 11 * n, W.BLUE, "he lit the fire", 26 + 5 * n, 9) if np.linalg.norm(z) < 1000 else None)
    # the captain's hat, and he folded his arms like the captain, and he leaned out of the window
    b = P(560, -470, -330); g = W.unit(P(-0.55, 0, -1)); s2 = np.cross(UP, g)
    for m in range(4): [fill(w, b + UP * (24 + 48 * m) + g * 88 + s2 * 58 * i, g, UP, (54, 13, 45), W.BLUE if m == 3 else STEAMER, "he leaned out of the window", 446, 1130) for i in range(-2, 3)]
    for e in (-1, 1): [fill(w, b + UP * (24 + 60 * m) + s2 * 150 * e + g * 40, s2 * e, UP, (90, 13, 56), STEAMER if m % 3 else W.BLUE, "he leaned out of the window", 446, 1130) for m in range(10)]
    [fill(w, b + UP * 630 + g * (90 - 62 * j_) + s2 * 62 * i, UP, g, (57, 13, 57), STEAMER if (i + j_) % 3 else W.BLUE, "he leaned out of the window", 446, 1130) for j_ in range(3) for i in range(-3, 4)]
    tube(w, [b + UP * 200 + g * 40, b + UP * 320 + g * 44], [96, 104], RIVER, "he folded his arms like the captain", 12, 38); h = b + UP * 420 + g * 60; hd(h, 74, g, FORTS, FORTS, "he put the captain's hat on")
    for e in (-1, 1): tube(w, [b + UP * 312 + s2 * 108 * e + g * 60, b + UP * (236 + 12 * e) + s2 * 132 * e + g * 116, b + UP * (240 + 16 * e) - s2 * 70 * e + g * (160 + 12 * e)], [34, 30, 26], RIVER, "he folded his arms like the captain", 8, 38, lambda t, k: W.BLUE if t > 0.93 else RIVER)
    disc(h + UP * 52 + g * 8, W.unit(UP + g * 0.12), 172, W.BLUE, "he put the captain's hat on", 48, 11, lambda t: STEAMER if 0.5 < t < 0.75 else W.BLUE); tube(w, [h + UP * 60, h + UP * 122], [76, 66], W.BLUE, "he put the captain's hat on", 11, 34, lambda t, k: FORTS if k == 0 else W.BLUE); disc(h + UP * 134, UP, 62, W.BLUE, "he put the captain's hat on", 30, 10)
    # his wife had brought a sheet off the bed, and it was a white one
    p = P(60, -520, 430); rod(p, p + UP * 1250, 15, STEAMER, "his wife had brought a sheet off the bed", 60); [fill(w, p + UP * (1190 - 62 * m) + P(-36 - 62 * i, 14 * math.sin(i * 0.9), 26 * math.sin(i * 0.9 + 0.4 * m)), W.unit(P(-0.4 * math.cos(i * 0.9 + 0.4 * m), 0, -1)), X, (57, 10, 57), W.BLUE, "his wife had brought a sheet off the bed", 446, 1130) for m in range(6) for i in range(8) if np.linalg.norm(p + UP * (1190 - 62 * m) - X * 62 * i) < 1090]
    # his wife got on, and his children
    for n, (x, k_, C_) in enumerate(((-330, 1.05, FORTS), (-250, 0.62, RIVER), (-420, 0.55, STEAMER), (120, 1.0, FORTS), (200, 1.05, RIVER))): b2 = P(x, -545, -235 if x > -100 else -60); g2 = W.unit(P(0.4, 0, -1)); man(w, b2, UP, g2, C_, k_, ((0.7, 1.0), (0.7, 1.2)), 0.0, part="his wife got on and his children got on") if np.linalg.norm(b2 + UP * 200 * k_) > 430 else None; hd(b2 + UP * 196 * k_, 33 * k_ + 4, g2, FORTS if C_ is not FORTS else W.BLUE, C_, "his wife got on and his children got on") if np.linalg.norm(b2 + UP * 200 * k_) > 470 else None
    # there were five forts, and you had to go past all of them
    for n in range(5):
        a = math.radians(22 + 34 * n); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); B = o * 880 + UP * -420
        for m in range(4):
            for i in range(5): q = B + UP * 62 * m + t * (62 * (i - 2)) + o * (18 * abs(i - 2)); (fill(w, q, W.unit(-o + t * (i - 2) * 0.2), UP, (57, 14, 57 if m < 3 or i % 2 == 0 else 24), RIVER if m == 1 and i % 2 else W.BLUE if (m + i) % 5 == 0 else FORTS, "there were five forts", 446, 1130) if m < 3 or i % 2 == 0 else None)
    # he knew where all the sandbanks were
    for r in range(7):
        R = 330 + 112 * r; k = round(math.tau * R / 132); [fill(w, P(math.cos(a) * R, -770 + 16 * math.sin(3 * a + r), math.sin(a) * R), W.unit(UP + 0.2 * P(math.cos(5 * a), 0, math.sin(4 * a + r))), P(-math.sin(a), 0, math.cos(a)), (103, 10, 122), STEAMER if math.sin(2.3 * a + 0.8 * r) > 0.82 else W.BLUE if (n * 2 + r) % 5 == 0 else RIVER, "he knew where all the sandbanks were", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 780) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put the captain's hat on", "he folded his arms like the captain", "his wife had brought a sheet off the bed", "there were five forts")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hat": eye([250, 50, -1600], [510, -130, -390], 46),
    "ship": eye([-500, 100, -1850], [-100, -350, -150], 56),
    "flag": eye([-300, 500, -1500], [-100, 560, 400], 50),
}
PARTS = {"nucleus": "Campfires", "membrane": "Signals", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Murex", "Mass", 4), ("FanWorm", "Space", 4), ("Hapalochlaena", "Charge", 4), ("MantisShrimp", "Time", 4), ("Scallop", "Mass", 4))]
HIVES = []
