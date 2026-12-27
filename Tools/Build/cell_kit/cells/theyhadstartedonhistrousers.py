"""It is a balloon and they are throwing everything out of it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadstartedonhistrousers"
SEED = 3450
NAME = "The Doctor Had Paid for It and He Was Still Too Heavy"
DESCRIPTION = "They were going to go over the sea, and nobody had done it before, not in the air. And one of them had got the money, and he was a doctor. And the other one had got the balloon. And he did not want the doctor to come. So he put a belt on under his coat, and it was full of lead, and he said, oh dear, we are too heavy, one of us will have to get out. And somebody found the belt. So they both went. And they had got some oars, and a rudder, and some wings, and none of it did anything. And they were half way, and it started going down. So they threw out the sand. And then they threw out the biscuits. And they threw out the wings, and the oars, and the anchor. And they could see the waves, they could see the little ones. And then they took their coats off. And then he started on his trousers. And they had both got cork jackets on, and they were thinking about getting up into the ropes. And there was one other thing that they could do, and they did it, they had both had a lot of tea. And it went up. And they got there with nothing on, nearly, and it was January. And they had still got the letters."
SUBJECT = "Jean-Pierre Blanchard and Dr John Jeffries cross the English Channel by balloon on 7 January 1785 from Dover to Calais, throwing out ballast, the wings and oars of the gondola, the anchor and their clothes."
ORIGIN = {
    "maker": "a man who has thrown a parrot out of one of these",
    "today": "he has started on his trousers",
    "needs": "to weigh about as much as a biscuit",
}
BAG, COAT, SEA = W.TEAMS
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
    prof = [(-560, 170), (-500, 260), (-420, 370), (-330, 470), (-230, 555), (-120, 620), (-10, 655), (100, 665), (210, 650), (320, 605), (425, 535), (520, 440), (600, 320), (655, 190), (680, 60)]      # one of them had got the balloon
    prof = [q for u, v in zip(prof, prof[1:]) for q in (u, ((u[0] + v[0]) / 2, (u[1] + v[1]) / 2 * 1.006))] + prof[-1:]; N_ = len(prof) - 1
    for m, (y, R) in enumerate(prof):
        k = 48 if R > 300 else 24 if R > 150 else 10; sl = (prof[min(m + 1, N_)][1] - prof[max(m - 1, 0)][1]) / (prof[min(m + 1, N_)][0] - prof[max(m - 1, 0)][0])
        for i in range(k):
            a = math.tau * i / k; e = P(math.cos(a), 0, math.sin(a)); p = e * R + UP * (y + 40)
            if p[2] < 0 and math.hypot(p[0] / 430, (p[1] - 10) / 410) < 1 or not 452 < np.linalg.norm(p) < 1090: continue
            fill(w, p, e - UP * sl, np.cross(UP, e), (53, 18, math.tau * R / k * 0.93), W.BLUE if m in (13, 14) and i % 2 or m % 4 == 1 and i % 6 == 3 else (BAG, COAT)[(i * 8 // k) % 2] if m > 16 or m < 6 else BAG, "one of them had got the balloon", 446, 1130)
    for i in range(42): a = math.tau * i / 42; fill(w, P(math.cos(a) * 448, 10 + math.sin(a) * 424, -500 + 20 * math.cos(2 * a)), W.unit(P(math.cos(a) * 0.4, math.sin(a) * 0.4, -1)), P(-math.sin(a), math.cos(a), 0), (46, 28, 60), W.BLUE if i % 2 else SEA, "one of them had got the balloon", 446, 1130)
    bt = P(0, -770, -330)                                                     # and it was a boat, underneath
    for x in range(-5, 6):
        q = 1 - (x / 5.6) ** 2; [fill(w, bt + P(60 * x, 0.9 * x * x + 46 * h, v * 130 * math.sqrt(q) * (0.7 + 0.15 * h)), P(0, -0.4 + 0.2 * h, v), X, (46, 15, 58), W.BLUE if h == 2 and x % 2 else SEA if h < 2 else COAT, "they were going to go over the sea", 446, 1130) for h in range(3) for v in (-1, 1)]; fill(w, bt + P(60 * x, 0.9 * x * x - 26, 0), -UP, X, (170 * math.sqrt(q), 15, 58), SEA, "they were going to go over the sea", 446, 1130)
    for x in (-5, -2, 2, 5): [rod(bt + P(60 * x, 120, 90 * v), P(80 * x, -440, -150 + 250 * v) * 1.0, 10, COAT, "they were thinking about getting up into the ropes", 52, 3) for v in (-1, 1)]
    dc = bt + P(-130, 60, -10); man(w, dc, UP, W.unit(P(-0.6, 0, -1)), COAT, 1.6, ((1.1, 2.0), (1.2, 1.3)), 0.2, hat=W.BLUE, part="he was a doctor"); bl = bt + P(140, 60, -10); man(w, bl, UP, W.unit(P(0.6, 0, -1)), W.BLUE, 1.6, ((1.2, 1.9), (1.3, 1.6)), 0.6, part="he started on his trousers"); [fill(w, bl + P(0, 86, 0) + P(math.cos(q) * 38, 0, math.sin(q) * 38), P(math.cos(q), 0, math.sin(q)), UP, (26, 13, 42), BAG, "a belt on under his coat", 446, 1130) for q in [math.tau * z / 9 for z in range(9)]]
    tr = P(560, -480, -480); [tube(w, [tr + P(36 * v, 0, 0), tr + P(70 * v + 20, -110, 20 * v), tr + P(80 * v + 60, -240, 40 * v)], [46, 42, 46], COAT, "and there go the trousers", 9, 44, lambda t, k: W.BLUE if k == 4 else COAT) for v in (-1, 1)]; [fill(w, tr + P(math.cos(q) * 78, 40, math.sin(q) * 48), P(math.cos(q), 0, math.sin(q)), UP, (44, 13, 50), W.BLUE, "and there go the trousers", 446, 1130) for q in [math.tau * z / 10 for z in range(10)]]
    an = P(-600, -560, -430); rod(an + UP * 150, an - UP * 90, 26, SEA, "they threw out the anchor", 46); [fill(w, an + P(math.sin(q) * 110, -90 + 110 - math.cos(q) * 110, 0), P(math.sin(q), -math.cos(q), 0), P(math.cos(q), math.sin(q), 0), (28, 26, 42), W.BLUE if abs(q) > 1.0 else SEA, "they threw out the anchor", 446, 1130) for q in [math.radians(-75 + 25 * z) for z in range(7)]]; [fill(w, an + P(50 * v, 110, 0), Z, X, (24, 24, 46), SEA, "they threw out the anchor", 446, 1130) for v in (-1, 0, 1)]
    for n in range(15): p = P(-430 + 860 * ((n * 0.618) % 1), -640 - 260 * ((n * 0.7549) % 1), -640 + 60 * math.sin(n)); (disc(p, P(math.sin(n * 2), 0.6, math.cos(n * 2)), 34, SEA, "and then they threw out the biscuits", 26, 13, lambda t: W.BLUE if t < 0.4 else SEA)) if np.linalg.norm(p) < 1060 and abs(p[0]) > 300 else None
    for g in (-1, 1):                                                         # some oars, and a rudder, and some wings
        o = P(g * 640, 60 - 150 * (g > 0), -560); d = W.unit(P(g * 0.5, -1, 0.1)); rod(o, o + d * 260, 18, COAT, "none of it did anything", 48); [fill(w, o + d * (290 + 52 * m), P(0, 0, -1), d, (76 - 8 * m, 13, 48), W.BLUE if m == 1 else BAG, "none of it did anything", 446, 1130) for m in range(3)]
    for x in range(-13, 14):                                                  # they could see the little ones
        for z in range(-12, 13):
            h_ = math.sin(x * 0.7 + 0.5 * z) + 0.6 * math.sin(z * 0.9 - x * 0.3); p = P(x * 84, -975 + 36 * h_, z * 84); fill(w, p, UP + P(-0.3 * math.cos(x * 0.7 + 0.5 * z), 0, -0.2 * math.cos(z * 0.9)), X, (81, 18, 81), W.BLUE if h_ > 1.1 else SEA, "they could see the waves", 446, 1130) if np.linalg.norm(p) < 1110 else None
    for g in (-1, 1):
        for n in range(7): c = P(g * (880 - 20 * n), -900, 60 + 90 * n); [fill(w, c + UP * 84 * h, P(-g, 0.1, -0.4), Z, (81, 40, 92), COAT if h == 4 - n % 2 else W.BLUE, "they got there with nothing on, nearly", 446, 1130) for h in range(5 - n % 2) if np.linalg.norm(c + UP * 84 * h) < 1095]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he started on his trousers", "a belt on under his coat", "he was a doctor", "and there go the trousers", "they threw out the anchor", "none of it did anything", "and then they threw out the biscuits", "they were going to go over the sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boat": eye([-120, -480, -1660], [0, -520, 0], 64),
    "trousers": eye([880, -160, -1360], [200, -140, 0], 78),
    "bag": eye([-1000, 520, -940], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Balloons", "membrane": "Dinghies", "cytoplasm": ("Envelope", "streams"), "sky": "Harbour"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Crab", "Mass", 2))]
HIVES = []
