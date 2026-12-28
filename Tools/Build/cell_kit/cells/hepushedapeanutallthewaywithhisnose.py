"""Left a bit. Is it a hill? Not on purpose. SNIFF.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hepushedapeanutallthewaywithhisnose"
SEED = 4076
NAME = "He Had Got a Bit of Pipe on It So That It Did Not Wear Out"
DESCRIPTION = "It is a nose, and there is a peanut in front of it, and it is a very big mountain. And he said, I bet that I can push a peanut all the way up that with my nose. And it is fourteen thousand feet. And he went on his hands and knees. And he had got a long nose made of wood tied on, because his own one would have worn out. And it took him twenty-one days. And he had to have a hundred new peanuts, because they broke, or they fell down a hole, or a squirrel had them. And he wore out thirteen pairs of trousers at the knees. And he only did it at night when it was hot, because of the peanut. And people drove past, on the road, in their cars, and they said, can we give you a lift? And he said, no, thank you, it is for a bet. And at the top there was a man from the newspaper and there was snow. And he got five hundred dollars. And it was a peanut, and he ate it, and he said that it was cold. And somebody else did it again, after, and he was a bit faster, and nobody knows why."
SUBJECT = "Bill Williams pushes a peanut up Pikes Peak with his nose, 1929, Colorado"
ORIGIN = {
    "maker": "the squirrel, it has got three of them now",
    "today": "sniff, push, sniff, push, no thank you, it is for a bet",
    "needs": "a new nose, and a peanut that stays put",
}
MAN, PEAK, NUT = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is him, that is his face, it is on the core, and that is his nose, it has got a long bit on made of wood
    PN = "that is his nose and it has got a wooden one on it"; FY = -800
    tube(w, [P(0, -60, -505), P(0, -150, -620), P(0, -300, -730), P(0, -460, -790)], [88, 72, 54, 40], NUT, PN, 9, 70, lambda t, k: W.BLUE if k % 9 == 4 else NUT, th=14)
    for e in (-1, 1): ball(P(e * 190, 150, -500), P(74, 60, 26), W.BLUE, "that is him and he is looking at it all the time", 28, 13); ball(P(e * 165, 128, -532), P(26, 28, 14), MAN, "that is him and he is looking at it all the time", 11, 11); [fill(w, P(e * (90 + 62 * g), 260 - 12 * abs(g - 1), -480 + 14 * g), W.unit(P(0, 0.3, -1)), W.unit(P(1, 0.12 * e * (g - 1), 0)), (34, 24, 58), MAN, "that is him and he is looking at it all the time", 446, 1130) for g in range(4)]
    for m in range(5): R = 520 - 74 * m if m > 1 else 540 + 170 * (1 - m); k = round(math.tau * R / 84); [fill(w, q, UP if m == 0 else W.unit(P(math.cos(b), 0.35, math.sin(b))), P(-math.sin(b), 0, math.cos(b)), (150 if m == 0 else 84, 14, math.tau * R / k * 0.9), W.BLUE if n % 6 == 0 else MAN if m != 1 else PEAK, "and that is his hat because of the sun", 446, 1130) for n in range(k) for b in [math.tau * n / k] for q in [P(math.cos(b) * R, 370 + 88 * m, math.sin(b) * R)] if 505 < np.linalg.norm(q) < 1085]
    # those are his hands, he is on his hands and knees, and that is the peanut, he has had a hundred
    PH = "and those are his hands and he is on his knees"
    for e in (-1, 1): tube(w, [P(e * 530, -60, 60), P(e * 690, -260, -120), P(e * 640, -480, -330), P(e * 520, -650, -500)], [104, 88, 72, 62], MAN, PH, 9, 78, lambda t, k: W.BLUE if k % 9 == 0 else MAN, th=14); [fill(w, P(e * 500 + 48 * (g - 1.5), -724, -610 - 16 * (g % 3 > 0)), W.unit(P(0, 0.9, -0.3)), W.unit(P(0.12 * (g - 1.5), -0.25, -1)), (40, 30, 104), NUT, PH, 446, 1130) for g in range(4)]
    PP = "that is the peanut and it has gone fourteen thousand feet"; c = P(30, -610, -860); d = W.unit(P(0.9, 0.2, -0.2)); [ball(c + d * e * 62, P(74, 66, 66), NUT, PP, 34, 14, lambda dd, e=e: W.BLUE if abs(float(np.dot(dd, d))) < 0.14 else NUT) for e in (-1, 1)]
    # that is the mountain, it goes up behind him, there is a road going round, and there is a car, and there is snow on the top
    PM = "that is the mountain and there is snow on the top"
    for r in range(13):
        y = -700 + 118 * r; t = r / 12; k = 13
        for n in range(k):
            a = math.radians(4 + 172 * (n + 0.5 * (r % 2)) / (k - 0.5)); ridge = 1 - 0.75 * abs(math.cos(a)) ** 1.4 * (1 if r > 4 else 0) ; R = 900 - 380 * t; q = P(math.cos(a) * R, y, math.sin(a) * R * 0.95)
            if y > -560 + 1430 * ridge * (0.9 + 0.1 * math.sin(3 * n)): continue
            if 560 < np.linalg.norm(q) < 1085: fill(w, q, W.unit(P(-math.cos(a), 0.45, -math.sin(a)) + P(0.25 * math.sin(2 * n + r), 0, 0.2 * math.cos(3 * n))), W.unit(P(-math.sin(a), 0.1 * math.sin(n * 2.3 + r), math.cos(a))), (110, 9, 160 - 60 * t), W.BLUE if y > 520 or (n * 3 + r) % 11 == 0 else PEAK, PM, 446, 1130)
    PC = "that is a car and they said can we give you a lift"; c = P(-690, -560, -330); f = W.unit(P(0.4, 0.15, -0.9)); s = W.unit(np.cross(f, UP)); [fill(w, c + f * (g - 1) * 82 + s * h * 42 + UP * 40, UP, f, (78, 62, 77), W.BLUE if g == 2 else MAN, PC, 446, 1130) for g in range(3) for h in (-1, 1)]; [fill(w, c + s * h * 42 + UP * 104 - f * 20, UP, f, (74, 56, 96), PEAK, PC, 446, 1130) for h in (-1, 1)]; [ball(c + f * u_ + s * h * 90, P(40, 40, 40), NUT, PC, 16, 12) for u_ in (-90, 90) for h in (-1, 1)]

    for i in range(23):
        for j_ in range(23):
            x, z = (i - 11) * 90, (j_ - 11) * 90; q = P(x, FY - 6, z); r_ = math.hypot(x, z)
            if np.linalg.norm(q) < 1102: fill(w, q, UP, Z, (85, 13, 85), W.BLUE if (3 * i + 5 * j_) % 17 == 0 else PEAK if (i // 2 + j_) % 2 else MAN if (i + j_) % 3 else NUT, "that is the ground and it is ever so stony", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the peanut and it has gone fourteen thousand feet", "that is his nose and it has got a wooden one on it", "that is the mountain and there is snow on the top")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "man": eye([-60, 100, -1950], [0, 20, 0], 86),
    "peanut": eye([600, -200, -1850], [40, -480, -800], 44),
    "mountain": eye([1300, 500, -1200], [0, 100, 300], 60),
}
PARTS = {"nucleus": "Furtherdown", "membrane": "Itlikesthetune", "cytoplasm": ("Snowflake", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Moth", "Space", 2))]
HIVES = []
