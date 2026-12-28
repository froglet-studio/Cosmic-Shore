"""It is an arm and it is hanging up.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thedoorwasonlyshut"
SEED = 3135
NAME = "He Went Home Without It"
DESCRIPTION = "There was a hall and it was the best one, and they sang in it every night. And something lived in the bog, and it could hear them. And it had not been asked. And it came in and it ate thirty of them, and it did it for twelve years, and so they all went and slept in the shed. And somebody came over the sea in a boat to help, and he said, I will not use a sword because it has not got one. He said that was only fair. So he lay down and he pretended to be asleep. And the door had got iron on, and it only touched it and it fell in. And it ate one man all up, even his feet. And then it put its hand out for the next one. And he got hold of it. That was all he did! He held its hand and he did not let go. And it had never met anybody who held on. It wanted to go home. And they broke all of the benches, and the whole hall was shaking and people were outside in the cold listening. And its arm came off. And it went home without it, back to the bog. And they hung it up under the roof, and everybody came to look at the nails. And the next night its mum came. And there is only one of the book. And it was in a fire, and somebody threw it out of the window, and all of the edges are brown and they come off. So there are words that are gone. There was nobody who held on to those."
SUBJECT = "Beowulf and Grendel, the torn off arm hung in Heorot, Grendel's mother, burnt manuscript"
ORIGIN = {
    "maker": "nobody, he had just always been in the bog",
    "today": "they have hung it up and they are looking at the nails",
    "needs": "it back",
}
HALL, ARM, FIRE = W.TEAMS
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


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
    top = P(0, 610, 60)                                                      # they hung it up under the roof
    pts = [P(760, 700, 120), P(470, 690, 110), P(210, 660, 70), P(0, 560, 30)]
    tube(w, pts, [150, 128, 118, 132], ARM, "it is an arm", 13, 48, lambda t, g: W.BLUE if int(t * 6) % 6 == 5 else ARM)
    for i in range(16):                                                      # its arm came off
        g = math.tau * i / 16
        v = UP * math.sin(g) + Z * math.cos(g)
        for m in range(1 + i % 3):
            fill(w, P(790 + 40 * m, 706, 122) + v * (128 - 26 * m), v, X, (38 - 8 * m, 15, 52), FIRE if m == 0 else W.BLUE, "it came off", 446, 1130)
    for q in W.fibonacci(170):
        if q[1] > 0.38:
            fill(w, q * P(505, 505, 505), q, X + Z * 0.3, (62, 22, 62), W.BLUE if q[1] > 0.93 else ARM, "a hand", 446, 1130)
    for k in range(5):
        a = (-2.62, -2.02, -1.42, -0.82, 0.60)[k]
        o = P(math.cos(a), 0, math.sin(a))
        L = 5 if k < 4 else 4
        for i in range(L):
            b0 = 0.36 - 0.34 * i; b1 = b0 - 0.32
            p0 = (o * math.cos(b0) + UP * math.sin(b0)) * 540; p1 = (o * math.cos(b1) + UP * math.sin(b1)) * 540
            tube(w, [p0, p1], [70 - 5 * i, 64 - 5 * i], ARM, "a hand", 9, 46, lambda t, g: W.BLUE if t < 0.15 else ARM)
        p = (o * math.cos(b1) + UP * math.sin(b1)) * 540
        d = W.unit(o * math.sin(-b1) * 0.35 - UP + o * -0.10)
        for m in range(5):                                                   # look at the nails
            fill(w, p + d * (26 + 40 * m) + o * 5 * m, o, d, (62 - 11 * m, 34 - 5 * m, 38), FIRE if m else W.BLUE, "look at the nails", 446, 1130)
    for j in range(-9, 10):                                                  # there was a hall
        for e in (-1, 1):
            for i in range(9):
                x = e * (70 + 62 * i)
                y = 930 - 50 * i
                q = P(x * 1.12, y, 110 * j)
                if (j % 2 == 0 or i == 8) and 600 < np.linalg.norm(q) < 1090:
                    fill(w, q, P(e * 0.62, 1, 0), P(1, -0.72 * e, 0), (96 if j % 2 == 0 else 60, 11, 60), W.BLUE if i % 4 == 3 else HALL, "the roof", 446, 1130)
    for i in range(-15, 16):
        fill(w, P(0, 860, 62 * i), X, Z, (40, 24, 58), W.BLUE if i % 5 == 0 else HALL, "the roof", 446, 1130)
    for e in (-1, 1):
        for z in (-560, -80, 400):
            for i in range(22):
                q = P(e * 770, -830 + 60 * i, z)
                if np.linalg.norm(q) < 1080:
                    fill(w, q, X, UP, (48, 48, 57), W.BLUE if i % 5 == 2 else HALL, "posts", 446, 1130)
        for z in (-420, 60, 430):                                            # they broke all of the benches
            c = P(e * 470, -760, z)
            d = W.unit(P(0.25 * e, 0.35 if z == 60 else 0.0, 1))
            for i in range(-3, 4):
                fill(w, c + d * 58 * i, UP, d, (108, 24, 54), W.BLUE if i == 3 else FIRE, "the benches", 446, 1130)
            for i in (-2, 2):
                fill(w, c + d * 58 * i - UP * 44, X, UP, (70, 24, 60), HALL, "the benches", 446, 1130)
    for (x, z, k, h, up) in ((-400, -690, 1.75, 1, 1.5), (-180, -800, 1.6, 0, 0.3), (330, -760, 1.8, 0, 1.55), (560, -560, 1.7, 1, 0.2), (-610, -470, 1.6, 0, 1.2)):      # everybody came to look at it
        c = P(x, -812, z)
        f = W.unit(P(-x, 0, -z))
        man(w, c, UP, f, FIRE if h else HALL, k, ((0.6, up), (0.4, 0.2)), 0.2, hat=W.BLUE if h else None, part="everybody came to look")
        s = np.cross(UP, f)
        for m in range(5):
            for i in (-1, 0, 1):
                fill(w, c - f * (52 + 7 * m) * k * 0.8 + s * 34 * i + UP * (150 - 27 * m) * k, f, UP, (31, 12, 42), W.BLUE if i == 0 else (HALL if h else FIRE), "everybody came to look", 446, 1130)
    c = P(0, -800, -330)                                                     # they sang in it every night
    for i in range(16):
        a = math.tau * i / 16
        fill(w, c + P(math.cos(a) * 250, 0, math.sin(a) * 200), UP, P(math.cos(a), 0, math.sin(a)), (74, 52, 56), W.BLUE if i % 2 else HALL, "the fire", 446, 1130)
    for k in range(17):
        a = k * W.GOLDEN; r = 170 * math.sqrt((k + 0.5) / 17)
        H = 5 - int(r / 50)
        for i in range(H):
            fill(w, c + P(math.cos(a) * r * (1 - 0.13 * i) + 9 * math.sin(2 * i + k), 20 + 48 * i, math.sin(a) * r * (1 - 0.13 * i)), P(math.cos(k), 0, math.sin(k)), UP + X * 0.3 * math.sin(i + k), (50 - 8 * i, 26 - 3 * i, 46), W.BLUE if i == H - 1 else FIRE, "the fire", 446, 1130)
    for i in range(-12, 13):
        for k in range(-15, 14):
            q = P(64 * i, -850, 64 * k)
            if np.linalg.norm(q) < 1100 and i % 4:
                fill(w, q, UP, Z, (59, 9, 60), W.BLUE if (k + i * 3) % 3 == 0 else HALL, "the floor", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "look at the nails", "it is an arm", "it came off", "a hand", "everybody came to look", "limb", "the fire", "the benches", "posts", "the roof", "the floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "nails": eye([-260, -330, -1130], [0, -60, -300], 92),
    "people": eye([460, -420, -1140], [-60, -560, -560], 90),
    "above": eye([-700, 420, -860], [100, 160, 0], 100),
}
PARTS = {"nucleus": "Couldyougetthat", "membrane": "Swords", "cytoplasm": ("Ash", "even"), "sky": "Allofithis"}
FLORA = [
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Mass", 4), ("BlanketOctopus", "Space", 4), ("Seal", "Mass", 2), ("Uca", "Charge", 4), ("Cotylorhiza", "Time", 4))]
HIVES = []
