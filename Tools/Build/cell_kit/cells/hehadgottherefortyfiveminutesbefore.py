"""It is all white up here and that is his hand.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadgottherefortyfiveminutesbefore"
SEED = 3886
NAME = "He Got There First and He Went to Say and Nobody Clapped"
DESCRIPTION = "It is the top of the world and there is not anything there. And he was called Matthew. And he had been going up there with Mr Peary for eighteen years. And he could drive the dogs, and he had made all of the sledges, and he could talk to the people who lived there, and Mr Peary could not. And Mr Peary's toes had come off. And so Matthew went on in front. And he stopped, and he waited for them to come. And he said, I think that I am the first man to sit on the top of the world. And Mr Peary was very cross. And he did not talk to him all the way home. And everybody gave Mr Peary a medal. And Matthew got a job parking cars. And a long time after that they gave him one as well."
SUBJECT = "Matthew Henson at the North Pole 1909 with Robert Peary, Ootah and three Inuit, dog sledges, African American explorer, forty five minutes ahead, customs house clerk"
ORIGIN = {
    "maker": "Matthew, who had made all of the sledges",
    "today": "I think that I am sitting on it",
    "needs": "some biscuit, the dogs have had the rest",
}
MATTHEW, ICE, DOGS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it is the top of the world, and that is the core, and he is sitting on it
    for r in range(8):
        ph = 1.12 - 0.20 * r; k = max(9, round(math.tau * 480 * math.cos(ph) / 86))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a) * math.cos(ph), math.sin(ph), math.sin(a) * math.cos(ph)); dr = 34 * math.sin(3 * a) * r / 7; 
            if d[2] < -0.25 and d[1] < 0.55 - 0.05 * math.sin(6 * a): continue
            fill(w, d * (482 + 0.4 * dr), W.unit(d + 0.12 * P(math.sin(5 * a), 0, math.cos(4 * a))), W.unit(UP - d * d[1]), (math.tau * 480 * math.cos(ph) / k * 0.9, 9, 90), W.BLUE if (n + r) % 3 == 0 else DOGS if r in (1, 3, 5) else ICE, "it is all white up here", 446, 1130)
    for n in range(20): a = math.radians(180 + 180 * n / 19); d = P(math.cos(a), 0, math.sin(a)); L = 70 + 130 * ((n * 0.618) % 1); [fill(w, q, W.unit(d + P(0, 0, -0.3)), UP, (46 - 12 * m, 24 - 5 * m, L / 3 * 0.9), W.BLUE if m == 2 else ICE, "there were some icicles", 446, 1130) for m in range(3) for q in [d * 470 * 0.80 + UP * (300 - L * (m + 0.5) / 3)] if np.linalg.norm(q) > 456]
    # that is Matthew, and he has got all of his furs on
    c = P(0, 540, -80); f = W.unit(P(-0.1, 0, -1)); s_ = W.unit(np.cross(UP, f)); sit(w, c, f, MATTHEW, 2.2, ((0.6, 0.5), (0.5, 2.5)), "he said I think that I am the first one"); h = c + UP * 270; hd(h, 66, f, W.BLUE, MATTHEW, "he said I think that I am the first one", False)
    [fill(w, h + (f * math.cos(b) * 0.35 + s_ * math.sin(b) * 0.95 + UP * math.cos(b)) * 88, W.unit(s_ * math.sin(b) + UP * math.cos(b) + f * 0.6), W.unit(s_ * math.cos(b) - UP * math.sin(b)), (44, 24, 41), W.BLUE if n % 3 == 0 else MATTHEW, "he had all of his furs on", 446, 1130) for n in range(13) for b in [math.tau * n / 13]]
    [fill(w, c + UP * (30 + 48 * m) + (f * math.cos(b) + s_ * math.sin(b)) * (104 - 8 * m), W.unit(f * math.cos(b) + s_ * math.sin(b)), UP, (math.tau * (104 - 8 * m) / 11 * 0.88, 13, 45), W.BLUE if m == 0 else MATTHEW, "he had all of his furs on", 446, 1130) for m in range(4) for n in range(11) for b in [math.tau * n / 11]]
    # there is a flag, his wife made it
    p0 = P(250, 480, -60); [fill(w, p0 + UP * 62 * m, -Z, UP, (17, 17, 57), W.BLUE if m % 2 else DOGS, "he put the flag in", 446, 1130) for m in range(9) if np.linalg.norm(p0 + UP * 62 * m) < 1090]; [fill(w, q, W.unit(P(0.3 * math.cos(i * 1.1), 0, -1)), X, (47, 9, 50), W.BLUE if r % 2 else MATTHEW if i > 1 else DOGS, "he put the flag in", 446, 1130) for r in range(4) for i in range(6) for q in [p0 + P(36 + 54 * i, 330 + 50 * r, 18 * math.sin(i * 1.1))] if np.linalg.norm(q) < 1090]
    # he could drive the dogs and he had made the sledge
    FY = -760
    for r in range(8):
        R = 80 + 94 * r; k = max(7, round(math.tau * R / 104)); [fill(w, q, W.unit(P(0.24 * math.sin(4 * a + r), 1, 0.24 * math.cos(3 * a))), P(-math.sin(a), 0, math.cos(a)), (87, 9, math.tau * R / k * 0.9), W.BLUE if (n * 2 + r) % 4 == 0 else MATTHEW if r % 4 == 2 else ICE, "it was only snow, all the way", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] for q in [P(math.cos(a) * R, FY + 20 * math.sin(3 * a + r), math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    c = P(330, FY + 40, -560); f = W.unit(P(-1, 0, -0.12)); s_ = W.unit(np.cross(UP, f)); [fill(w, c + f * (i - 2.5) * 62 + s_ * (j_ - 1) * 46 + UP * 44, UP, f, (42, 13, 57), W.BLUE if (i + j_) % 3 == 0 else DOGS, "he had made the sledge", 446, 1130) for i in range(6) for j_ in range(3)]; [rod(c - f * 190 + s_ * e * 66, c + f * 190 + s_ * e * 66, 15, DOGS, "he had made the sledge", 54) for e in (-1, 1)]; [fill(w, c + f * (215 + 24 * m) + s_ * e * 66 + UP * (14 + 26 * m), s_, W.unit(f + UP * 0.8 * m), (15, 15, 34), DOGS, "he had made the sledge", 446, 1130) for m in range(3) for e in (-1, 1)]; [ball(c - f * (110 - 90 * i) + UP * 88, P(44, 34, 50), MATTHEW if i % 2 else DOGS, "he had made the sledge", 28, 11) for i in range(3)]
    for i in range(6): d0 = c + f * (400 + 130 * (i // 2)) + s_ * (70 if i % 2 else -70) - UP * 26; (beast(w, d0, UP, W.unit(f + P(0, 0, 0.1 * (i % 3 - 1))), DOGS, 0.74, legs=52, neck=(44, 52), ears=24, nose=36, tail=((-16, 40), (6, 66)), part="there were dogs and he could talk to them"), rod(d0 + UP * 74 - f * 60, d0 + UP * 74 - f * 130 , 12, W.BLUE, "there were dogs and he could talk to them", 50)) if np.linalg.norm(d0) < 1040 else None
    # and that is Mr Peary, he is only just coming, and he is cross
    c = P(-430, FY + 20, 330); c = P(560, FY + 20, -260); f = W.unit(P(-0.9, 0, -0.5)); man(w, c, UP, f, DOGS, 1.2, ((0.4, 0.3), (0.5, 0.4)), 0.3, part="Mr Peary was very cross"); hd(c + UP * 235, 37, f, W.BLUE, ICE, "Mr Peary was very cross", False); [ball(c + UP * (204 - 16 * m) + f * 34, P(30 - 5 * m, 13, 14), W.BLUE, "Mr Peary was very cross", 13, 9) for m in range(2)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said I think that I am the first one", "there were dogs and he could talk to them", "Mr Peary was very cross", "he put the flag in", "he had made the sledge")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "top": eye([0, 200, -1950], [0, 30, 0], 66),
    "matthew": eye([-450, 900, -1350], [0, 720, -90], 42),
    "dogs": eye([-250, -300, -1800], [-60, -680, -500], 48),
}
PARTS = {"nucleus": "Druse", "membrane": "Compasses", "cytoplasm": ("Snowflake", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Anteater", "Time", 4), ("Smilodon", "Mass", 2), ("Chlamydoselachus", "Space", 4), ("MuskOx", "Charge", 2), ("Platypus", "Charge", 3))]
HIVES = []
