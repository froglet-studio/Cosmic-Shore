"""It is a pancake and they are skating on it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thelakesarehisfeet"
SEED = 3152
NAME = "They Had to Tie Bacon to Their Feet"
DESCRIPTION = "He was so big that when he was a baby it took five storks. And he had a cow, she was not a cow, he was an ox, and he was blue. It was the winter when the snow was blue and it soaked in. And he was so big that if you were at the front of him you had to have a telescope to see what his back feet were doing. And wherever he stood it filled up with water, and that is where all of the lakes are from. There are ten thousand of them, and it says so on the cars. And there were so many men to feed that they had to have a special pan. And it was as big as a field. And they tied bacon on their feet and they skated on it, to grease it. And you had to be quick. And they had a big thing for making the batter like the one on a building site, and they tossed it with a crane. And it was the men who told them. They were all in a hut in the snow, and there was nothing to do, and somebody new would come. And they told him, and they kept a straight face, to see how far they could get. And it was who could do the biggest one. And then a man used it for an advert, for wood. And now there are statues of him, and they are all trying to be the tallest one. So they are still doing it. And I said that ours was the biggest pancake in the street. And dad said ours was so big that we had to eat it in the street."
SUBJECT = "Paul Bunyan and Babe the Blue Ox, giant pancake griddle greased by skaters with bacon, Minnesota lakes, tall tales"
ORIGIN = {
    "maker": "some men in a hut, and there was nothing else to do",
    "today": "it is up in the air and they are skating to get out of the way",
    "needs": "somebody new, who has not heard it",
}
PAN, OX, CAKE = W.TEAMS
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
    n = W.unit(P(0.16, 0.86, -0.48)); a0, b0 = W.tangent_pair(n)             # it was as big as a field
    for m in range(9):
        r = 474 + 52 * m
        k = round(math.tau * r / 60)
        for i in range(k):
            g = math.tau * (i + 0.5 * (m % 2)) / k
            v = a0 * math.cos(g) + b0 * math.sin(g)
            q = v * r + n * (26 * math.sin(3 * g + 1) * m / 8 - 0.7 * m * m)
            blot = math.sin(5 * g + m) * math.sin(0.9 * m + 2 * g) > 0.45
            fill(w, q, n - v * 0.03 * m, np.cross(n, v), (48, 22, math.tau * r / k * 0.94), W.BLUE if m == 8 and i % 2 else (PAN if blot else CAKE), "it is a pancake", 446, 1130)
    for i in range(-14, 15):                                                 # they had to have a special pan
        for k in range(-13, 13):
            q = P(62 * i, 0, 62 * k - 60)
            r = np.hypot(q[0], q[2] + 60)
            if r > 830:
                continue
            q[1] = -800 + (52 if r > 780 else 0)
            if np.linalg.norm(q) < 1090:
                fill(w, q, UP, X, (58, 15, 58), W.BLUE if (i + 2 * k) % 7 == 0 else PAN, "a special pan", 446, 1130)
    for i in range(64):
        g = math.tau * i / 64
        v = P(math.cos(g), 0, math.sin(g))
        q = v * 800 + P(0, -745, -60)
        if np.linalg.norm(q) < 1095:
            fill(w, q, v, UP, (74, 20, 80), W.BLUE if i % 5 == 0 else PAN, "a special pan", 446, 1130)
    for k, (x, z, r, up) in enumerate(((-380, -520, 0.4, 1.4), (-130, -690, -0.3, 0.4), (170, -640, 2.9, 1.3), (430, -480, 2.3, 0.3), (40, -500, 0.8, 1.5))):     # and they tied bacon on their feet
        c = P(x, -755, z)
        f = W.unit(P(math.cos(r), 0, -abs(math.sin(r)))); s = np.cross(UP, f)
        u = W.unit(UP + f * 0.28)
        man(w, c, u, f, OX if k % 2 else CAKE, 1.55, ((0.8, up), (0.7, 1.0)), 0.75, hat=W.BLUE if k % 2 else None, part="you had to be quick")
        for e in (-1, 1):
            for i in range(5):
                fill(w, c + s * e * 40 + f * (44 * i - 88 + 30 * e) + UP * (6 + 9 * math.sin(1.4 * i) - 24), UP + f * 0.4 * math.cos(1.4 * i), f, (46, 12, 42), W.BLUE if i % 2 else CAKE, "bacon", 446, 1130)
        for i in range(5):
            fill(w, c - f * (120 + 52 * i) - UP * 26 + s * 16 * math.sin(i), UP, f, (14, 12, 46), W.BLUE, "bacon", 446, 1130)
    ob = P(-600, 60, 420)                                                    # he was an ox and he was blue
    for i, q in enumerate(W.fibonacci(330)):
        v = ob + q * P(420, 330, 430)
        if np.linalg.norm(v) < 500 or np.linalg.norm(v) > 1085:
            continue
        fill(w, v, q / P(420, 330, 430), UP - q * q[1] + X * 0.01, (68, 17, 68), W.BLUE if i % 8 == 0 else OX, "he was blue", 446, 1130)
    h = P(-690, 270, -330); f = W.unit(P(0.55, -0.32, -0.78)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    tube(w, [P(-690, 220, 60), h - f * 60], [200, 168], OX, "he was blue", 15, 52, lambda t, g: W.BLUE if 0.4 < t < 0.6 else OX)
    ball(h, (160, 150, 160), OX, "he was blue", 46, 15)
    for m in range(5):
        for i in range(10):
            g = math.tau * i / 10
            v = s * math.cos(g) + u * math.sin(g) * 0.85
            r = 112 - 6 * m + (16 if m == 4 else 0)
            fill(w, h + f * (120 + 40 * m) - u * (22 + 7 * m) + v * r, v, f, (math.tau * r / 10 * 0.9, 15, 37), W.BLUE if m == 4 else OX, "he was blue", 446, 1130)
    for e in (-1, 1):
        fill(w, h + f * 318 - u * 40 + s * e * 34, f, u, (26, 14, 32), CAKE, "he was blue", 446, 1130)
        ball(h + f * 116 + s * e * 104 + u * 62, 27, CAKE, "he was blue", 20, 13)
        for i in range(8):
            q = h + u * (110 + 7 * i * i) + s * e * (120 + 44 * i - 2.4 * i * i)
            if np.linalg.norm(q) < 1090:
                fill(w, q, f, s * e + u * 0.22 * i, (56 - 5.5 * i, 52 - 5 * i, 44), W.BLUE if i > 5 or i == 0 else PAN, "forty-two axe handles", 446, 1130)
        for i in range(4):
            fill(w, h - f * 20 + s * e * (160 + 38 * i) + u * (56 - 16 * i), u + f * 0.5, s * e, (74 - 10 * i, 16, 36), W.BLUE if i == 3 else OX, "he was blue", 446, 1130)
    ph = P(560, 610, 330)                                                    # he was so big that it took five storks
    f = W.unit(P(-0.45, -0.35, -0.82)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); s = s if s[0] > 0 else -s
    for q in W.fibonacci(170):
        v = ph + s * q[0] * 200 + u * q[1] * 215 + f * q[2] * 195
        if np.linalg.norm(v) < 1090:
            fill(w, v, s * q[0] + u * q[1] + f * q[2], u + s * 0.01, (56, 17, 56), PAN if q[1] < -0.12 or q[2] < -0.3 else W.BLUE, "he was so big", 446, 1130)
    for m in range(5):
        for i in range(-3 + m // 2, 4 - m // 2):
            fill(w, ph + f * (190 - 4 * abs(i) * 6) + s * 52 * i - u * (70 + 54 * m), f + s * 0.18 * i, u, (48, 26, 52), PAN if (i + m) % 4 else W.BLUE, "that is his beard", 446, 1130)
    for e in (-1, 1):
        ball(ph + f * 184 + s * e * 72 + u * 38, 27, OX, "he was so big", 20, 13)
    fill(w, ph + f * 214 - u * 8, f, u, (44, 40, 62), CAKE, "he was so big", 446, 1130)
    for i in range(16):
        g = math.tau * i / 16
        v = s * math.cos(g) + f * math.sin(g)
        for m in range(2):
            q = ph + u * (150 + 48 * m) + v * (180 - 24 * m)
            if np.linalg.norm(q) < 1090:
                fill(w, q, v, u, (68 - 8 * m, 18, 46), W.BLUE if i % 4 == 0 else CAKE, "his hat", 446, 1130)
    tube(w, [P(760, 330, 330), P(860, 90, 60), P(780, -90, -240)], [104, 84, 70], CAKE, "they tossed it", 10, 54, lambda t, g: W.BLUE if int(t * 6) % 3 == 1 else CAKE)
    ball(P(750, -120, -300), 78, W.BLUE, "they tossed it", 40, 15)
    rod(P(720, -140, -320), P(420, -330, -560), 34, PAN, "they tossed it", 48)
    for i in range(-2, 3):
        fill(w, P(350 + 0.0 * i, -368, -606) + P(0.6, 0, -0.75) * 44 * i, P(0.3, 1, 0.2), P(-0.8, -0.3, -0.5), (41, 16, 150), W.BLUE if i == 0 else PAN, "they tossed it", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "you had to be quick", "limb", "bacon", "he was so big", "that is his beard", "his hat", "they tossed it", "forty-two axe handles", "he was blue", "it is a pancake", "a special pan")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "skaters": eye([60, -380, -1210], [0, -640, -520], 92),
    "ox": eye([-260, 360, -1160], [-540, 200, -300], 92),
    "back": eye([360, 420, 1010], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Strongman", "membrane": "Pines", "cytoplasm": ("Topofthestairs", "even"), "sky": "Toedancers"}
FLORA = [
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Elasmotherium", "Time", 2), ("Moose", "Mass", 2), ("Bear", "Mass", 2), ("Megaloceros", "Space", 2), ("Siskin", "Charge", 4))]
HIVES = []
