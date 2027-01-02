"""It is a wheel and a lady with a very big foot is doing it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheaskedthemtothewedding"
SEED = 3442
NAME = "She Said It Was From the Pedal and He Looked at the Bride"
DESCRIPTION = "She would not do any spinning, and her mum was shouting at her, and the queen was going past. And the queen said, what is all the noise. And her mum did not like to say. So she said, I can not get her to stop. And the queen said, I love that noise, she can come home with me. And there were three rooms, and they were full up to the ceiling. And she said, do all of that and you can marry my son. And she sat there for three days. And then there were three ladies going past the window. And one of them had got a big flat foot, and one of them had got a lip that came right down over her chin, and one of them had got a very big thumb. And they said, we will do it, if you ask us to the wedding, and say that we are your aunties. And the first one did the pedal, and the next one licked the thread, and the other one twisted it. And they did all three rooms. And she did ask them. And he said to them, how did you get a foot like that. And she said, from the pedal. And he said, how did you get a lip like that. And he looked at the bride. And he said, she is never going to touch one of those again."
SUBJECT = "The Three Spinners, a Brothers Grimm tale number 14: the lazy girl, the queen and three rooms of flax, the women with the flat foot, the hanging lip and the broad thumb, the spinning wheel and the wedding."
ORIGIN = {
    "maker": "three ladies, and none of them can get a shoe to fit",
    "today": "they are on the last room",
    "needs": "to be asked to the wedding",
}
WHEEL, AUNTIE, FLAX = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for i in range(52):                                                       # it was a wheel
        a = math.tau * i / 52; e = P(math.cos(a), math.sin(a), 0); [fill(w, e * 640 + Z * z, e * s_, P(-math.sin(a), math.cos(a), 0), (52, 24, 74), W.BLUE if i % 4 == 0 else WHEEL, "she would not do any spinning", 446, 1130) for z in (-58, 0, 58) for s_ in ((1,))]; [fill(w, e * 604 + Z * 92 * g, Z * g, P(-math.sin(a), math.cos(a), 0), (82, 20, 68), WHEEL if i % 2 else FLAX, "she would not do any spinning", 446, 1130) for g in (-1, 1)]
    for n in range(12): a = math.tau * (n + 0.5) / 12; e = P(math.cos(a), math.sin(a), 0); [fill(w, e * r, Z, e, ((34, 58, 40)[m], 44, (40, 40, 40)[m]), W.BLUE if m == 1 else WHEEL, "she would not do any spinning", 446, 1130) for m, r in enumerate((468, 510, 552))]
    for g in (-1, 1): tube(w, [P(g * 60, 0, 330 * 0 + g * 0) * 0 + P(g * 330, -900, 200 * 1), P(g * 250, -640, 190), P(g * 200, -480, 200)], [44, 40, 34], WHEEL, "there were three rooms", 9, 56, lambda t, k: W.BLUE if k % 4 == 2 else WHEEL)
    [fill(w, P(-760 + 84 * x, -770 - 0.05 * 84 * x, 60 * z), UP, X, (56, 34, 80), W.BLUE if x % 5 == 2 else WHEEL, "there were three rooms", 446, 1130) for x in range(19) for z in (2, 3)]
    ft = P(250, -800, -560)                                                   # a big flat foot
    ball(ft, (250, 62, 130), AUNTIE, "a big flat foot", 54, 17, lambda q: W.BLUE if q[1] < -0.55 else AUNTIE); [ball(ft + P(-262 - 6 * (2 - abs(v - 1)), -6, -104 + 50 * v), (46 - 5 * v, 40 - 4 * v, 27), AUNTIE, "a big flat foot", 24, 13, lambda q: W.BLUE if q[0] < -0.4 and q[1] > 0.2 else AUNTIE) for v in range(5)]; tube(w, [ft + P(190, 30, 20), ft + P(250, 190, 60), ft + P(330, 400, 120), ft + P(420, 640, 190)], [92, 88, 120, 140], AUNTIE, "a big flat foot", 14, 56, lambda t, k: FLAX if t > 0.62 else W.BLUE if k == 5 else AUNTIE, 16)
    [fill(w, P(-60 + 80 * x, -890 - 10 * x * 0, -560 + 74 * z), UP, X, (70, 24, 76), W.BLUE if (x + z) % 3 == 0 else WHEEL, "from the pedal", 446, 1130) for x in range(7) for z in (-1, 0, 1)]
    fc = P(-640, 520, -330); rows(fc, (210, 240, 200), 58, 17, "one of them had got a lip", lambda q, m, i: FLAX if q[1] > 0.42 or q[0] < -0.72 else AUNTIE, lambda q: np.linalg.norm(fc + q * P(210, 240, 200)) < 1090 and np.linalg.norm(fc + q * P(210, 240, 200)) > 460)
    tube(w, [fc + P(-60, -96, -190), fc + P(10, -130, -230), fc + P(70, -220, -240), fc + P(96, -330, -220), fc + P(110, -400, -190)], [52, 76, 84, 70, 30], WHEEL, "one of them had got a lip", 11, 44, lambda t, k: W.BLUE if k == 3 else WHEEL); [ball(fc + P(20 + 86 * g, 66, -186 + 20 * abs(g)), (34, 24, 18), W.BLUE, "one of them had got a lip", 17, 11, lambda q: FLAX if q[0] > 0.1 and q[2] < 0 else W.BLUE) for g in (-1, 0.8)]; [fill(w, fc + P(60 + 16 * m, 10 - 34 * m, -206 - 18 * m), P(0.3, 0.3, -1), X, (34, 34, 40), AUNTIE, "one of them had got a lip", 446, 1130) for m in range(3)]
    th = [P(1000, 330, -240), P(860, 400, -330), P(720, 380, -400), P(620, 300, -440)]; tube(w, th, [130, 118, 124, 82], AUNTIE, "a very big thumb", 14, 50, lambda t, k: FLAX if t < 0.2 else W.BLUE if k == 3 else AUNTIE, 17); ball(P(590, 270, -456), (76, 66, 80), AUNTIE, "a very big thumb", 32, 14); [fill(w, P(574 + 34 * x, 330 - 6 * abs(x), -500 + 34 * z), P(-0.2, 1, -0.4), X, (32, 13, 33), W.BLUE, "a very big thumb", 446, 1130) for x in (-1, 0, 1) for z in (-1, 0, 1)]; tube(w, [P(1000, 180, -260), P(820, 150, -390), P(660, 170, -470)], [88, 72, 48], AUNTIE, "a very big thumb", 11, 46, lambda t, k: W.BLUE if t > 0.9 else AUNTIE)
    tr = [fc + P(110, -400, -210), P(-330, 60, -590), P(0, -10, -640), P(330, 130, -590), P(590, 220, -520)]; tube(w, tr, [9, 9, 9, 10, 12], FLAX, "the other one twisted it", 3, 44, lambda t, k: W.BLUE if k % 2 else FLAX) if 0 else [rod(tr[i], tr[i + 1], 15, FLAX, "the other one twisted it", 40, 2) for i in range(4)]
    for n in range(11):                                                       # full up to the ceiling
        a = math.radians(8 + 164 * n / 10); c = P(math.cos(a) * 780, 0, 180 + math.sin(a) * 620); [ball(c + UP * (-820 + 190 * h) + P(30 * math.sin(n * 2 + h), 0, 30 * math.cos(n + h)), (128, 104, 110), FLAX, "full up to the ceiling", 60, 15, lambda q: W.BLUE if q[1] > 0.8 or (q[1] < -0.1 and abs(q[1] + 0.2) < 0.1) else FLAX) for h in range(3 + (n * 2) % 4) if np.linalg.norm(c + UP * (-820 + 190 * h)) < 960]
    for n, (d_, x) in enumerate(((W.BLUE, -330), (WHEEL, -200))): p = P(x, -905, -600); man(w, p, UP, W.unit(P(1, 0, -0.1)), d_, 1.35, ((1.0, 1.4 - 0.5 * n), (0.6, 0.4)), 0.1, hat=(FLAX if n else WHEEL), part="he looked at the bride"); (tube(w, [p, p + UP * 80, p + UP * 150], [92, 64, 40], W.BLUE, "he looked at the bride", 12, 36, lambda t, k: FLAX if k == 0 else W.BLUE) if n == 0 else None)
    for x in range(-12, 13): [fill(w, P(x * 88, -965, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else AUNTIE if (x + z) % 2 else FLAX, "she sat there for three days", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -965, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a big flat foot", "from the pedal", "one of them had got a lip", "a very big thumb", "the other one twisted it", "he looked at the bride", "she would not do any spinning")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "foot": eye([160, -540, -1640], [80, -520, 0], 66),
    "lip": eye([-820, 420, -1320], [-200, 180, 0], 76),
    "thumb": eye([900, 380, -1320], [240, 120, 0], 76),
}
PARTS = {"nucleus": "Reels", "membrane": "Stitches", "cytoplasm": ("Reel", "even"), "sky": "Bedroom"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonwing", "Space", 4), ("Samara", "Space", 5), ("Cicada", "Time", 5), ("Macroglossum", "Charge", 4), ("Draco", "Mass", 4))]
HIVES = []
