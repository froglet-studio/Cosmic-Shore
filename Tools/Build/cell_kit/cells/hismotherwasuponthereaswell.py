"""It is a tile and an old lady has thrown it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hismotherwasuponthereaswell"
SEED = 3484
NAME = "He Had Beaten Everybody and Then He Was Rude to Her Boy"
DESCRIPTION = "He was the best general that there was, everybody said so. And he had got elephants. And he had a fight with the Romans, and he won, but nearly all of his men got killed. And somebody said well done. And he said, if I do that again I will have to go home on my own. And he did do it again. And he had a big toe that could make you better. And he went off and he had some more wars, he could not stop. And he got to this town, and it was the middle of the night, and somebody had left the gate open for him. But the elephant did not fit. So they had to take the tower off its back, and then they had to put it on again. And everybody woke up. And the streets were ever so narrow. And another elephant lay down in the gate. And one was looking for its rider, and it would not go until it had found him. And nobody could go forwards and nobody could go back. And a boy gave him a poke with a spear, and it did not even hurt. And he turned round to get him. And all of the ladies were up on the roofs, watching. And one of them was his mum. And she got hold of a tile, and she used both hands."
SUBJECT = "The death of Pyrrhus of Epirus in the streets of Argos, 272 BC, struck by a roof tile thrown by an old woman, the mother of the soldier he was fighting: Plutarch, war elephants, Pyrrhic victory, Nicon the elephant."
ORIGIN = {
    "maker": "her boy, and he had only given him a poke",
    "today": "she has just let go of it with both hands",
    "needs": "him to look up",
}
ELEPHANT, HOUSES, LADY = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for g in (-1, 1):                                                         # the streets were ever so narrow
        for h in range(16):
            for z in range(-5, 7):
                p = P(g * (560 + 8 * math.sin(h)), -720 + 78 * h, 84 * z); 
                if not 460 < np.linalg.norm(p) < 1090: continue
                wn = h in (6, 7, 11, 12) and z % 3 == 0; fill(w, p + (P(26 * g, 0, 0) if wn else P(0, 0, 0)), P(g, 0, 0), Z, (72, 18, 78), LADY if wn else W.BLUE if h % 8 == 0 or (z * 3 + h * 5) % 19 == 0 else HOUSES, "the streets were ever so narrow", 446, 1130)
        for z in range(-4, 6):
            for v in range(4): p = P(g * (520 + 84 * v - 60), 560 + 44 * (3 - abs(v - 1)) + 0 * z, 84 * z); fill(w, p, P((v - 1) * 0.5 * g, 1, 0), Z, (80, 16, 78), W.BLUE if (z + v) % 4 == 0 else ELEPHANT if (z + v) % 2 else HOUSES, "all of the ladies were up on the roofs", 446, 1130) if 460 < np.linalg.norm(p) < 1080 else None
    for i in range(27): a = math.pi * i / 26; [fill(w, P(math.cos(a) * (478 + 62 * v), 40 + math.sin(a) * (470 + 62 * v), 330 - 0 * v), P(0, 0, -1), P(-math.sin(a), math.cos(a), 0), (58, 44, 60), W.BLUE if (i + v) % 3 == 0 else HOUSES, "somebody had left the gate open", 446, 1130) for v in (0, 1)]
    E = P(0, -650, 60)                                                        # another elephant lay down in the gate
    rows(E, (330, 215, 420), 66, 15, "another elephant lay down in the gate", lambda q, m, i: W.BLUE if (m * 3 + i * 5) % 17 == 0 else LADY if q[1] > 0.55 and abs(q[2]) < 0.45 else ELEPHANT, lambda q: np.linalg.norm(E + q * np.array([330, 215, 420])) > 460); eh = P(0, -640, -430); ball(eh, (140, 150, 130), ELEPHANT, "another elephant lay down in the gate", 46, 15, lambda q: W.BLUE if q[1] > 0.8 else ELEPHANT)
    for g in (-1, 1): [fill(w, eh + P(g * (150 + 64 * x), 46 - 64 * y - 10 * x * x, 40 + 26 * x), P(-0.35 * g, 0, -1), UP, (60, 13, 60), W.BLUE if x == 3 or y == -1 else ELEPHANT, "another elephant lay down in the gate", 446, 1130) for x in range(4) for y in range(-1, 3) if not (x == 3 and y != 0 and y != 1)]; ball(eh + P(64 * g, 34, -120), 21, W.BLUE, "another elephant lay down in the gate", 13, 13); tube(w, [eh + P(76 * g, -60, -110), eh + P(110 * g, -110, -210), eh + P(90 * g, -60, -290)], [24, 20, 8], W.BLUE, "another elephant lay down in the gate", 7, 40)
    tube(w, [eh + P(0, -20, -130), eh + P(0, -110, -200), eh + P(20, -200, -260), eh + P(90, -240, -300), eh + P(170, -190, -310), eh + P(200, -110, -300)], [58, 48, 40, 34, 28, 22], ELEPHANT, "another elephant lay down in the gate", 10, 40, lambda t, k: W.BLUE if int(t * 14) % 4 == 0 and k % 2 else ELEPHANT)
    ld = P(-360, 620, -330); man(w, ld, UP, W.unit(P(0.6, -0.1, -0.7)), LADY, 1.5, ((1.0, 2.3), (1.0, 2.3)), 0.2, part="she used both hands"); [fill(w, ld + P(math.cos(q) * (56 + 18 * m), 130 - 40 * m, math.sin(q) * (56 + 18 * m)), P(math.cos(q), 0.4, math.sin(q)), UP, (44, 12, 46), W.BLUE if (i + m) % 3 == 0 else LADY, "she used both hands", 446, 1130) for m in range(3) for i, q in enumerate([math.tau * z / 9 for z in range(9)])]
    tl = P(-150, 540, -470); u = W.unit(P(0.8, -0.5, -0.2)); n_ = W.unit(P(0.4, 0.7, -0.6)); s_ = W.unit(np.cross(u, n_)); [fill(w, tl + u * 62 * x + s_ * 62 * y + n_ * 26 * (1 - abs(y)) , n_ + s_ * 0.5 * y, u, (58, 24, 58), W.BLUE if x == 0 and y == 0 else ELEPHANT, "she got hold of a tile", 446, 1130) for x in (-1, 0, 1) for y in (-1, 0, 1) if np.linalg.norm(tl + u * 62 * x + s_ * 62 * y) > 470]; [fill(w, tl + P(-60 - 20 * v, 100 + 50 * m, 20 + 10 * m), P(0, 0, 1), P(-0.3, 1, 0), (10, 9, 44), W.BLUE, "she got hold of a tile", 446, 1130) for v in (-1, 1) for m in range(2)]
    py = P(-330, -800, -590); man(w, py, UP, W.unit(P(0.8, 0, -0.5)), HOUSES, 2.0, ((1.2, 1.7), (1.4, 1.1)), 0.5, hat=W.BLUE, part="he had beaten everybody"); ph = py + UP * 380; [tube(w, [ph + P(0, 40, 0) + W.unit(P(0.5, 0, 0.8)) * 40 * g, ph + P(0, 100, 0) + W.unit(P(0.5, 0, 0.8)) * 76 * g, ph + P(0, 160, 0) + W.unit(P(0.5, 0, 0.8)) * 60 * g], [18, 14, 6], ELEPHANT, "he had beaten everybody", 6, 34) for g in (-1, 1)]; rod(py + P(110, 190, -90), py + P(260, 330, -170), 17, W.BLUE, "he had beaten everybody")
    by = P(330, -830, -590); man(w, by, UP, W.unit(P(-0.9, 0, -0.2)), LADY, 1.7, ((1.5, 1.2), (0.8, 1.0)), 0.6, part="a boy gave him a poke with a spear"); rod(by + P(-90, 200, -30), by + P(-420, 250, -60), 15, W.BLUE, "a boy gave him a poke with a spear", 48, 3)
    for n, (x, z) in enumerate(((480, 60), (560, -230), (-560, 100), (520, 330), (-520, 380), (-600, -160))): p = P(x, 690, z); man(w, p, UP, W.unit(P(-x, 0, -160)), LADY if n % 2 else HOUSES, 1.05, ((0.9, 2.0), (0.9, 1.6)), 0.2, hat=W.BLUE, part="all of the ladies were up on the roofs") if np.linalg.norm(p) < 960 else None
    for x in range(-12, 13): [fill(w, P(x * 88, -945, z * 88), UP, X, (83, 11, 83), W.BLUE if (x + z * 2) % 5 == 0 else HOUSES if (x + z) % 2 else LADY, "nobody could go forwards and nobody could go back", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -945, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she used both hands", "she got hold of a tile", "he had beaten everybody", "another elephant lay down in the gate", "a boy gave him a poke with a spear", "all of the ladies were up on the roofs")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "street": eye([0, 20, -1900], [0, -20, 0], 70),
    "roof": eye([420, 900, -1360], [-80, 340, 0], 74),
    "elephant": eye([300, -520, -1560], [0, -480, 0], 64),
}
PARTS = {"nucleus": "Elephants", "membrane": "Rooftops", "cytoplasm": ("Brick", "even"), "sky": "Lanternroom"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Time", 4), ("Gallus", "Space", 4), ("Squirrel", "Mass", 3), ("WeaverBird", "Charge", 4), ("Wasp", "Space", 4))]
HIVES = []
