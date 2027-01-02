"""It has got three wheels and one of them is the tail.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewentroundthepolicemanandhewentroundhimagain"
SEED = 3898
NAME = "It Was a Car Like a Fish and It Could Turn on a Penny"
DESCRIPTION = "It is a car and it looks like a fish and it is ever so long. And it has got two wheels on the front and there is one on the back, and that is the one that steers. And there is not a back window, there is a periscope. And eleven people can get in it. And he drove it in New York, and there was a policeman in the middle of the road, and he drove round him in a circle, with the nose pointing at him all the time. And the policeman said, do it again. And then there was another policeman on the next corner. And it took him an hour to go along one street because all of them wanted a go. And if it was windy it went the wrong way. And he was a man who liked triangles, and he had three watches on."
SUBJECT = "Buckminster Fuller's Dymaxion car 1933, teardrop body, three wheels, rear wheel steering, periscope, turning circles round policemen in New York"
ORIGIN = {
    "maker": "a man with three watches on, who is driving it",
    "today": "hold on, he is doing it again",
    "needs": "a triangle, he says that they are the best",
}
CAR, POLICE, ROAD = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it is a car and it looks like a fish, and it has got a round nose and a thin tail
    for i in range(21):
        x = -760 + 78 * i; t = (i + 0.5) / 21; R = 545 * math.sin(math.pi * t ** 0.62) ** 0.62; R = max(R, 60); k = max(8, round(math.tau * R / 92))
        for n in range(k):
            b = math.tau * (n + 0.0) / k; yy = 40 + R * math.sin(b) * (0.94 if math.sin(b) > 0 else 0.86); q = P(x, yy, R * 0.95 * math.cos(b)); 
            if np.linalg.norm(q) < 468 or np.linalg.norm(q) > 1095: continue
            if q[2] < -120 and abs(x + 20) < 370 and -290 < yy < 340 and abs(x + 20) > 0: continue
            win = 0.35 < math.sin(b) < 0.72 and 1 < i < 16; fill(w, q, W.unit(P((t - 0.38) * 0.9, math.sin(b), math.cos(b))), X, (math.tau * R / k * 0.9, 9, 73), W.BLUE if win else POLICE if n == 0 or i == 17 else ROAD if i == 3 and n % 2 else CAR, "it is a car and it looks like a fish", 446, 1130)
    for m in range(26): b = math.tau * m / 26; q = P(-20 + math.cos(b) * 400, 25 + math.sin(b) * 335, -500 + 90 * abs(math.cos(b)) ** 2); (fill(w, q, -Z, W.unit(P(-math.sin(b) * 400, math.cos(b) * 335, 0)), (30, 24, 80), POLICE, "that is the door, eleven people can get in", 446, 1130) if np.linalg.norm(q) > 462 else None)
    # there are two wheels on the front and one on the back and that is the one that steers
    for (x, y, z, R, tw) in ((-430, -520, -330, 130, 0.0), (-430, -520, 330, 130, 0.0), (600, -400, 0, 120, 0.9)): ax = P(math.sin(tw), 0, math.cos(tw)); u = W.unit(np.cross(UP, ax)); [fill(w, P(x, y, z) + (u * math.cos(b) + UP * math.sin(b)) * R + ax * 30 * s_, u * math.cos(b) + UP * math.sin(b), -u * math.sin(b) + UP * math.cos(b), (54, 34, math.tau * R / 15 * 0.88), W.BLUE if n % 5 == 0 else ROAD, "it has got three wheels and the back one steers", 446, 1130) for s_ in (-1, 1) for n in range(15) for b in [math.tau * n / 15]]; [fill(w, P(x, y, z) + (u * math.cos(b) + UP * math.sin(b)) * 56 - ax * 40, ax, u * math.cos(b) + UP * math.sin(b), (30, 15, 62), CAR, "it has got three wheels and the back one steers", 446, 1130) for n in range(7) for b in [math.tau * n / 7]]
    [fill(w, P(660 - 16 * m, 220 + 58 * m, 0), Z, W.unit(P(-0.25, 1, 0)), (150 - 26 * m, 24, 53), W.BLUE if m == 2 else POLICE, "it has got a fin on it", 446, 1130) for m in range(5)]
    [fill(w, P(-200, 580 + 48 * m, 0), Z, UP, (36, 36, 44), W.BLUE if m % 2 else POLICE, "that is so that he can see behind him", 446, 1130) for m in range(4)]; [fill(w, P(-200 + 44 * m, 780, 0), Z, X, (40, 40, 41), POLICE, "that is so that he can see behind him", 446, 1130) for m in range(3)]
    for e in (-1, 1): c = P(-690, -80, e * 190 - 60); [fill(w, c + P(-30, math.sin(b) * R, math.cos(b) * R), W.unit(P(-1, 0, e * 0.3)), P(0, math.cos(b), -math.sin(b)), (32, 22, math.tau * R / k * 0.86), W.BLUE if R < 40 else POLICE, "it is a car and it looks like a fish", 446, 1130) for (R, k) in ((22, 4), (60, 11)) for n in range(k) for b in [math.tau * n / k] if np.linalg.norm(c) < 1050]
    # he is going round the policeman, and those are the marks
    FY = -720; c0 = P(0, FY, -600)
    for r in range(9): R = 60 + 94 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (87, 11, math.tau * R / k * 0.9), POLICE if abs(math.hypot(q[0], q[2] + 520) - 300) < 46 or abs(math.hypot(q[0], q[2] + 520) - 480) < 46 else W.BLUE if (3 * n + r) % 9 == 0 else ROAD, "he drove round him in a circle", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i in range(3): c = P((0, -560, 640)[i], FY + 10, (-620, -560, -470)[i]); f = W.unit(P((-0.2, 0.7, -0.7)[i], 0, -1)); k = (1.5, 1.15, 1.15)[i]; man(w, c, UP, f, POLICE, k, ((0.9, 2.6), (1.3, 1.3)) if i == 0 else ((1.0, 2.0), (0.4, 0.4)), 0.1, part="the policeman said do it again" if i == 0 else "and there was another one on the next corner"); part = "the policeman said do it again" if i == 0 else "and there was another one on the next corner"; hd(c + UP * 196 * k, 29 * k, f, W.BLUE, CAR, part, False); [fill(w, c + UP * (222 + 15 * m) * k, UP, f, ((64, 46, 58)[m] * k, 13 * k, (64, 46, 58)[m] * k), POLICE if m != 1 else W.BLUE, part, 446, 1130) for m in range(3)]; [fill(w, c + UP * (90 + 24 * m) * k + f * 40 * k, f, UP, (13, 13, 17), CAR, part, 446, 1130) for m in range(3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the policeman said do it again", "and there was another one on the next corner", "that is so that he can see behind him", "it has got three wheels and the back one steers")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "car": eye([0, 200, -1950], [0, 0, 0], 66),
    "policeman": eye([-350, -250, -1800], [0, -540, -500], 44),
    "nose": eye([-1700, 350, -950], [0, 0, 0], 60),
}
PARTS = {"nucleus": "Druse", "membrane": "Signals", "cytoplasm": ("Star", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Uca", "Mass", 4), ("Murex", "Space", 4), ("BlanketOctopus", "Time", 4), ("Puffin", "Charge", 4), ("CombJelly", "Time", 4))]
HIVES = []
