"""It is a man and he is made out of metal and he goes round the island.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "threetimesaday"
SEED = 3179
NAME = "There Was Only the One Vein"
DESCRIPTION = "He was as tall as the cliffs and he was bronze all the way through. And he had one job. He had to go round the island three times every day, and if there was a boat he threw a rock at it. And if they got off the boat then he got into a fire until he was red hot and he gave them a cuddle. That is what it says. And nobody could hurt him because there was nothing to hurt. Only he did have one vein. It went from his neck right down to his foot, and it was not blood in it, it was sort of gold. And there was a nail in his ankle to keep it all in. Like a plug. And a boat came, and there was a lady on it, and she did not throw anything. She just talked to him. She said, you could live for ever, and I know how to do it, and I only need to have a look at that nail. And he let her. And it all ran out on the beach like hot lead and he stood there for a bit. And then he did not. And I said to my mum, why did he let her. And she said that nobody had ever talked to him before. And there is a bath at my nan's, and I always hold the plug in with my foot."
SUBJECT = "Talos the bronze giant of Crete, single vein with ichor sealed by a nail at the ankle, Medea, Argonauts"
ORIGIN = {
    "maker": "a blacksmith who was a god, on a slow day",
    "today": "there is a lady at his foot and she is being ever so nice",
    "needs": "somebody to say no thank you",
}
BRONZE, BOAT, VEIN = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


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
    for m in range(13):                                                      # he is bronze all the way through
        y = -430 + 74 * m
        t = m / 12
        rx = 470 + 130 * math.sin(math.pi * (0.10 + 0.80 * t)); rz = 455 + 60 * math.sin(math.pi * t)
        if m > 10:
            rx, rz = rx * (0.90 if m == 11 else 0.72), rz * (0.92 if m == 11 else 0.76)
        n = max(10, round(math.tau * (rx + rz) / 2 / 80))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            v = P(math.cos(a), 0, math.sin(a))
            if v[2] < -0.42 and 1 < m < 10 and abs(v[0]) < 0.78 - 0.02 * abs(m - 6) ** 2:
                continue
            q = P(v[0] * rx, y, v[2] * rz)
            fill(w, q, P(v[0] / rx, 0.0006 * (m - 6) / 2, v[2] / rz), UP, (math.tau * (rx + rz) / 2 / n * 0.92, 8, 68), W.BLUE if m == 0 or (i * 5 + m * 2) % 13 == 0 else BRONZE, "he is bronze all the way through", 446, 1130)
    for e in (-1, 1):                                                        # his chest plate stands open
        for m in range(9):
            q = P(e * (470 - 3 * (m - 4) ** 2), -290 + 74 * m, -410)
            fill(w, q, P(e * 0.4, 0, -1), UP, (54, 40, 66), W.BLUE if m % 3 == 0 else BRONZE, "he is bronze all the way through", 446, 1130)
    hd = P(0, 760, -40)
    for q in W.fibonacci(210):                                               # and he never says anything
        if q[1] > -0.75:
            face = q[2] < -0.80 and -0.5 < q[1] < 0.3
            if not face:
                fill(w, hd + q * P(190, 215, 200), q, UP - q * q[1] + X * 0.01, (50, 18, 54), W.BLUE if abs(q[1] - 0.32) < 0.07 else BRONZE, "he never says anything", 446, 1130)
    for e in (-1, 1):
        for i in range(3):
            fill(w, hd + P(e * (46 + 32 * i), 34 + 6 * i, -218 + 10 * i), -Z, X, (24, 24, 30), VEIN, "he never says anything", 446, 1130)
        for m in range(4):
            fill(w, hd + P(e * 74, -30 - 44 * m, -196 + 8 * m), -Z + X * e * 0.4, UP, (58, 24, 41), BRONZE, "he never says anything", 446, 1130)
    for i in range(4):
        fill(w, hd + P(0, 60 - 42 * i, -232 - 7 * i), -Z, UP, (28, 30, 39), W.BLUE if i == 3 else BRONZE, "he never says anything", 446, 1130)
    for i in range(15):                                                      # a crest on his hat
        a = -0.75 + 2.6 * i / 14
        v = P(0, math.cos(a), math.sin(a))
        for m in range(2):
            q = hd + v * (246 + 46 * m)
            if np.linalg.norm(q) < 1105:
                fill(w, q, X, v, (46, 40 - 8 * m, 44), W.BLUE if m else BOAT, "he never says anything", 446, 1130)
    tube(w, [P(-560, 430, 0), P(-800, 360, -190), P(-840, 90, -420), P(-690, 160, -640)], [120, 98, 88, 70], BRONZE, "he goes round three times a day", 11, 52, lambda t, g: W.BLUE if 1.0 < t < 1.2 else BRONZE)
    tube(w, [P(560, 430, 0), P(810, 480, -160), P(740, 700, -330)], [120, 98, 76], BRONZE, "he goes round three times a day", 11, 52, lambda t, g: W.BLUE if 1.0 < t < 1.2 else BRONZE)
    for q in W.fibonacci(120):                                               # if there was a boat he threw a rock at it
        fill(w, P(620, 830, -400) * 0.93 + q * (138 + 22 * math.sin(7 * q[0] + 5 * q[1])), q + 0.35 * P(math.sin(9 * q[1]), math.sin(8 * q[2]), math.sin(7 * q[0])), W.tangent_pair(q)[0], (54, 24, 50), W.BLUE if q[1] > 0.7 else BOAT, "if there was a boat he threw a rock", 446, 1130)
    for e in (-1, 1):
        tube(w, [P(e * 250, -480, 40), P(e * 330, -640, 0 if e < 0 else -80), P(e * 300, -850, 60 if e < 0 else -150)], [170, 128, 104], BRONZE, "he goes round three times a day", 13, 54, lambda t, g: W.BLUE if 0.95 < t < 1.2 else BRONZE)
        for i in range(4):
            for k in range(-1, 2):
                q = P(e * 300 + 62 * k, -905 + 14 * (i == 0), (60 if e < 0 else -150) - 60 - 56 * i)
                fill(w, q, UP - Z * 0.2, Z, (56, 44, 52), W.BLUE if i == 3 else BRONZE, "he goes round three times a day", 446, 1130)
    vp = [P(170, 590, -330), P(330, 480, -520), P(560, 280, -470), P(600, 0, -440), P(560, -280, -410), P(420, -500, -330), P(440, -680, -300), P(400, -830, -330)]
    tube(w, vp, [38, 40, 40, 38, 38, 36, 34, 32], VEIN, "there was only the one vein", 7, 40, lambda t, g: W.BLUE if g == 0 else VEIN)
    for i in range(3):                                                       # and there was a nail in his ankle
        fill(w, P(400 + 34 * i, -850, -350 - 26 * i), P(0.8, 0, -0.6), UP, (26 if i < 2 else 74, 40, 26 if i < 2 else 74), W.BLUE if i < 2 else BOAT, "a nail in his ankle", 446, 1130)
    for i in range(24):                                                      # and it all ran out on the beach
        g = i * W.GOLDEN; r = 50 + 34 * math.sqrt(i)
        fill(w, P(470 + r * math.cos(g), -935, -330 + r * math.sin(g)), UP, P(math.cos(g), 0, math.sin(g)), (50, 24, 56), VEIN if i % 5 else W.BLUE, "it all ran out on the beach", 446, 1130)
    man(w, P(560, -905, -470), UP, P(-0.75, 0, 0.55), BOAT, 1.35, ((0.8, 0.1), (0.9, 0.4)), 0.1, part="she was ever so nice")
    for m in range(4):
        for i in range(11):
            a = math.tau * i / 11; v = P(math.cos(a), 0, math.sin(a)); r = 48 + 15 * m
            fill(w, P(560, -905 + 130 - 33 * m, -470) + v * r, v, UP, (math.tau * r / 11 * 0.9, 13, 31), W.BLUE if m == 3 else BOAT, "she was ever so nice", 446, 1130)
    bc = P(-430, -800, -560); d = W.unit(P(0.9, 0, -0.25)); s = np.cross(UP, d)                   # and a boat came
    for i in range(-7, 8):
        hw = 92 * math.sqrt(max(0.03, 1 - (i / 7.6) ** 2)); up = 0.9 * i * i
        for e in (-1, 1):
            for m in range(3):
                fill(w, bc + d * 44 * i + s * e * hw * (0.62 + 0.19 * m) + UP * (up - 60 + 42 * m), s * e - UP * 0.4, d, (40, 18, 42), W.BLUE if m == 2 and i % 2 else BOAT, "a boat came", 446, 1130)
        fill(w, bc + d * 44 * i + UP * (up - 82), UP, d, (max(24, hw * 1.0), 20, 42), BOAT, "a boat came", 446, 1130)
    rod(bc - UP * 40, bc + UP * 340, 24, W.BLUE, "a boat came", 48)
    for i in range(-3, 4):
        for j in range(5):
            fill(w, bc + s * (46 * i) + UP * (110 + 46 * j) + d * (60 - 5 * i * i - 6 * (j - 2) ** 2), d, UP, (43, 13, 43), W.BLUE if i % 2 else BOAT, "a boat came", 446, 1130)
    for i in range(-15, 16):
        for k in range(-14, 14):
            q = P(64 * i, 0, 64 * k)
            ph = q[2] / 90 + 0.8 * math.sin(q[0] / 170)
            q[1] = -960 + 22 * math.sin(ph)
            if np.linalg.norm(q) < 1105:
                fill(w, q, UP - Z * 0.3 * math.cos(ph), X, (60, 14, 60), W.BLUE if math.sin(ph) > 0.6 else VEIN if (i + k) % 3 else BOAT, "all round the island", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a nail in his ankle", "there was only the one vein", "she was ever so nice", "limb", "he never says anything", "a boat came", "if there was a boat he threw a rock", "it all ran out on the beach", "he goes round three times a day", "he is bronze all the way through", "all round the island")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "nail": eye([700, -560, -1140], [430, -760, -300], 84),
    "boat": eye([-640, -340, -1200], [-300, -600, -300], 92),
    "face": eye([-120, 560, -1260], [0, 500, 0], 88),
}
PARTS = {"nucleus": "Gears", "membrane": "Crewoftwelve", "cytoplasm": ("Nail", "even"), "sky": "Seaside"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Time", 4), ("Swift", "Space", 3), ("Crab", "Mass", 4))]
HIVES = []
