"""There are seven rooms and nobody will go in the last one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nobodygoesinthelastroom"
SEED = 3302
NAME = "It Stops the Band Every Single Hour"
DESCRIPTION = "There was something going round, and you came out in red spots, and then you had half an hour. And the prince said, well, I am not having that. So he asked a thousand friends to his castle, only the jolly ones, and when they were all in he got some men to weld the door shut. And they had wine and clowns and a band. And after about six months he did a fancy dress party. And there were seven rooms, and they were not in a line, they went round corners, so you could only see one at a time. And there was a blue one, and a purple one, and a green one, and an orange one, and a white one, and a violet one. And the last one was all black and its window was red. And nobody wanted to go in that one. And there was a big black clock in there. And every hour it went bong, and the band stopped, and everybody stopped, and they all looked at their feet. And then they laughed and said that they would not do that next time. And then it was midnight, so it did it twelve times. And there was somebody there that nobody had asked. And he had come as the spots. And the prince ran after him through all of the rooms with a knife. And they pulled his mask off. And there was nobody in it."
SUBJECT = "The Masque of the Red Death by Edgar Allan Poe: Prince Prospero's masked ball in seven coloured rooms, the ebony clock that stops the orchestra, the uninvited guest with nothing under the mask"
ORIGIN = {
    "maker": "nobody, he just turned up",
    "today": "there is nobody in it",
    "needs": "a mirror",
}
GUEST, ROOM, DANCE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for r in range(5):                                                        # he had come as the spots
        R = 468 + 62 * r; k = 23 + 3 * r
        for i in range(k):
            a = -0.62 + (math.pi + 1.24) * i / (k - 1); v = P(math.cos(a), math.sin(a), 0); pk = 1 + 0.13 * max(0, math.sin(a)) ** 8 * r / 2
            for z in range(3): p = v * R * pk + Z * (-250 + 62 * r + 128 * z + 40 * z * r / 4); fill(w, p, v - Z * 0.35, P(-math.sin(a), math.cos(a), 0), (120, 22, (math.pi + 1.24) * R * pk / (k - 1) * 0.92), W.BLUE if (i * 2 + r * 3 + z) % 9 == 0 else ROOM if r == 0 else GUEST, "somebody that nobody had asked", 446, 1130) if (r == 0 or z == 2 or r == 4) and 452 < np.linalg.norm(p) < 1100 else None
    for i in range(27):                                                       # and there was nobody in it
        a = math.pi * (0.04 + 0.92 * i / 26) + math.pi; v = P(math.cos(a), 0, math.sin(a))
        for m in range(8):
            y = -330 - 78 * m; R = 420 + 34 * m + 26 * math.sin(i * 1.4) * m / 7; p = v * R + UP * y
            fill(w, p, v + UP * 0.35, UP - v * 0.4, (math.pi * 0.92 * R / 26 * 0.9, 20, 73), W.BLUE if (i * 5 + m * 7) % 13 == 0 else ROOM if m == 7 else GUEST, "he had come as the spots", 446, 1130) if 452 < np.linalg.norm(p) < 1100 else None
    mk0 = P(500, -60, -560); mn = W.unit(P(0.25, 0.05, -1)); mu = W.unit(UP - mn * mn[1] + X * 0.16); ms = np.cross(mu, mn)      # they pulled his mask off
    for i in range(-4, 5):
        for j in range(-6, 7):
            u, v = i * 36, j * 32
            if (u / 156) ** 2 + (v / (206 if v > 0 else 226)) ** 2 > 1 or (abs(abs(u) - 66) < 34 and 4 < v < 66) or (abs(u) < 74 and -128 < v < -88): continue
            fill(w, mk0 + ms * u + mu * v - mn * (0.0024 * u * u + 0.0009 * v * v), mn - ms * u * -0.0046, mu, (33, 18, 29), ROOM if (abs(abs(u) - 108) < 20 and v < 0 and v > -90) else W.BLUE, "they pulled his mask off", 446, 1130)
    tube(w, [P(300, -430, -520), P(560, -420, -560), P(640, -250, -520), P(600, -120, -500)], [92, 74, 50, 38], GUEST, "they pulled his mask off", 10, 46, lambda t, k: W.BLUE if k % 5 == 0 else GUEST)
    ck = P(-700, -40, 60)                                                     # there was a big black clock in there
    for h in range(15): y = -560 + 72 * h; wd = 122 if h < 3 else 84 if h < 10 else 128; [fill(w, ck + P(sx * wd, y, sz * 86), X * sx, UP, (160, 24, 67), W.BLUE if h in (2, 10) else ROOM, "there was a big black clock in there", 446, 1130) for sx in (-1, 1) for sz in (0,)]; [fill(w, ck + P(q * wd * 0.66, y, -104), -Z, UP, (wd * 0.62, 24, 67), W.BLUE if h in (2, 10) else ROOM, "there was a big black clock in there", 446, 1130) for q in (-1, 0, 1) if not (3 <= h < 10 and q == 0)] if h < 10 or h == 14 else None
    fc = ck + P(0, 304, -116)
    for rr, k in ((112, 24), (74, 16)): [fill(w, fc + P(math.cos(q) * rr, math.sin(q) * rr, 0), -Z, P(-math.sin(q), math.cos(q), 0), (36, 24, math.tau * rr / k * 0.86), DANCE if rr > 90 and i % 2 else W.BLUE, "there was a big black clock in there", 446, 1130) for i, q in enumerate([math.tau * j / k for j in range(k)])]
    [fill(w, fc + UP * (22 + 26 * m) - Z * 16 + X * g * 7, -Z, UP, (11, 14, 24), DANCE, "and then it was midnight", 446, 1130) for m in range(3) for g in (-1, 1)]
    [fill(w, ck + P(26 * math.sin(m * 0.2), 130 - 58 * m, -112), -Z, UP, (18, 16, 54), W.BLUE, "every hour it went bong", 446, 1130) for m in range(5)]; disc(ck + P(24, -190, -124), -Z, 48, DANCE, "every hour it went bong", 26, 18)
    for n in range(7):                                                        # there were seven rooms and they went round corners
        a = -math.pi / 2 + (n - 3) * 0.72 + math.pi; cc = P(math.cos(a) * 760, -700, math.sin(a) * 700); f = W.unit(P(-cc[0], 0, -cc[2])); s = np.cross(UP, f); dm = (ROOM, DANCE, ROOM, GUEST, DANCE, ROOM, GUEST)[n]
        for g in (-1, 1): [fill(w, cc + s * g * 178 + UP * (64 * m + 32), f, UP, (74, 58, 60), W.BLUE if m == 4 else dm, "there were seven rooms", 446, 1130) for m in range(6) if 452 < np.linalg.norm(cc + s * g * 178 + UP * (64 * m + 32)) < 1090]
        for i in range(9): q = math.pi * i / 8; p = cc + UP * 384 + s * math.cos(q) * 178 + UP * math.sin(q) * 178; fill(w, p, f, -s * math.sin(q) + UP * math.cos(q), (74, 58, 64), W.BLUE if i == 4 else dm, "there were seven rooms", 446, 1130) if 452 < np.linalg.norm(p) < 1090 else None
    for i in range(170):                                                      # and they all looked at their feet
        a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / 170); p = P(round(math.cos(a) * r / 104) * 104, -930 + 0, round(math.sin(a) * r / 104) * 104); fill(w, p, UP, X, (96, 20, 96), W.BLUE if (round(p[0] / 104) + round(p[2] / 104)) % 2 else DANCE, "and they all looked at their feet", 446, 1130) if np.linalg.norm(p) < 1095 else None
    for n in range(8):                                                        # a thousand friends and only the jolly ones
        a = -math.pi / 2 + (n - 3.5) * 0.30; c = P(math.cos(a) * 760, -900, math.sin(a) * 640); 
        if np.linalg.norm(c) > 1112: c = c * 1112 / np.linalg.norm(c)
        f = W.unit(P(-math.sin(a), 0, math.cos(a))) * (1 if n % 2 else -1); man(w, c, UP, f, DANCE, 1.25, ((2.0, 0.8), (1.6, 0.9)), 0.35, hat=(W.BLUE, ROOM, GUEST)[n % 3], part="only the jolly ones"); [fill(w, c + UP * (135 - 34 * m) + P(math.cos(q), 0, math.sin(q)) * (38 + 24 * m), P(math.cos(q), 0.6, math.sin(q)), UP - P(math.cos(q), 0, math.sin(q)) * 0.6, (34 + 13 * m, 16, 38), W.BLUE if m == 2 else (GUEST, ROOM, DANCE)[n % 3], "only the jolly ones", 446, 1130) for m in range(3) for q in [math.tau * j / 7 for j in range(7)]] if n % 2 else None
    c = P(-330, -800, -640); man(w, c, UP, W.unit(P(0.95, 0, 0.1)), DANCE, 1.7, ((2.6, 0.2), (0.5, 0.6)), 0.8, hat=W.BLUE, part="and the prince ran after him"); [fill(w, c + P(110 + 40 * m, 400 + 20 * m, 0), -Z, P(1, 0.5, 0), (24 - 4 * m, 14, 42), W.BLUE, "and the prince ran after him", 446, 1130) for m in range(3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they pulled his mask off", "there was a big black clock in there", "and then it was midnight", "every hour it went bong", "only the jolly ones", "and the prince ran after him", "somebody that nobody had asked", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mask": eye([780, 40, -1080], [260, -40, 0], 82),
    "clock": eye([-900, 180, -900], [-260, 60, 0], 86),
    "rooms": eye([-420, -560, 1020], [0, -560, 0], 94),
}
PARTS = {"nucleus": "Mindyournose", "membrane": "Danse", "cytoplasm": ("Drop", "even"), "sky": "Lanternroom"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "TorchLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Corythosaurus", "Charge", 2), ("Theraphosa", "Mass", 4), ("Kangaroo", "Space", 2), ("Spoonbill", "Time", 3), ("PeacockSpider", "Space", 4))]
HIVES = []
