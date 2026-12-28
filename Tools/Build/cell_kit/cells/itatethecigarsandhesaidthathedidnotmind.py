"""It is a wombat and it is asleep in the middle of the dinner.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itatethecigarsandhesaidthathedidnotmind"
SEED = 3614
NAME = "They Had to Pass the Potatoes Round the Outside of It"
DESCRIPTION = "He was a painter, and he did ladies with very long necks and very big hair. And he had a house by the river, and he had a garden, and he had animals in it. And there were peacocks, and the neighbours wrote a letter. And there was an armadillo and it came up through next door's kitchen floor. And there was a raccoon and it lived in a drawer. And he wanted an elephant, and it was so it could clean the windows, and people would ask who lived there. And he had always wanted a wombat. And he used to go to the zoo and he used to say, meet you at the wombat. And then he got one. And he said that it was a joy and a triumph and a delight and a madness. And when there were people to dinner it came as well, and it got on the table, and it went to sleep in the big dish in the middle, with the flowers round it. And nobody was allowed to move it. And there was one night when they were all talking, and it was about something very clever. And it ate a whole box of cigars. And it was not very well after that. And he did a drawing, and it is him, and he is crying into a hanky, and it is on its back."
SUBJECT = "Dante Gabriel Rossetti's pet wombat Top at 16 Cheyne Walk, Chelsea, in 1869, asleep in the epergne on the dining table, with his peacocks, armadillo and raccoon."
ORIGIN = {
    "maker": "a gentleman who liked to be woken up by it",
    "today": "it has turned over once",
    "needs": "somebody to pass the potatoes",
}
WOMBAT, GUEST, TABLE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    def lily(b, d, s_, dm, part):                                             # a lily: a stalk and six petals bent back
        d = W.unit(d); t1, t2 = W.tangent_pair(d); rod(b, b + d * 120 * s_, 16 * s_, dm, part, 44); c = b + d * 130 * s_
        for z_ in range(6): q = math.tau * z_ / 6; o = t1 * math.cos(q) + t2 * math.sin(q); fill(w, c + o * 34 * s_ + d * 30 * s_, W.unit(o - d * 0.2), W.unit(d + o * 0.7), (34 * s_, 19, 60 * s_), W.BLUE, part, 446, 1130); fill(w, c + o * 84 * s_ + d * 64 * s_, W.unit(d * 0.9 - o * 0.2), W.unit(o + d * 0.1), (32 * s_, 24, 54 * s_), W.BLUE if z_ % 2 else dm, part, 446, 1130)
    for r in range(11):                                                       # and it got on the table, and it went to sleep: the core is going up and down on its tummy
        for j in range(26):
            a = math.tau * j / 26; u = -1 + 2 * (r + 0.5) / 11; rr = math.sqrt(max(0, 1 - u * u)) ** 0.8; q = P(u * 800, math.sin(a) * rr * 250 - 690 + 40 * u * u, math.cos(a) * rr * 330 - 90); n = W.unit(P(u * 0.7, math.sin(a) * rr / 0.75, math.cos(a) * rr))
            (fill(w, q, n, P(1, 0, -u * 0.2), (math.tau * rr * 290 / 26 * 0.95, 13, 138), W.BLUE if (math.sin(a) > 0.80 and abs(u) < 0.5 and (j + r) % 2) or (j * 5 + r * 3) % 13 == 0 else WOMBAT, "it got on the table and it went to sleep in the big dish", 446, 1130) if 485 < np.linalg.norm(q) < 1106 and rr > 0.2 and q[1] > -960 else None)
    hw = P(-720, -330, -430); ball(hw, (210, 178, 190), WOMBAT, "it was a joy and a triumph and a delight and a madness", 60, 18, lambda q: W.BLUE if (q[0] < -0.35 and q[1] < 0.1 and q[2] < -0.2) else WOMBAT); f = W.unit(P(-0.35, 0.15, -0.9))
    ball(hw + f * 196 - UP * 30, (74, 56, 40), GUEST, "it was a joy and a triumph and a delight and a madness", 30, 15); [ball(hw + P(e * 128, 172, 10), (56, 66, 30), WOMBAT, "it was a joy and a triumph and a delight and a madness", 26, 14, lambda q: W.BLUE if q[2] < -0.5 else WOMBAT) for e in (-1, 1)]
    for e in (-1, 1): [fill(w, hw + f * 172 + np.cross(UP, f) * (88 * e + 26 * v) + UP * (52 - 14 * (v == 0)), f, np.cross(UP, f) + UP * 0.5 * v, (15, 18, 34), TABLE, "it was a joy and a triumph and a delight and a madness", 446, 1130) for v in (-1, 0, 1)]
    for e, x in ((-1, -330), (1, 430)): tube(w, [P(x, -560, -330), P(x - 20, -380, -480), P(x + 40, -300, -540)], [76, 62, 54], WOMBAT, "it had got its paws up", 9, 52, lambda t, k: W.BLUE if t > 0.8 else WOMBAT)
    tube(w, [P(640, -640, -330), P(790, -500, -400), P(760, -390, -430)], [88, 70, 60], WOMBAT, "it had got its paws up", 9, 52, lambda t, k: W.BLUE if t > 0.8 else WOMBAT)
    for n in range(22): a = math.tau * n / 22; b = P(math.cos(a) * 690, -470 + 90 * abs(math.sin(a)) * 0, math.sin(a) * 640 + 40); (lily(b, P(math.cos(a), 0.9, math.sin(a)), 0.95, (GUEST, TABLE)[n % 2], "there were flowers round it") if math.sin(a) > -0.25 and np.linalg.norm(b) > 505 and np.linalg.norm(b + P(math.cos(a) * 150, 170, math.sin(a) * 150)) < 1100 else None)
    for i in range(-8, 9):                                                    # the table, and there is a cloth on it
        for j in range(-5, 5): p = P(112 * i, -950 + 0.00003 * (112 * i) ** 2, 112 * j); (fill(w, p, UP, X, (106, 15, 106), TABLE if (i + j) % 2 else GUEST if (i - j) % 4 == 0 else W.BLUE, "you had to pass the potatoes round the outside", 446, 1130) if np.linalg.norm(p) < 1108 else None)
    for n in range(7):                                                        # and they were all talking, and it was about something very clever
        a = math.radians(-14 + 208 * n / 6); c = P(math.cos(a) * 860, -330 + 20 * (n % 2), math.sin(a) * 720 + 60); f_ = W.unit(P(-c[0], 0, -c[2])); (man(w, c, UP, f_, GUEST if n % 2 else TABLE, 2.0, ((1.3, 1.9), (1.2, 1.2)) if n % 2 else ((1.2, 1.2), (1.3, 1.7)), 0.05, part="they were all talking and it was about something very clever"), hd(c + UP * 386, 68, f_, W.BLUE, (WOMBAT, TABLE, GUEST)[n % 3], "they were all talking and it was about something very clever", 0.6 + 0.5 * (n % 3))) if np.linalg.norm(c + UP * 440) < 1080 else None
    cb = P(90, -760, -640); [fill(w, cb + P(52 * i, 0, 44 * j), UP, X, (42, 40, 50), TABLE, "it ate a whole box of cigars", 446, 1130) for i in (-1, 0, 1) for j in (0, 1)]; [rod(cb + P(-70 + 36 * i, 34, -70), cb + P(-70 + 36 * i, 34 + 12 * i, -170), 24, GUEST if i % 2 else WOMBAT, "it ate a whole box of cigars", 34, 2) for i in range(5)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it ate a whole box of cigars", "there were flowers round it", "it was a joy and a triumph and a delight and a madness", "it had got its paws up", "they were all talking and it was about something very clever")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "wombat": eye([0, 160, -2050], [0, -60, 0], 84),
    "face": eye([-960, -60, -1500], [-420, -160, -160], 66),
    "guests": eye([260, 420, -1650], [40, -100, 40], 74),
}
PARTS = {"nucleus": "Lamp", "membrane": "Festmasks", "cytoplasm": ("Cherries", "even"), "sky": "Attic"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Squirrel", "Mass", 3), ("Meleagris", "Charge", 4), ("Triops", "Time", 4), ("Cockroach", "Time", 3), ("WaterStrider", "Space", 3))]
HIVES = []
