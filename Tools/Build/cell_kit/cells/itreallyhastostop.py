"""It is a train and it is coming and it has not seen them.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itreallyhastostop"
SEED = 3169
NAME = "They Had Only Got What They Had Got On"
DESCRIPTION = "The bank came down. It just walked, it came down with all of the trees still standing up on it, and it was right across the line. And they were sitting on the fence and they saw it. And the eleven twenty-nine was coming. And the big one said, we have got to stop it, what have we got that is red? And they had got petticoats, two of them, flannel ones, because it was hot and they had been saying how hot they were. And they tore them up. And she said, oh do not tear them, and then she did it as well. And they made six flags. And they stood on the actual line, and it came round the bend and it was not slowing down. And her brother said, get off, it is no good. And she would not get off. She waved and waved. And it was all black and it was enormous, and she was shouting stop, and nobody can hear you if you are a girl and it is a train. And it stopped. It was about as far as from here to that chair. And then she could not stop waving. They had to hold her arms. I did it in assembly, and I was the train. And Priya was her, and she really looked at me. And I was only supposed to stop when Miss put her hand up. And I stopped before. I could not help it. Miss said, that was very good, Daniel, what made you stop there? And I said, she did."
SUBJECT = "The Railway Children by E Nesbit, red flannel petticoats waved to stop the train, landslide, steam engine"
ORIGIN = {
    "maker": "a wet spring, and a hill that got up and walked",
    "today": "it is coming round the bend and nobody has seen them yet",
    "needs": "about as far as from here to that chair",
}
ENGINE, FLAG, BANK = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for m in range(9):                                                       # it was all black and it was enormous
        z = -215 + 78 * m
        for i in range(44):
            a = math.tau * (i + 0.5 * (m % 2)) / 44
            v = P(math.cos(a), math.sin(a), 0)
            fill(w, v * 505 + Z * z, v, Z, (math.tau * 505 / 44 * 0.93, 11, 74), W.BLUE if m in (1, 4, 6) or i % 11 == 5 else ENGINE, "it was enormous", 446, 1130)
    for i in range(40):
        a = math.tau * i / 40
        v = P(math.cos(a), math.sin(a), 0)
        fill(w, v * 474 - Z * 262, -Z + v * 0.3, v, (68, 13, 62), W.BLUE if i % 2 else ENGINE, "it was enormous", 446, 1130)
    for e in (-1, 1):                                                        # it has got a door on the front
        fill(w, P(-520, 210 * e, -330), -Z, X, (40, 26, 150), W.BLUE, "it was enormous", 446, 1130)
    for i in range(-8, 9):
        for j in range(2):
            fill(w, P(78 * i, -500 - 66 * j, -330), -Z, UP, (72, 40, 60), (W.BLUE if i % 4 == 0 else FLAG) if j == 0 else ENGINE, "it was enormous", 446, 1130)
    for e in (-1, 1):
        for m in range(3):
            for i in range(12):
                a = math.tau * i / 12
                v = P(math.cos(a), math.sin(a), 0)
                fill(w, P(e * 430, -534, -390 - 52 * m) + v * (44 if m < 2 else 78), v, Z, (math.tau * (44 if m < 2 else 78) / 12 * 0.9, 16, 48), ENGINE if m < 2 else W.BLUE, "it was enormous", 446, 1130)
        for i in range(9):
            g = i * W.GOLDEN; r = 72 * math.sqrt((i + 0.5) / 9)
            fill(w, P(e * 430 + r * math.cos(g), -534 + r * math.sin(g), -536), -Z, X, (42, 18, 42), FLAG, "it was enormous", 446, 1130)
        for i in range(16):                                                  # lamps
            a = math.tau * i / 16
            fill(w, P(e * 610 + 52 * math.cos(a), -388 + 52 * math.sin(a), -370), P(math.cos(a), math.sin(a), 0), Z, (19, 15, 74), W.BLUE if i % 2 else BANK, "it was enormous", 446, 1130)
        for k in range(2):                                                   # and wheels
            for i in range(26):
                a = math.tau * i / 26
                v = P(0, math.cos(a), math.sin(a))
                fill(w, P(e * 520, -700, 40 + 400 * k) + v * 165, v, P(0, -math.sin(a), math.cos(a)), (64, 26, 37), ENGINE if i % 2 else W.BLUE, "it was enormous", 446, 1130)
                if i % 3 == 0:
                    fill(w, P(e * 520, -700, 40 + 400 * k) + v * 86, X, v, (22, 20, 116), W.BLUE, "it was enormous", 446, 1130)
    for m in range(6):                                                       # and a chimney
        r = (112, 92, 84, 84, 96, 128)[m]
        for i in range(16):
            a = math.tau * i / 16
            v = P(math.cos(a), 0, math.sin(a))
            fill(w, P(0, 538 + 46 * m, -60) + v * r, v, UP, (math.tau * r / 16 * 0.92, 22, 43), W.BLUE if m == 5 or (m == 0 and i % 2) else ENGINE, "it was enormous", 446, 1130)
    for k in range(13):
        t = k / 12
        c = P(-60 - 620 * t, 850 - 90 * t + 60 * math.sin(3 * t), 20 + 420 * t)
        if np.linalg.norm(c) < 1040:
            ball(c, 74 + 34 * math.sin(k), W.BLUE, "smoke", 50, 14, None, lambda q: q[1] > -0.2)
    for i in range(13):                                                      # they stood on the actual line
        z = 560 - 118 * i
        y = -884
        fill(w, P(0, y, z), UP, X, (62, 28, 700), BANK if i % 3 else W.BLUE, "the actual line", 446, 1130) if abs(z) < 640 else None
    for e in (-1, 1):
        for i in range(24):
            q = P(e * 250, -850, 590 - 52 * i)
            fill(w, q, UP, Z, (38, 34, 49), W.BLUE if i % 6 == 0 else ENGINE, "the actual line", 446, 1130)
    kids = ((-330, -560, 1.15, FLAG, 1.4), (10, -660, 1.35, FLAG, 1.7), (340, -560, 1.15, BANK, 1.2))
    for n, (x, z, k, dm, up) in enumerate(kids):                             # she waved and waved
        c = P(x, -832, z)
        man(w, c, UP, P(0, 0, 1) if n == 1 else W.unit(P(-0.3 * (n - 1), 0, -1)), dm, k, ((0.4, up), (0.4, up)), 0.25, hat=W.BLUE if n == 2 else None, part="she waved and waved")
        if n < 2:
            for m in range(3):
                r = (44 + 16 * m) * k * 0.8
                for i in range(10):
                    a = math.tau * i / 10
                    v = P(math.cos(a), 0, math.sin(a))
                    fill(w, c + UP * k * (98 - 22 * m) + v * r, v, UP, (math.tau * r / 10 * 0.9, 13, 22 * k), W.BLUE if m == 2 else dm, "she waved and waved", 446, 1130)
        for e in (-1, 1):                                                    # what have we got that is red
            h = c + UP * k * (134 + 66 * up * 0.92) + X * e * 46 * k
            rod(h - UP * 40, h + UP * 120, 13, W.BLUE, "what have we got that is red", 36)
            for i in range(4):
                for j in range(3):
                    fill(w, h + X * e * (28 + 40 * i) + UP * (104 - 36 * j - 7 * i) + Z * 16 * math.sin(i * 1.5 + n), Z + X * 0.4 * math.cos(i * 1.5 + n), UP, (37, 20, 33), FLAG, "what have we got that is red", 446, 1130)
    for i in range(150):                                                     # the bank came down
        g = i * W.GOLDEN; t = (i * 0.7549) % 1
        r = 60 + 330 * math.sqrt(t)
        q = P(-720 + r * math.cos(g), -850 + 420 * (1 - r / 400) ** 1.2 + 40 * math.sin(i), -230 + 1.25 * r * math.sin(g))
        if 470 < np.linalg.norm(q) < 1085 and q[0] < -330:
            v = W.unit(P(math.cos(g) * 0.7, 1, math.sin(g) * 0.7) + 0.3 * P(math.sin(3 * i), 0, math.cos(5 * i)))
            fill(w, q, v, W.tangent_pair(v)[0], (74, 40, 80), W.BLUE if i % 9 == 0 else BANK, "the bank came down", 446, 1130)
    def tree(c, lean, H, k):                                                 # with all of the trees still standing up on it
        u = W.unit(UP + P(*lean))
        rod(c, c + u * H, 30, BANK, "the trees were still standing up", 44, 4)
        for m in range(5):
            r = 128 - 25 * m
            n = max(5, round(math.tau * r / 56))
            for i in range(n):
                a = math.tau * (i + 0.5 * (m % 2)) / n
                x, y = W.tangent_pair(u)
                v = x * math.cos(a) + y * math.sin(a)
                q = c + u * (H * 0.42 + 62 * m) + v * r
                if np.linalg.norm(q) < 1090:
                    fill(w, q, v + u * 0.7, u - v * 0.7, (52, 15, 80), W.BLUE if (i + m + k) % 5 == 0 else BANK, "the trees were still standing up", 446, 1130)
    tree(P(-760, -470, -240), (0.25, 0, -0.1), 420, 0); tree(P(-610, -640, -470), (0.42, 0, -0.05), 300, 1)
    tree(P(-800, -480, 120), (0.12, 0, 0), 420, 2); tree(P(-660, -720, -90) + P(-60, 0, 0), (0.30, 0, 0), 330, 3)
    for k in range(8):                                                       # they were sitting on the fence
        q = P(760, -870, -480 + 150 * k)
        if np.linalg.norm(q) < 1090:
            rod(q, q + UP * 250, 34, BANK, "they were sitting on the fence", 48, 5)
            for y in (90, 190):
                for i in range(3):
                    fill(w, q + UP * y + Z * (28 + 48 * i), X, Z, (36, 20, 45), W.BLUE if i == 1 else FLAG, "they were sitting on the fence", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "what have we got that is red", "she waved and waved", "limb", "it was enormous", "the actual line", "the trees were still standing up", "the bank came down", "they were sitting on the fence", "smoke")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "flags": eye([140, -560, -1260], [20, -600, -500], 88),
    "engine": eye([620, -120, -1080], [0, -120, -260], 92),
    "bank": eye([-420, 260, -1140], [-620, -440, -200], 90),
}
PARTS = {"nucleus": "Reels", "membrane": "Steam", "cytoplasm": ("Lantern", "even"), "sky": "Sittinginfront"}
FLORA = [
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "SpiralAloe", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bactrianus", "Mass", 2), ("Basilisk", "Space", 4), ("Cowfish", "Time", 4), ("FanWorm", "Charge", 4), ("Armadillo", "Space", 4))]
HIVES = []
