"""It is a cat and he has got a man to be Lord Mayor.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "turnagain"
SEED = 3077
NAME = "That Is What the Bells Said"
DESCRIPTION = "It is a hill, and there is a boy sitting on a stone, and he has got a stick with a hanky on it. And there is a cat. And he is running away from London, because it was not made of gold. He looked, and it was the same stuff that they have got at home. And it is early, and it is all down there in the smoke. And there are some bells. And you know what bells do, they go down the scale, they just go down and down. And he listened. And it was his name! It said turn again. It said Whittington. And it had it three times, Lord Mayor of London. And my mum said, that is your own head that does that. If you have got a train or a washing machine and you are tired, then it will say whatever it is that you want. And I said, but he was. He was Lord Mayor. He was a real one, and he was it four times, because they did one more after. And he never had a cat, she said. And he was never poor. But he left all of his money to people, and there is still some of it! There are some old ladies who get it now, and it is six hundred years. So somebody gave him a cat back. And there is a stone on the hill, and there is a cat on it, and she is looking over her shoulder."
SUBJECT = "Dick Whittington and his cat on Highgate Hill hearing Bow Bells, turn again Whittington, pareidolia in sound"
ORIGIN = {
    "maker": "some bells, a long way off",
    "today": "he has stopped to have a listen",
    "needs": "turning round",
}
HILL, BELL, BOY = W.TEAMS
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


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    def bell(c, s2, col, tilt):                                              # and you know what bells do
        ax = W.unit(UP + X * tilt)
        a = W.unit(X - ax * (X @ ax))
        b = np.cross(ax, a)
        prof = ((0.18, 0.05), (0.48, -0.06), (0.60, -0.36), (0.64, -0.70), (0.74, -1.02), (0.96, -1.30), (1.12, -1.46))
        for m in range(len(prof) - 1):
            (r0, y0), (r1, y1) = prof[m], prof[m + 1]
            r, y = (r0 + r1) / 2 * s2, (y0 + y1) / 2 * s2
            L = math.hypot(r1 - r0, y1 - y0)
            n = max(8, round(math.tau * r / 40))
            for i in range(n):
                g = math.tau * (i + 0.5 * (m % 2)) / n
                o = a * math.cos(g) + b * math.sin(g)
                al = (o * (r1 - r0) + ax * (y1 - y0)) / L
                nn = o * (y0 - y1) / L + ax * (r1 - r0) / L
                fill(w, c + o * r + ax * y, nn, al, (math.tau * r / n * 0.9, 14, L * s2 * 0.9), W.BLUE if m == 4 else col, "some bells", 446, 1130)
        for q in W.fibonacci(16):
            fill(w, c - ax * 1.50 * s2 - a * tilt * 0.5 * s2 + q * 0.17 * s2, q, W.tangent_pair(q)[0], (0.15 * s2, 12, 0.15 * s2), BOY, "some bells", 446, 1130)
        for e in (-1, 1):
            for i in range(3):
                fill(w, c + ax * (0.12 + 0.13 * i) * s2 + a * e * (0.16 - 0.04 * i) * s2, b, ax, (0.10 * s2, 0.12 * s2, 0.12 * s2), W.BLUE, "some bells", 446, 1130)
    for k in range(8):                                                       # they go down the scale, they just go down and down
        g = 2.75 - k * 0.52
        s2 = 108 + 13 * k
        y = 700 - 92 * k
        r = 760 + 12 * k
        c = P(r * math.cos(g), y, r * math.sin(g))
        if np.linalg.norm(c) > 1010:
            c *= 1010 / np.linalg.norm(c)
        bell(c, s2, BELL, 0.55 * (-1) ** k)
    top = lambda x, z: -470 - 0.00042 * ((x + 180) ** 2 + (z + 620) ** 2) + 9 * math.sin(x / 60) * math.cos(z / 70)
    for i in range(-20, 14):                                                 # it is a hill
        for j in range(-20, 14):
            x, z = 52 * i + (26 if j % 2 else 0), 52 * j
            y = top(x, z)
            q = P(x, y, z)
            rr = np.linalg.norm(q)
            if y < -900 or rr > 1150 or rr < 440:
                continue
            nn = W.unit(P(0.00084 * (x + 180), 1, 0.00084 * (z + 620)))
            path = abs(x - (190 * math.sin((z + 700) / 150) + 60)) < 46
            fill(w, q, nn, X, (49, 14, 49), W.BLUE if path else HILL, "a hill", 446, 1130)
            if not path and (i * 7 + j * 5) % 6 == 0:
                for e in range(-1, 2):
                    fill(w, q + nn * 26 + X * 13 * e, Z, nn + X * 0.4 * e, (9, 10, 34), HILL, "a hill", 446, 1130)
    s0 = P(-260, top(-260, -700), -700)                                      # there is a boy sitting on a stone
    for m in range(3):
        for q in W.fibonacci(26):
            if q[1] > -0.2:
                fill(w, s0 + q * P(100, 96, 78), q, W.tangent_pair(q)[0], (40, 20, 40), W.BLUE, "a stone", 446, 1130)
    f = W.unit(P(0.62, 0, -0.78))
    s = np.cross(UP, f)
    hip = s0 + UP * 118
    for i in range(6):
        r = 62 - 3 * i
        for j in range(10):
            g = math.tau * j / 10
            v = f * math.cos(g) * 0.8 + s * math.sin(g)
            fill(w, hip + UP * (34 * i) + v * r, v, UP, (math.tau * r / 10 * 0.9, 13, 32), W.BLUE if i == 0 else BOY, "a boy", 446, 1130)
    hd = hip + UP * 276
    for q in W.fibonacci(54):
        fill(w, hd + q * 66, q, W.tangent_pair(q)[0], (28, 12, 28), BOY if q[1] > 0.35 or q @ f < -0.25 else W.BLUE, "a boy", 446, 1130)
    for i in range(16):
        g = math.tau * i / 16
        v = f * math.cos(g) + s * math.sin(g)
        fill(w, hd + UP * 38 + v * 86, UP, v, (30, 11, 42), BOY, "a boy", 446, 1130)
    for e in (-1, 1):
        tube(w, [hip + s * 34 * e + UP * 6, hip + s * 44 * e + f * 128 + UP * 14, hip + s * 48 * e + f * 146 - UP * 108], [30, 28, 24], BOY, "a boy", 7, 34, lambda u, g: W.BLUE if u > 1.5 else BOY)
        fill(w, hip + s * 48 * e + f * 170 - UP * 128, UP, f, (44, 26, 88), BOY, "a boy", 446, 1130)
    tube(w, [hip + s * 62 + UP * 180, hip + s * 118 + UP * 130, hip + s * 100 + UP * 236], [20, 19, 17], BOY, "a boy", 6, 32, None)      # one hand is at his ear
    fill(w, hip + s * 92 + UP * 270, s, UP, (40, 14, 46), W.BLUE, "a boy", 446, 1130)
    tube(w, [hip - s * 62 + UP * 180, hip - s * 110 + UP * 110, hip - s * 92 + UP * 60 + f * 60], [20, 19, 17], BOY, "a boy", 6, 32, None)
    a0, a1 = hip - s * 92 + UP * 60 + f * 74, hip - s * 250 + UP * 430 - f * 80          # and he has got a stick with a hanky on it
    for i in range(10):
        fill(w, a0 + (a1 - a0) * (i + 0.5) / 10, f, a1 - a0, (16, 16, np.linalg.norm(a1 - a0) / 10 * 0.92), W.BLUE, "a stick with a hanky on it", 446, 1130)
    for q in W.fibonacci(48):
        fill(w, a1 - UP * 50 + q * P(76, 64, 76), q, W.tangent_pair(q)[0], (33, 12, 33), BELL if int((q[0] + 1) * 4 + int((q[1] + 1) * 4)) % 3 == 0 else BOY, "a stick with a hanky on it", 446, 1130)
    for e in (-1, 1):
        for i in range(3):
            fill(w, a1 + UP * (24 + 20 * i) + s * e * (18 + 22 * i), f, UP + s * e, (24 + 6 * i, 12, 30), BOY, "a stick with a hanky on it", 446, 1130)
    c = P(190, top(190, -790) + 6, -790)                                     # and there is a cat, and she is looking over her shoulder
    cf = W.unit(P(0.35, 0, -0.93))
    cs = np.cross(UP, cf)
    for m in range(8):
        r = (92, 98, 94, 84, 72, 62, 54, 46)[m]
        n = round(math.tau * r / 38)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            v = cf * math.cos(g) + cs * math.sin(g)
            fill(w, c + UP * (18 + 30 * m) + v * r + cf * 3 * m, v, UP, (math.tau * r / n * 0.92, 13, 28), W.BLUE if m < 6 and v @ cf > 0.8 else BELL, "a cat", 446, 1130)
    ch = c + UP * 306 + cf * 26
    look = W.unit(P(-0.75, 0.05, -0.66))
    ls = np.cross(UP, look)
    for q in W.fibonacci(56):
        fill(w, ch + q * 66, q, W.tangent_pair(q)[0], (28, 12, 28), BELL, "a cat", 446, 1130)
    for e in (-1, 1):
        for i in range(3):
            fill(w, ch + UP * (68 + 21 * i) + ls * e * 38, look, UP, (44 - 15 * i, 14, 20), BELL if i else W.BLUE, "a cat", 446, 1130)
        fill(w, ch + look * 74 + ls * 26 * e + UP * 12, look, UP, (22, 14, 30), BOY, "a cat", 446, 1130)
        for i in range(-1, 2):
            fill(w, ch + look * 78 + ls * e * 62 + UP * (-16 + 12 * i), look, ls * e + UP * 0.25 * i, (6, 8, 60), W.BLUE, "a cat", 446, 1130)
        for i in range(4):
            fill(w, c + cf * 98 + cs * 32 * e + UP * (12 + 27 * i), cf, UP, (28, 24, 25), W.BLUE if i == 0 else BELL, "a cat", 446, 1130)
    fill(w, ch + look * 78 - UP * 12, look, UP, (16, 14, 13), W.BLUE, "a cat", 446, 1130)
    tube(w, [c + cs * 90 + UP * 14, c + cs * 180 + UP * 18 + cf * 30, c + cs * 220 + UP * 90, c + cs * 180 + UP * 150], [20, 19, 17, 15], BELL, "a cat", 7, 28, lambda u, g: W.BLUE if u > 2.6 else BELL)
    r3 = np.random.default_rng(3)                                            # and it is all down there in the smoke
    for i in range(-9, 10):
        for j in range(0, 9):
            x, z = 104 * i, 120 + 104 * j
            if x * x + z * z > 960 ** 2:
                continue
            hh = 1 + int(r3.integers(0, 3))
            for m in range(hh):
                for (dx, dz, nn) in ((36, 0, X), (-36, 0, -X), (0, -36, -Z), (0, 36, Z)):
                    fill(w, P(x + dx, -720 + 50 * m, z + dz), nn, UP, (66 if nn[0] else 66, 12, 46), HILL if (i + j) % 3 else W.BLUE, "London", 446, 1130)
            for e in (-1, 1):
                fill(w, P(x + 22 * e, -720 + 50 * hh - 4, z), UP + X * e * 0.9, Z, (56, 12, 80), BOY, "London", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a cat", "a boy", "a stick with a hanky on it", "a stone", "some bells", "London", "a hill")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 100, -1168], [0, -40, 0], 124),
    "boy": eye([-60, -180, -1160], [-160, -260, -700], 92),
    "bells": eye([1000, 260, -420], [0, 120, 100], 108),
    "above": eye([-240, 1060, -400], [0, -120, 0], 108),
}
PARTS = {"nucleus": "Bestseat", "membrane": "Catasleep", "cytoplasm": ("Catflap", "even"), "sky": "Rooftops"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Mass", 4), ("Swift", "Space", 4), ("Lantern", "Charge", 3))]
HIVES = []
