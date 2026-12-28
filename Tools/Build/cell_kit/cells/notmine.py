"""It is one footprint.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "notmine"
SEED = 3100
NAME = "It Has Got All of the Toes"
DESCRIPTION = "He had been there for fifteen years. He had got a goat, and an umbrella, and a parrot that could say his name. And he had got a post, and he cut a line in it every day, so that he would not lose Sunday. And he was going to his boat, and he looked down. And there was a foot. It was just in the sand, in the middle, and there was only one. And he looked for the next one. And he put his own foot next to it, and it was too big. And he had wanted somebody to come every single day. And he ran home, and he did not come out for three days. And I said, why was he not pleased? And my sister said, because it was not somebody. It was a foot. And how is there only one! She says that it is a mistake, and a lot of clever people have written to the newspaper. There might have been a wave. And there was a real one, he was called something else, and he was on an island for four years with some cats. And when he got home he could not do it. He dug a cave in his dad's garden and he sat in there. And there is a footprint in some mud and it is three and a half million years old. There are two of them walking. And there is a little one, and it has put its feet in the big one's feet."
SUBJECT = "Robinson Crusoe finding the footprint, Alexander Selkirk, goatskin umbrella, tally post, Laetoli footprints"
ORIGIN = {
    "maker": "not him, his is smaller",
    "today": "he has just stopped",
    "needs": "the next one",
}
SAND, HIM, PALM = W.TEAMS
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
    n = W.unit(P(0, 0.62, -0.78))                                            # it was just in the sand, in the middle
    a = X
    b = np.cross(n, a)
    if b[1] < 0:
        b = -b
    foot = lambda x, y: inside(-x / 1.18, (-y - 40) / 1.18)                                  # the toes are on this side
    S = 640
    toes = [(-265, 510, 104), (-85, 640, 72), (62, 632, 64), (188, 566, 58), (292, 472, 52)]
    def inside(x, y):
        for (tx, ty, tr) in toes:
            if (x - tx) ** 2 + (y - ty) ** 2 < tr ** 2:
                return True
        v = (y + 640) / 980
        if not 0 <= v <= 1:
            return False
        mid = 60 * math.sin(math.pi * v) + (-10 if v > 0.6 else 0)
        half = 205 * math.sqrt(max(0, 1 - ((v - 0.20) / 0.24) ** 2)) if v < 0.20 else (205 - 62 * math.sin(math.pi * min(1, (v - 0.20) / 0.45)) + 95 * max(0, (v - 0.45) / 0.55))
        if v > 0.86:
            half *= math.sqrt(max(0, 1 - ((v - 0.86) / 0.17) ** 2))
        return abs(x - mid) < half
    G = 51
    for (tx, ty, tr) in toes:                                                # and it has got all of them
        q0 = -n * (S - 30) - a * tx * 1.18 - b * (ty * 1.18 + 40)
        R = tr * 1.05
        for m in range(max(1, round(R / 42)) + 1):
            rr = R * m / max(1, round(R / 42))
            k = max(1, round(math.tau * rr / 46))
            for i in range(k):
                v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
                edge = m == max(1, round(R / 42))
                fill(w, q0 + v * rr + n * (24 if edge else 0), n, np.cross(n, v), (38, 16, max(40, math.tau * rr / k * 0.9)), PALM if edge else HIM, "its toes", 446, 1130)
    toe = lambda x, y: any((-x / 1.18 - tx) ** 2 + ((-y - 40) / 1.18 - ty) ** 2 < (tr + 34) ** 2 for (tx, ty, tr) in toes)
    for i in range(-20, 21):
        for j in range(-20, 21):
            x, y = G * i, G * j
            if toe(x, y):
                continue
            if x * x + y * y > 930 ** 2:
                continue
            f = foot(x, y)
            near = f != foot(x + G, y) or f != foot(x - G, y) or f != foot(x, y + G) or f != foot(x, y - G)
            q = -n * (S if f else S - 92) + a * x + b * y + n * (0 if f else 9 * math.sin(x / 70 + y / 110))
            r = np.linalg.norm(q)
            if r > 1110 or r < 460:
                continue
            fill(w, q, n, a, (47, 14 if f else 13, 47), HIM if f else (W.BLUE if (i + 2 * j) % 5 == 0 else SAND), "the bottom of it" if f else "the sand", 446, 1130)
            if near and f and y > -330:
                for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if not foot(x + G * dx, y + G * dy):
                        d = a * dx + b * dy
                        fill(w, q + d * (G * 0.62) + n * 60, d, n, (44, 9, 60), PALM, "one footprint", 446, 1130)
    U = W.unit(UP)
    def on(x, y):
        return -n * (S - 104) + a * x + b * y
    c = on(-640, 90)                                                         # and he looked down
    f = W.unit(P(0.95, 0, -0.15))
    man(w, c, UP, f, HIM, 2.0, ((0.55, 0.05), (0.9, 0.95)), 0.4, part="him")
    s = np.cross(UP, f)
    hd = c + UP * 2.0 * 184
    for m in range(7):                                                       # he had got a hat made of goat
        r = 74 - 10 * m
        k = max(5, round(math.tau * r / 26))
        for i in range(k):
            g = math.tau * i / k
            v = f * math.cos(g) + s * math.sin(g)
            fill(w, hd + UP * (36 + 24 * m) + v * r, v + UP * 0.3, UP - v * 0.3 + 0.3 * s * math.sin(i * 2), (math.tau * r / k * 0.8, 12, 34), W.BLUE if m == 0 else PALM, "him", 446, 1130)
    for i in range(-2, 3):
        for m in range(4 - abs(i)):
            fill(w, hd + f * (58 - 3 * abs(i)) + s * 17 * i - UP * (30 + 22 * m), f, UP, (15, 11, 24), HIM, "him", 446, 1130)
    pu = c + s * 90 + f * 60 + UP * 220                                      # and an umbrella
    for i in range(8):
        fill(w, pu + UP * 40 * i, f, UP, (13, 13, 37), W.BLUE, "an umbrella", 446, 1130)
    for m in range(4):
        e = 0.16 + 0.36 * m
        for i in range(12):
            g = math.tau * i / 12
            v = f * math.cos(g) + s * math.sin(g)
            q = pu + UP * (175 + 165 * math.cos(e)) + v * 190 * math.sin(e)
            fill(w, q, v * math.sin(e) + UP * math.cos(e), v * math.cos(e) - UP * math.sin(e), (math.tau * 190 * math.sin(e) / 12 * 0.9, 11, 62), PALM if i % 2 else W.BLUE, "an umbrella", 446, 1130)
    pr = hd + s * -70 - UP * 30                                              # and a parrot that could say his name
    for q in W.fibonacci(30):
        fill(w, pr + q * P(26, 50, 26), q, UP + X * 0.01, (18, 10, 22), SAND if q[1] < 0.3 else PALM, "a parrot", 446, 1130)
    for i in range(3):
        fill(w, pr - UP * (56 + 24 * i) - f * 8 * i, f, UP, (20, 10, 23), SAND, "a parrot", 446, 1130)
    fill(w, pr + UP * 38 + f * 34, UP, f, (16, 16, 26), W.BLUE, "a parrot", 446, 1130)
    c = on(700, -250)                                                        # he had got a goat
    beast(w, c, UP, W.unit(P(-0.75, 0, -0.6)), W.BLUE, 1.35, legs=52, neck=(34, 56), ears=22, nose=26, tail=((-10, 16), (-16, 36)), horns=PALM, trim=HIM, part="a goat")
    c = on(610, 260)                                                         # and he cut a line in it every day
    for i in range(12):
        fill(w, c + UP * (20 + 42 * i), Z, UP, (58, 50, 39), PALM, "a post", 446, 1130)
        for h in range(2):
            fill(w, c + UP * (12 + 42 * i + 20 * h) - Z * 34, Z, X, (9, 12, 46 if (i * 2 + h) % 7 == 6 else 30), W.BLUE, "a post", 446, 1130)
    for i in range(-3, 4):
        fill(w, c + UP * 440 + X * 44 * i, Z, X, (54, 40, 41), PALM, "a post", 446, 1130)
    for k, (x, y, H, ln) in enumerate(((-420, 640, 9, 0.5), (330, 740, 11, -0.35), (-800, -330, 8, 0.3))):        # some trees
        c = on(x, y)
        t = c
        for i in range(H):
            t = c + UP * 46 * i + X * ln * 3.2 * i * i
            if np.linalg.norm(t) > 1040:
                break
            fill(w, t, Z, UP + X * ln * 0.14 * i, (44 - 2 * i, 44 - 2 * i, 42), W.BLUE if i % 3 == 0 else PALM, "some trees", 446, 1130)
        for i in range(8):
            g = math.tau * i / 8
            v = P(math.cos(g), 0, math.sin(g))
            for m in range(5):
                q = t + v * (34 + 48 * m) + UP * (30 + 16 * m - 11 * m * m)
                fill(w, q, UP + v * 0.2 * m, v - UP * (0.42 * m - 0.3), (52 - 9 * m, 10, 46), SAND if m < 4 else W.BLUE, "some trees", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a parrot", "him", "limb", "an umbrella", "beast", "a goat", "a post", "some trees", "its toes", "one footprint", "the bottom of it", "the sand")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 200, -1150], [0, -40, 0], 124),
    "him": eye([-560, 60, -1000], [-560, -80, -380], 90),
    "above": eye([0, 900, -720], [0, -120, 100], 104),
    "goat": eye([980, -160, -560], [400, -300, -60], 98),
}
PARTS = {"nucleus": "Wheresthelastone", "membrane": "Hands", "cytoplasm": ("Whelk", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crab", "Mass", 4), ("Swift", "Space", 4), ("Hare", "Time", 2))]
HIVES = []
