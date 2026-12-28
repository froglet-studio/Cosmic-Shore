"""Your Majesty. You have got one in your ear.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "heisthekingofitandheisallconkers"
SEED = 4057
NAME = "They Were Going to Go Fishing and It Was Too Windy"
DESCRIPTION = "It is a man and he is the king, and he has got conkers all over him, and on his hat, and on his stick. And he is called King Conker. And there were some men and they were going to go fishing, and it was too windy. And they were in the pub again. And there was a tree. And they said, well, we will do that then. And now it is the whole world. And they stand on white boxes, two at a time, and one holds his up and the other one hits it. And you get three goes. And the conkers are all given to you, and the strings are all done for you, so that nobody can bake theirs. Because people do bake them, and they put them in vinegar, and somebody gave his to a pig and waited. And if both the strings get tangled you shout snags. And if it goes right round the other one that is a windmill. And one was called a hundred-and-sixer, because it had beaten all of those, and the ones that those had beaten as well. And then a little girl hit it, and it went everywhere. And the king gave her his hat to hold."
SUBJECT = "World Conker Championships, Southwick Northamptonshire, King Conker, Ashton 1965"
ORIGIN = {
    "maker": "a squirrel, it has come about the conkers",
    "today": "snags, SNAGS, it is all in a knot, do it again",
    "needs": "somebody's old one, a hard one, and a piece of string",
}
CONKER, STRING, ROBE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # that is the king, he is conkers all over, and the core is his tummy, and that is his hat and that is his beard
    PK = "he is the king and he is all conkers"; FY = -800
    def ck(q, R, C=CONKER, part=PK): d0 = W.unit(P(0.3, 0.7, -0.65)); ball(q, P(R, R, R), C, part, max(10, int(15 * (R / 50) ** 1.1)), 12, lambda d: W.BLUE if float(np.dot(d, d0)) > 0.8 else C)
    for r in range(6):
        y = -470 + 150 * r; R = 640 - 50 * abs(r - 1.5); k = 14
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k
            if math.sin(a) < -0.55 and -400 < y < 330: continue
            q = P(math.cos(a) * R, y, math.sin(a) * R); ck(q, 62) if np.linalg.norm(q) > 575 else None
    H = P(0, 640, -80); ball(H, P(150, 156, 146), W.BLUE, PK, 74, 15)
    for e in (-1, 1): ball(H + P(e * 56, 30, -142), P(24, 24, 12), ROBE, PK, 9, 11); [fill(w, H + P(e * (34 + 38 * g), 82 + 6 * g, -138 + 12 * g), W.unit(P(0, 0.3, -1)), W.unit(P(1, -0.15 * e, 0)), (22, 18, 34), STRING, PK, 446, 1130) for g in range(2)]
    ball(H + P(0, -12, -166), P(28, 26, 24), CONKER, PK, 11, 11); [fill(w, H + P((g - 3) * 40, -86 - 46 * m + 10 * abs(g - 3), -146 + 6 * abs(g - 3) - 8 * m), W.unit(P(0, -0.1, -1)), W.unit(P(0.12 * (g - 3), -1, 0)), (36, 16, 44), STRING if (g + m) % 3 else W.BLUE, "and that is his beard and it is a real one", 446, 1130) for m in range(3) for g in range(7) if abs(g - 3) < 3.6 - m]
    PH = "that is his hat and it has got them on as well"; [fill(w, H + UP * 128 + P(math.cos(b), 0, math.sin(b)) * R, UP, P(-math.sin(b), 0, math.cos(b)), (62, 16, math.tau * R / k * 0.9), W.BLUE if n % 4 == 0 else ROBE, PH, 446, 1130) for (R, k) in ((180, 14), (116, 9)) for n in range(k) for b in [math.tau * n / k]]; [ck(H + P(math.cos(b) * 214, 160, math.sin(b) * 214), 36, CONKER, PH) for b in [math.tau * n / 9 for n in range(9)]]; [fill(w, H + UP * (180 + 70 * m) + P(math.cos(b), 0, math.sin(b)) * (104 - 16 * m), P(math.cos(b), 0.2, math.sin(b)), UP, (62 - 9 * m, 15, 66), ROBE if m % 2 == 0 else STRING, PH, 446, 1130) for m in range(3) for n in range(9) for b in [math.tau * n / 9]]
    # and those are the two who are playing, they are on white boxes, one holds it up and the other one hits it
    PG = "one holds his up and the other one hits it"
    for (e, C) in ((-1, ROBE), (1, STRING)):
        b0 = P(e * 330, FY, -700); [fill(w, b0 + P(dx * 66, 52, dz * 66), P(dx, 0, dz), UP, (118, 14, 84), W.BLUE, "those are white boxes and you must stand on them", 446, 1130) for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1))]; c = b0 + UP * 116; f = P(-e, 0, 0); f = W.unit(P(-e, 0, -0.35)); man(w, c, UP, f, C, 1.6, ((0.9, 1.7), (0.5, 0.7)) if e < 0 else ((0.9, 2.05), (0.6, 1.0)), 0.1, part=PG); hd(c + UP * 314, 44, f, W.BLUE, CONKER, PG, e > 0)
        hnd = b0 + P(-e * 190, 390 if e < 0 else 520, -40); st = 5 if e < 0 else 3; dd = P(0, -1, 0) if e < 0 else W.unit(P(-0.75, -0.6, 0)); [fill(w, hnd + dd * (30 + 48 * g), -Z, dd, (12, 12, 43), STRING if e < 0 else ROBE, "that is the string and it goes three times round your hand", 446, 1130) for g in range(st)]; ck(hnd + dd * (48 * st + 62), 50, CONKER, PG)

    for i in range(10):
        a = math.radians(18 + (162 - (18)) * i / max(1, 10 - 1)); c = P(math.cos(a) * 860, FY + 10, math.sin(a) * 860); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (ROBE, STRING)[i % len((ROBE, STRING))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.4, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="they are being ever so quiet and then they all go ooh"); hd(c + UP * 1.4 * 196, 27 * 1.4, W.unit(f + UP * 0.3), W.BLUE, (ROBE, STRING)[(i + 1) % len((ROBE, STRING))], "they are being ever so quiet and then they all go ooh", i % 3 == 0)

    floors.lay(w, "sunflower", FY - 6, "it is the village green and it is all leaves", STRING, ROBE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he is the king and he is all conkers", "one holds his up and the other one hits it", "and that is his beard and it is a real one")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "king": eye([-60, 150, -1950], [0, 80, 0], 86),
    "face": eye([260, 660, -1600], [0, 660, -80], 44),
    "match": eye([-100, -300, -1950], [0, -520, -700], 46),
}
PARTS = {"nucleus": "Druse", "membrane": "Bunting", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Charge", 4), ("Samara", "Space", 5), ("Archaeopteryx", "Time", 4), ("Macroglossum", "Mass", 4), ("Albatross", "Space", 2))]
HIVES = []
