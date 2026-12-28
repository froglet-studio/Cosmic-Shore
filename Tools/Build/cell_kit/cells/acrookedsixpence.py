"""It is a man and he is bent and so is everything that he has got.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "acrookedsixpence"
SEED = 3055
NAME = "He Thinks That It Is Us"
DESCRIPTION = "There is a man, and he is crooked. And he has walked a mile, and that was crooked, and he found a sixpence, and somebody had sat on it. And there is a stile, and it goes one way and then it goes the other. And he has got a cat. And she has got a mouse, and the tail on it is like the stairs. And they all live together in a little house. And it leans over. The windows lean and the door leans and the smoke does not know which way it is meant to be going. And you would think that it was sad. And it is not sad at all, they are having toast. And there is a real one! There is a street of them, near my nan, and they are all falling over on to each other. It is because it was new wood. They were in a hurry, and they did not let it get dry, and so it got dry when it was already a house. And one side of it had lead on, and the sun was on the other. And it pulled. It twisted itself round, like when you wring out a flannel, and it stopped there. That was seven hundred years ago. And you go in, and you walk downhill to the fireplace. And after a bit you can not tell. And then you come out, and it is the street that is wrong. And he waved, and I had to put my head on one side."
SUBJECT = "there was a crooked man, crooked house leaning, Lavenham timber frames warped by green oak, crooked cat and mouse"
ORIGIN = {
    "maker": "some new wood, and somebody in a hurry",
    "today": "they are having toast",
    "needs": "nobody to say anything about it",
}
WOOD, THEM, HOUSE = W.TEAMS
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
    def bend(q):                                                             # it twisted itself round, like when you wring out a flannel
        v = (q[1] + 820) / 820
        a = 0.20 * (v - 1)
        x, z = q[0] * math.cos(a) - q[2] * math.sin(a), q[0] * math.sin(a) + q[2] * math.cos(a)
        return P(x + 105 * (v - 1) + 48 * math.sin(2.6 * v), q[1] + 0.07 * q[0] * math.sin(1.7 * v), z)
    def put(q, n, al, size, dom, part):
        b = bend(q)
        e = 4.0
        al = W.unit(al)
        n = W.unit(n)
        c = np.cross(n, al)
        t = W.unit(bend(q + al * e) - b)
        c2 = W.unit(bend(q + c * e) - b)
        fill(w, b, np.cross(t, c2) * (1 if np.cross(t, c2) @ n > 0 else -1), t, size, dom, part, 424, 1172)
    A, B = 560.0, 500.0
    for side in range(4):                                                    # and they all live together in a little house
        n = (P(0, 0, -1), P(1, 0, 0), P(0, 0, 1), P(-1, 0, 0))[side]
        t = np.cross(UP, n)
        wd, dp = (A, B) if side % 2 == 0 else (B, A)
        m = round(2 * wd / 56)
        for j in range(24):
            y = -790 + 56 * j
            for i in range(m):
                x = -wd + (i + 0.5) * 2 * wd / m
                if side == 0 and np.hypot(x, y - 10) < 425:
                    continue
                if side == 0 and 270 < x < 460 and y < -430:
                    continue
                if y > 425:
                    continue
                win = side != 0 and abs((x + 1000) % 330 - 165) < 60 and (j % 8) in (4, 5, 6)
                if win:
                    continue
                put(n * dp + t * x + UP * y, n, UP, (2 * wd / m * 0.93, 16, 52), HOUSE, "a little house")
        for i in range(5):                                                   # and one side of it had lead on, and the sun was on the other
            x = -wd + 2 * wd * i / 4
            for j in range(26):
                y = -800 + 52 * j
                if y > 425 or side == 0 and np.hypot(x, y - 10) < 425:
                    continue
                put(n * (dp + 27) + t * x + UP * y, n, UP, (46, 32, 49), WOOD, "new wood")
        for y in (-800, -330, 60, 425):
            for i in range(m):
                x = -wd + (i + 0.5) * 2 * wd / m
                if side == 0 and np.hypot(x, y - 10) < 425:
                    continue
                put(n * (dp + 27) + t * x + UP * y, n, t, (46, 34, 2 * wd / m * 0.93), W.BLUE if y == 425 else WOOD, "new wood")
        for i in range(4):
            for j in range(9):
                u = (j + 0.5) / 9
                x = -wd + 2 * wd * (i + (u if i % 2 else 1 - u)) / 4
                y = 60 + 365 * u
                if side == 0 and np.hypot(x, y - 10) < 425:
                    continue
                put(n * (dp + 27) + t * x + UP * y, n, UP + t * 0.75 * (1 if i % 2 else -1), (38, 30, 48), WOOD, "new wood")
    for e in (-1, 1):                                                        # it leans over
        for j in range(12):
            u = (j + 0.5) / 12
            for i in range(23):
                z = -600 + 54.5 * i
                q = P(e * (20 + 640 * u), 445 + 330 * (1 - u), z)
                put(q, P(0.46 * e, 0.89, 0), Z, (62, 16, 51), W.BLUE if i in (0, 22) or (i * 5 + j * 3) % 9 == 0 else THEM, "the roof")
    for e in (-1, 1):                                                        # and the windows lean
        for j in range(6):
            y = 475 + 48 * j
            hw = 610 * (775 - y) / 330 - 40
            m = max(1, round(2 * hw / 56))
            for i in range(m):
                x = -hw + (i + 0.5) * 2 * hw / m
                if abs(x) < 60 and 1 <= j <= 2:
                    continue
                put(P(x, y, e * B), Z * e, UP, (2 * hw / m * 0.93, 16, 45), WOOD if i in (0, m - 1) or abs(x) < 95 and j <= 3 else HOUSE, "a little house")
    for j in range(9):                                                       # and the smoke does not know which way it is meant to be going
        for i in range(8):
            g = math.tau * i / 8
            put(P(330 + 56 * math.cos(g), 600 + 46 * j, 56 * math.sin(g)), P(math.cos(g), 0, math.sin(g)), UP, (40, 18, 42), W.BLUE if j == 8 else HOUSE, "the chimney")
    for i in range(8):                                                       # and the door leans
        for j in range(4):
            put(P(-294 - 0 + 0, -770 + 48 * i, -B - 30) + X * (660 + 46 * j - 0) - X * 0, Z * -1, UP, (43, 20, 45), THEM if j not in (0, 3) and i < 7 else W.BLUE, "the door")
    sx = lambda k: 150 * math.sin(k * 0.9)
    for k in range(17):                                                      # and he has walked a mile, and that was crooked
        z = -560 - 0 * k
        q = P(-760 + 92 * k, -868, -640 + 90 * (1 if (k // 2) % 2 else -1))
        for e in (-1, 1):
            fill(w, q + Z * 30 * e, UP, X + Z * 0.7 * (-1) ** (k // 2), (56, 18, 84), W.BLUE, "a crooked mile", 424, 1172)
    c = P(-520, -800, -600)                                                  # there is a man, and he is crooked
    u = W.unit(P(0.32, 1, -0.05))
    man(w, c, u, W.unit(P(0.6, 0, -0.8)), THEM, 1.9, ((0.7, 0.4), (0.5, 0.1)), 0.4, hat=True, part="he is crooked")
    for i in range(11):
        fill(w, c + P(170 + 22 * math.sin(i * 1.5), 14 + 30 * i, -70), Z, UP + X * 0.9 * math.cos(i * 1.5), (17, 17, 30), W.BLUE, "his stick", 424, 1172)
    beast(w, P(190, -858, -700), W.unit(P(-0.24, 1, 0)), X * -1, WOOD, 1.15, legs=54, neck=(10, 40), ears=28, nose=16, tail=((-24, 40), (-4, 74), (-34, 104)), part="a cat")        # and he has got a cat
    mc = P(-70, -850, -760)                                                  # and she has got a mouse, and the tail on it is like the stairs
    for q in W.fibonacci(18):
        fill(w, mc + UP * 26 + q * P(40, 24, 24), q, W.tangent_pair(q)[0], (18, 9, 18), HOUSE, "a mouse", 424, 1172)
    for i in range(8):
        fill(w, mc + P(50 + 20 * (i // 2) + 20 * (i % 2) * 0.5, 22 + 20 * ((i + 1) // 2), 0), Z, X if i % 2 == 0 else UP, (8, 8, 21), W.BLUE, "a mouse", 424, 1172)
    for i in range(-15, 16):
        for j in range(-15, 16):
            X0, Z0 = 56 * i, 56 * j
            if math.hypot(X0, Z0) > 720:
                continue
            fill(w, P(X0, -890 + 0.05 * X0, Z0), P(-0.05, 1, 0), X, (53, 10, 53), THEM if (i * 3 + j * 5) % 7 else W.BLUE, "the street", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he is crooked", "limb", "his stick", "a cat", "a mouse", "the door", "new wood", "a little house", "the chimney", "the roof", "a crooked mile", "the street")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 40, -1168], [0, 0, 0], 124),
    "him": eye([-240, -620, -1080], [-240, -640, -300], 100),
    "side": eye([-1090, 220, -260], [0, 0, 0], 108),
    "roof": eye([460, 1000, -360], [0, 200, 0], 106),
}
PARTS = {"nucleus": "Fortuneteller", "membrane": "Knitting", "cytoplasm": ("Button", "even"), "sky": "Hamlet"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Corgi", "Time", 4), ("WeaverBird", "Mass", 4), ("Musca", "Space", 4), ("Greyhound", "Charge", 4), ("Tapirus", "Space", 2))]
HIVES = []
