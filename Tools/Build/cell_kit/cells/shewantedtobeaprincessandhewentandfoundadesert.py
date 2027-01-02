"""Can I be a real one? Yes. Give me until your birthday.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewantedtobeaprincessandhewentandfoundadesert"
SEED = 4136
NAME = "He Had to Ride for Fourteen Hours and He Had a Flag"
DESCRIPTION = "It is a flag, and it is in a desert, and there is a daddy next to it, and he is very hot. And his little girl was six, and she said, will I be a princess? And he said, yes. And she said, no, a real one. And he said, yes. And then he thought, oh dear. And so he looked, and he looked, and there is a bit of the world that nobody wants. And there are two countries, and they each say, it is not mine, it is yours. And it is because if you say that you want it then you do not get the other bit, and the other bit has got the sea. And it is only sand and stones. And so he got on an aeroplane, and then he was on a camel, or it was a car, and it was all day. And she had made the flag, and it had a crown on it, and some stars. And he put it on a hill, and it was her birthday. And he rang her up, and he said, your highness. And she had a crown at school. And her brothers had to do it as well, they had to say, your highness, when they wanted the salt. And other people have been and put their flags too, and there are quite a lot now. And the people with the goats live there and nobody asked them."
SUBJECT = "Bir Tawil, unclaimed land between Egypt and Sudan, father plants a flag for princess daughter 2014"
ORIGIN = {
    "maker": "the sun, it was so hot, it was her birthday",
    "today": "crunch, crunch, flap flap, ring ring, your highness",
    "needs": "a kingdom with a bit of shade",
}
FLAG, SAND, ROYAL = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is the flag, she made it, it is as big as a field, it has got a crown on it, the core is the sun underneath
    PF = "that is the flag and she made it all herself"; FY = -800
    pic = ("..............","..O....O....O.",".OO...OO...OO.",".OOO.OOOO.OOO.",".OOOOOOOOOOOO.",".OBOOOBBOOOBO.",".OOOOOOOOOOOO.","..............")
    for (r, row) in enumerate(pic):
        for (c_, ch) in enumerate(row):
            x = -560 + 84 * (c_ + 0.5); ph = c_ * 0.62; z = -70 + 78 * math.sin(ph); y = 1010 - 58 * r + 0 * c_ - 26 * math.sin(ph * 0.5); q = P(x, y, z); r_ = np.linalg.norm(q)
            if 508 < r_ < 1092: fill(w, q, W.unit(P(0.75 * math.cos(ph), 0, -1)), UP, (92, 12, 55), W.BLUE if ch == "B" else SAND if ch == "O" else FLAG, PF, 446, 1130)
    [fill(w, P(-600, FY + 40 + 82 * g, -60), -Z, UP, (34, 34, 78), W.BLUE if g % 5 == 4 else SAND, "that is the pole and he carried it all day", 446, 1130) for g in range(21) if np.linalg.norm(P(-600, FY + 40 + 82 * g, -60)) < 1090]
    # that is the daddy, he is ringing her up, that is her, she has got a crown, and those are her brothers, they have to bow
    PD = "that is the daddy and he says your highness"; c = P(-430, FY + 110, -640); f = W.unit(P(0.7, 0, -0.6)); man(w, c, UP, f, FLAG, 2.0, ((0.9, 2.6), (0.5, 0.6)), 0.1, part=PD); hd(c + UP * 392, 54, f, W.BLUE, ROYAL, PD, False); fill(w, c + UP * 392 + np.cross(UP, f) * 66, np.cross(UP, f), UP, (30, 18, 80), ROYAL, PD, 446, 1130); [fill(w, c + UP * (448 + 22 * g), UP, f, (180 - 90 * g, 20, 180 - 90 * g), SAND if g == 0 else W.BLUE, PD, 446, 1130) for g in range(2)]
    PG = "that is her and she is a real one now"; c = P(260, FY + 130, -700); f = W.unit(P(-0.4, 0, -0.9)); [fill(w, c + UP * y + P(math.cos(b), 0, math.sin(b)) * R, W.unit(P(math.cos(b), 0.5, math.sin(b))), UP, (R * 0.72, 12, 72), W.BLUE if n % 3 == 0 else ROYAL, PG, 446, 1130) for (y, R) in ((36, 126), (100, 92)) for n in range(8) for b in [math.tau * n / 8]]; man(w, c + UP * 40, UP, f, ROYAL, 1.4, ((0.6, 2.7), (0.8, 2.2)), 0.0, part=PG); h = c + UP * 314; hd(h, 48, W.unit(f + UP * 0.2), W.BLUE, FLAG, PG, True); [fill(w, h + UP * (62 + 10 * (n % 2)) + P(math.cos(b), 0, math.sin(b)) * 40, P(math.cos(b), 0, math.sin(b)), UP, (40, 13, 66), SAND, PG, 446, 1130) for n in range(6) for b in [math.tau * n / 6]]
    PB = "and those are her brothers and they want the salt"
    for (i, (x, z)) in enumerate(((60, -780), (480, -610))): c = P(x, FY + 90, z); f = W.unit(P(260 - x, 0, -700 - z)); up = W.unit(UP + f * 0.95); man(w, c, up, f, FLAG if i else SAND, 1.35, ((0.4, 0.7), (0.5, 0.9)), 0.0, part=PB); hd(c + up * 265, 38, W.unit(f - UP * 0.4), W.BLUE, ROYAL, PB, False)
    PC = "that is the camel or it might be a car"; o = P(-640, FY + 210, 130); [ball(o + P(e * 78, 70, 0), P(66, 78, 62), SAND, PC, 24, 13) for e in (-1, 1)]; ball(o, P(156, 62, 70), SAND, PC, 32, 13); [fill(w, o + P(dx, -96 - 60 * g, dz), Z, UP, (28, 28, 57), W.BLUE if g else SAND, PC, 446, 1130) for dx in (-100, 100) for dz in (-40, 40) for g in range(2)]; tube(w, [o + P(150, 10, -20), o + P(210, 70, -30), o + P(226, 160, -40)], [36, 32, 30], SAND, PC, 6, 52, lambda t, k: SAND, th=12); ball(o + P(256, 196, -50), P(60, 36, 36), SAND, PC, 20, 12)
    for i in range(23):
        for j in range(23):
            x, z = (i - 11) * 90, (j - 11) * 90; y = FY + 50 + 62 * math.sin(x / 210 + 0.6 * math.sin(z / 200)) + 30 * math.cos(z / 130); q = P(x, y, z); g_ = P(-62 / 210 * math.cos(x / 210), 1, 30 / 130 * math.sin(z / 130))
            if np.linalg.norm(q) < 1095: fill(w, q, W.unit(g_), Z, (85, 11, 85), W.BLUE if math.sin(x / 210 + 0.6 * math.sin(z / 200)) > 0.93 else SAND if (i + j // 2) % 2 else ROYAL if i % 4 < 2 else FLAG, "that is the desert and nobody else wanted it", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is her and she is a real one now", "that is the daddy and he says your highness", "and those are her brothers and they want the salt")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "flag": eye([-60, 200, -1950], [0, 130, 0], 92),
    "highness": eye([60, -250, -1950], [30, -520, -700], 54),
    "camel": eye([-1300, 0, -1200], [-560, -540, 60], 46),
}
PARTS = {"nucleus": "Campfires", "membrane": "Kites", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hoodia", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.3},
    {"species": "SpiralAloe", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "OldManCactus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("AntLion", "Charge", 4), ("Lycosa", "Mass", 4), ("Phrynosoma", "Time", 4), ("Solifuge", "Space", 4), ("Basilisk", "Charge", 4))]
HIVES = []
