"""It is an aeroplane and the pilot has got a purple one on.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwastheworstdaytodoitsofar"
SEED = 3475
NAME = "She Had Gone All That Way and Nobody Bought a Paper"
DESCRIPTION = "She wrote for a magazine, and she saw an aeroplane, and she thought, that looks quite easy. So she learned it. And she was the first lady in America that was allowed. And they all wore dirty old trousers, and she did not want to. So she had one made, and it was satin, and it was purple, and it had a hood on. And if you did up the buttons it was trousers and if you undid them it was a skirt. And she thought that she would fly over the sea to France, because no lady had done it. And there was a man who said that he would do it for her. He said, I will put your suit on, and you can meet me on the beach, and nobody will know. And she did not want that either. And it was foggy. And he showed her how the compass went, because she had not had one before. And she had a hot water bottle on her tummy. And she went up, and she could not see anything at all, there was not any up. And the petrol went the wrong way. And she came down a bit, and there was some sand. And all the fishermen came running, and they gave her some tea, and it was in a great big cup. And she had done it. And she got the paper to have a look. And a ship had sunk, the day before, and that was all there was in it."
SUBJECT = "Harriet Quimby, first American woman with a pilot's licence and first woman to fly the English Channel, 16 April 1912, in a Bleriot monoplane and a plum-coloured satin flying suit, the day after the Titanic sank: Gustav Hamel, Hardelot."
ORIGIN = {
    "maker": "Monsieur Bleriot, and he had only just thought of it",
    "today": "there is some sand down there, so that is France",
    "needs": "a cup of tea, and a big one",
}
PLANE, HARRIET, FISHERMEN = W.TEAMS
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
    fr = lambda z: np.interp(z, [-420, -200, 100, 400, 700, 960], [470, 500, 500, 400, 250, 110])      # she had gone all that way
    for m in range(16):
        z = -400 + 86 * m; R = fr(z); k = max(8, round(math.tau * R / 84))
        for i in range(k):
            a = math.tau * (i + 0.5 * (m % 2)) / k; p = P(math.cos(a) * R, math.sin(a) * R * 0.98, z)
            if (math.sin(a) > 0.72 and -100 < z < 380) or not 458 < np.linalg.norm(p) < 1090: continue
            fill(w, p, P(math.cos(a), math.sin(a), 0.2), Z, (math.tau * R / k * 0.93, 7, 82), W.BLUE if m % 4 == 3 or (m * 3 + i * 5) % 23 == 0 else FISHERMEN if m > 12 else PLANE, "she had gone all that way", 446, 1130)
    for i in range(46): a = math.tau * i / 46; fill(w, P(math.cos(a) * 474, math.sin(a) * 466, -450), -Z, P(-math.sin(a), math.cos(a), 0), (58, 40, 60), W.BLUE if i % 2 else HARRIET, "she had gone all that way", 446, 1130)
    for g in (-1, 1):                                                         # two big wings
        for x in range(7):
            for c in range(5): p = P(g * (540 + 82 * x), 190 + 16 * x, -230 + 86 * c); fill(w, p, P(-0.18 * g, 1, 0.1 * (c - 2)), X, (76, 8, 82), W.BLUE if c in (0,) or x == 6 else FISHERMEN if x == 4 else PLANE, "it had two wings and that was all", 446, 1130) if np.linalg.norm(p) < 1085 else None
        for x in (620, 860): rod(P(0, 760, 60), P(g * x, 230, -120), 9, W.BLUE, "it had two wings and that was all", 60); rod(P(g * 160, -640, -40), P(g * x, 190, -120), 9, W.BLUE, "it had two wings and that was all", 60)
        tube(w, [P(330 * g, -400, -190), P(360 * g, -600, -200), P(360 * g, -690, -190)], [30, 24, 24], PLANE, "there was some sand", 7, 44); [fill(w, P(360 * g, -740 + math.sin(q) * 104, -190 + math.cos(q) * 104), P(0, math.sin(q), math.cos(q)), P(0, math.cos(q), -math.sin(q)), (32, 24, 52), W.BLUE if i % 3 == 0 else HARRIET, "there was some sand", 446, 1130) for i, q in enumerate([math.tau * z / 12 for z in range(12)])]
    ball(P(0, 0, -640), (86, 86, 70), W.BLUE, "she thought that looks quite easy", 34, 14, lambda q: HARRIET if q[2] < -0.7 else W.BLUE)
    for g in (-1, 1): [fill(w, P(g * (96 + 62 * m) * math.cos(0.5), g * (96 + 62 * m) * math.sin(0.5), -640 + 0 * m), P(-0.35 * g, 0.5 * g, -1), P(math.cos(0.5), math.sin(0.5), 0), (52 + 16 * math.sin(m * 0.6), 16, 58), W.BLUE if m == 6 else FISHERMEN, "she thought that looks quite easy", 446, 1130) for m in range(8)]
    rod(P(0, 480, 60), P(0, 790, 60), 26, PLANE, "it had two wings and that was all", 60, 3)
    hp = P(0, 480, 250); man(w, hp, UP, W.unit(P(0.12, 0, -1)), HARRIET, 2.6, ((0.9, 1.3), (1.0, 2.1)), 0.0, part="it was satin, and it was purple"); hh = hp + UP * 473; [fill(w, hh + P(math.cos(q) * (62 + 12 * m), 40 - 40 * m, math.sin(q) * (62 + 12 * m)), P(math.cos(q), 0.6 - 0.3 * m, math.sin(q)), UP, (42, 13, 40), HARRIET, "it was satin, and it was purple", 446, 1130) for m in range(3) for q in [math.tau * z / 10 for z in range(10)] if math.sin(q) > -0.6 or m == 0]; [disc(hh + P(27 * g + 6, 8, -62), P(0.1, 0, -1), 21, W.BLUE, "it was satin, and it was purple", 20, 12) for g in (-1, 1)]
    for n in range(5): [fill(w, hh + P(70 + 44 * n, -80 + 16 * math.sin(n * 1.4) + 30 * v, 60 + 60 * n), P(0.4, 0.2, -0.4), P(0.6, 0.1 * math.cos(n), 0.8), (26, 10, 66), HARRIET if (n + v) % 2 else W.BLUE, "it was satin, and it was purple", 446, 1130) for v in (0, 1) if np.linalg.norm(hh + P(70 + 44 * n, -80, 60 + 60 * n)) < 1080]
    for n in range(17):                                                       # and it was foggy
        a = n * W.GOLDEN; r = 740 + 240 * ((n * 0.7549) % 1); c = P(math.cos(a) * r, -330 + 900 * ((n * 0.5698) % 1) - 200, math.sin(a) * r); (([ball(c + P(74 * v, 20 * (v == 0), 0), 54 - 12 * abs(v), W.BLUE if v else PLANE if n % 2 else W.BLUE, "she could not see anything at all", 36, 11) for v in (-1, 0, 1)]) if np.linalg.norm(c) < 1010 and not (c[2] < -200 and abs(c[0]) < 620) and not (abs(c[0]) < 200 and c[1] > 380) else None)
    for n, (x, z) in enumerate(((-560, -500), (-330, -640), (480, -560))): p = P(x, -905, z) * (0.985 if n else 0.97); man(w, p, UP, W.unit(P(-x, 200, -z)), FISHERMEN, 1.6, ((0.8, 2.2), (1.0, 2.0)), 0.5, hat=W.BLUE, part="all the fishermen came running")
    cu = P(90, -860, -620); [fill(w, cu + P(math.cos(q) * (60 + 14 * h), 40 * h, math.sin(q) * (60 + 14 * h)), P(math.cos(q), -0.3, math.sin(q)), UP, (46, 12, 38), W.BLUE if h == 1 else HARRIET, "it was in a great big cup", 446, 1130) for h in range(4) for q in [math.tau * z / 10 for z in range(10)]]; [fill(w, cu + P(112 + math.sin(q) * 40, 66 + math.cos(q) * 44, 0), Z, P(math.cos(q), -math.sin(q), 0), (14, 16, 34), HARRIET, "it was in a great big cup", 446, 1130) for q in [math.pi * z / 6 for z in range(7)]]; [ball(cu + P(20 * math.sin(m * 2), 170 + 46 * m, 0), 18, W.BLUE, "it was in a great big cup", 14, 10) for m in range(3)]
    for x in range(-12, 13): [fill(w, P(x * 88, -985, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else FISHERMEN if (x + z) % 2 else HARRIET, "there was some sand", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -985, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was satin, and it was purple", "she could not see anything at all", "all the fishermen came running", "it was in a great big cup", "she thought that looks quite easy")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "plane": eye([340, 120, -1920], [40, 20, 0], 70),
    "pilot": eye([-560, 1020, -1240], [-20, 300, 0], 74),
    "beach": eye([-520, -520, -1640], [0, -340, 0], 72),
}
PARTS = {"nucleus": "Turbine", "membrane": "Buoys", "cytoplasm": ("Teacup", "even"), "sky": "Seaside"}
FLORA = [
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hapalochlaena", "Charge", 4), ("Stingray", "Mass", 2), ("Octopus", "Space", 4), ("Gurnard", "Time", 4), ("MantisShrimp", "Space", 4))]
HIVES = []
