"""The one with the bell is winning. No, he is asleep. Oh.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyputontheirbestsaddlesandtheyleaned"
SEED = 4070
NAME = "It Goes On for Ten Minutes and Then One Walks Off"
DESCRIPTION = "It is two camels, and they have got their best clothes on, and they have got bells, and carpets, and little mirrors, and a flag with their name on. And they are wrestling. And they do not bite, they have got string round their mouths. And they do not kick. They only lean. And one of them puts his neck over the other one's neck and he leans on it. And the other one leans back. And there is a lady camel, and she walks past at the start, so that they notice. And everybody sits up on the hill and has a sausage. And they go all bubbly at the mouth and it is like having a bath, and if you are in the front row you get it on you. And there are two men with a rope for each one, and when one of them has had enough he shouts, or he sits down, or he just goes home, right through all the people and their picnics. And everybody runs. And whoever wins gets a carpet. And his name was Thunder, and he was fourteen, and he only ever leaned to the left."
SUBJECT = "Camel wrestling festival, Selcuk Turkey, tulu camels, havut saddles, bells"
ORIGIN = {
    "maker": "the lady camel, she has gone to look at the sausages",
    "today": "lean, LEAN, he is leaning, oh, he has gone home",
    "needs": "a carpet, a red one, and to go home first",
}
CAMEL, OTHER, CARPET = W.TEAMS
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
    # those are the camels, they are as big as houses, they have got their necks over each other, over the top of the core
    FY = -800; X_ = 0
    for (s_, C, D_, nm) in ((-1, CAMEL, OTHER, "that is Thunder and he only leans to the left"), (1, OTHER, CAMEL, "and that is the other one and he is leaning back")):
        for r in range(9):
            t = (r - 4) / 4; R1 = 205 * math.sqrt(max(0.12, 1 - t * t * 0.86)); cx = s_ * (725 + 0 * r); k = max(8, round(math.tau * R1 / 78))
            for n in range(k): b = math.tau * (n + 0.5 * (r % 2)) / k; e_ = P(math.cos(b), math.sin(b) * 1.1, 0); q = P(cx, -190 + 50 * t * 0, 84 * (r - 4) + 60) + e_ * R1; fill(w, q, W.unit(P(math.cos(b), math.sin(b), 0.8 * t)), Z, (math.tau * R1 / k * 0.9, 13, 79), W.BLUE if (2 * n + r) % 11 == 0 else CARPET if 3 <= r <= 5 and math.sin(b) > 0.1 else C, nm, 446, 1130) if 505 < np.linalg.norm(q) < 1085 else None
        for (z, dz) in ((-190, -60), (310, 40)):
            for e in (-1, 1): tube(w, [P(s_ * 725 + e * 100, -390, z), P(s_ * 725 + e * 112, -560, z + dz * 0.5), P(s_ * 725 + e * 96, -770, z)], [54, 42, 38], C, nm, 6, 80, lambda t, k, C=C: W.BLUE if k == 0 else C, th=13)
        ball(P(s_ * 725, 110, 70), P(120, 130, 120), CARPET, "that is his best saddle and it has got little mirrors on", 50, 15, lambda d: W.BLUE if int((math.atan2(d[2], d[0]) + math.pi) * 9 / math.tau) % 3 == 0 and d[1] < 0.4 else CARPET)
        pts = [P(s_ * 690, -160, -260), P(s_ * 610, -60, -430), P(s_ * 500, 190, -460 - 30 * s_), P(s_ * 330, 470, -400 - 40 * s_), P(s_ * 60, 610 + 60 * s_, -330 - 60 * s_), P(s_ * -170, 610 + 70 * s_, -330 - 60 * s_)]; tube(w, pts, [120, 104, 88, 80, 74, 66], C, "and that is his neck and he puts it over", 9, 80, lambda t, k, C=C: W.BLUE if k == 2 else C, th=14)
        h = pts[-1] + P(s_ * -90, -24, -10); ball(h, P(124, 74, 74), C, nm, 40, 14, lambda d, s_=s_, C=C, D_=D_: W.BLUE if d[0] * -s_ > 0.72 else C); ball(h + P(s_ * -10, 44, -70), P(22, 20, 14), CARPET, nm, 9, 11); [fill(w, h + P(s_ * 66, 76, e * 40), P(0, 0, 1), W.unit(P(s_ * 0.5, 1, 0)), (30, 12, 58), C, nm, 446, 1130) for e in (-1, 1)]
        for g in range(5): q = pts[2] + P(s_ * (-10 - 26 * g) * 1.0, -118 - 0 * g + 52 * g * 0.9, -112); ball(q, P(21, 25, 21), W.BLUE if g % 2 else CARPET, "and those are the bells", 8, 11)
    # and those are the men with the ropes, and that is somebody's picnic, he is going to go right through it
    PR = "there are two men on every rope and it does not help"
    for (i, (x, z)) in enumerate(((-420, -720), (-270, -800), (420, -720), (270, -800))): c = P(x, FY + 14, z); f = W.unit(P(-np.sign(x) * -0.5, 0, -0.8)); C = CARPET; man(w, c, W.unit(UP + f * 0.3), f, C, 1.45, ((-0.6, 1.2), (-0.6, 1.2)), 0.5, part=PR); hd(c + W.unit(UP + f * 0.3) * 284, 40, f, W.BLUE, (CAMEL, OTHER)[i // 2], PR, False)
    PP = "that is somebody's picnic and there are sausages"; [fill(w, P(72 * (i - 1), FY + 34, -640 + 72 * j), UP, X, (68, 12, 68), W.BLUE if (i + j) % 2 else CARPET, PP, 446, 1130) for i in range(3) for j in range(3)]; [fill(w, P(-50 + 34 * g, FY + 62, -600), UP, W.unit(P(0.2, 0, 1)), (20, 20, 56), OTHER, PP, 446, 1130) for g in range(4)]

    for i in range(12):
        a = math.radians(8 + (172 - (8)) * i / max(1, 12 - 1)); c = P(math.cos(a) * 870, FY + 10, math.sin(a) * 870); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (CARPET, OTHER, CAMEL)[i % len((CARPET, OTHER, CAMEL))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.4, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="everybody is on the hill and they have all got a sausage"); hd(c + UP * 1.4 * 196, 27 * 1.4, W.unit(f + UP * 0.3), W.BLUE, (CARPET, OTHER, CAMEL)[(i + 1) % len((CARPET, OTHER, CAMEL))], "everybody is on the hill and they have all got a sausage", i % 3 == 0)

    for i in range(23):
        for j_ in range(23):
            x, z = (i - 11) * 90, (j_ - 11) * 90; q = P(x, FY - 6, z); r_ = math.hypot(x, z)
            if np.linalg.norm(q) < 1102: fill(w, q, UP, Z, (85, 13, 85), W.BLUE if (3 * i + 5 * j_) % 19 == 0 else CARPET if r_ < 470 and (i + j_) % 2 else CAMEL if (i // 3 + j_ // 3) % 2 else OTHER, "that is the sand and there is a bit of a hill", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is his neck and he puts it over", "that is his best saddle and it has got little mirrors on", "there are two men on every rope and it does not help")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "camels": eye([-50, 60, -1950], [0, 20, 0], 88),
    "heads": eye([250, 900, -1650], [0, 590, -330], 46),
    "ropes": eye([-150, -300, -1950], [0, -620, -720], 46),
}
PARTS = {"nucleus": "Bells", "membrane": "Goeswithanything", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Swift", "Space", 2))]
HIVES = []
