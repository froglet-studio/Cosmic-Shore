"""He is coming out and it is not him who is coming.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thebackdoorishis"
SEED = 3212
NAME = "There Were Two Doors and Only One Man"
DESCRIPTION = "He was a doctor and he was very nice, and he was tired of it. So he made a drink. And it was red and then it was purple and then it was green. And when he drank it his bones hurt, and he got small and his hands got hairy, and all his clothes were too big. And he looked in the mirror and he did not mind. And that one was horrible. He walked on a little girl, he just walked on her, and he did not even stop. And he had got his own door, round the back, and it had not got a bell. And then the doctor drank it again and he was the doctor, and he said, that was not me. And that worked. And then one day he woke up and he looked at his hand on the blanket and it was the hairy one. And he had not drunk anything. And then he needed the drink to be the doctor. And he ran out of the salt. And they got some more and it did not work, because it was the first lot of salt that was wrong, and nobody could ever find what was wrong with it."
SUBJECT = "Strange Case of Dr Jekyll and Mr Hyde, Stevenson, the potion that changes from red to purple to green, back door, mirror, hairy hand"
ORIGIN = {
    "maker": "a doctor who was tired of being nice",
    "today": "he is only half way through",
    "needs": "the first lot of salt",
}
GLASS, DOOR, HIM = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    def fl(y):                                                               # it was red and then it was purple and then it was green
        return 560 if y < -300 else 560 - (560 - 170) * min(1, (y + 300) / 1020) if y < 720 else 170
    for m in range(24):
        y = -560 + 60 * m; r = fl(y)
        if y < -420: r = 560 - 60 * ((-420 - y) / 60) ** 1.2
        n = max(8, round(math.tau * r / 74))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); p = v * r + UP * y
            if v[2] < -0.35 and -350 < y < 330: continue
            if 460 < np.linalg.norm(p) < 1112: fill(w, p, v + UP * (0.5 if -300 < y < 720 else 0), UP - v * (0.5 if -300 < y < 720 else 0), (math.tau * r / n * 0.90, 14, 56), W.BLUE if (i % 6 == 0 or m == 0) else (GLASS, HIM, DOOR)[(m // 3) % 3] if y < 330 else GLASS, "he made a drink", 446, 1130)
    for i in range(24):
        a = math.tau * i / 24; fill(w, P(math.cos(a) * 205, 870, math.sin(a) * 205), UP, P(math.cos(a), 0, math.sin(a)), (52, 34, 80), W.BLUE if i % 4 == 0 else GLASS, "he made a drink", 446, 1130)
    for i in range(46):                                                      # it fizzed
        t = (i * 0.7549) % 1; a = i * W.GOLDEN; c = P(math.cos(a) * 125 * (0.4 + t), 860 + 190 * t, math.sin(a) * 125 * (0.4 + t))
        if np.linalg.norm(c) < 1080: ball(c, 18 + 14 * ((i * 0.5698) % 1), (GLASS, HIM, DOOR, W.BLUE)[i % 4], "it was red and then it was purple and then it was green", 9, 13)
    for e in (-1, 1):                                                        # and he looked at his hand
        hairy = e > 0; dm = HIM if hairy else W.BLUE; k = 1.0 if not hairy else 1.25
        ar = [P(e * 960, -430, 140), P(e * 830, -330, -120), P(e * 660, -250, -330)]
        tube(w, ar, [128, 112, 82 * k], HIM if hairy else DOOR, "his bones hurt" if hairy else "he was a doctor and he was very nice", 12, 52, lambda t, g: (W.BLUE if t > 1.72 else DOOR) if not hairy else (W.BLUE if g % 6 == 0 else HIM))
        pl = P(e * 600, -210, -420)
        ball(pl, (76 * k, 92 * k, 60 * k), dm, "it was the hairy one" if hairy else "he was a doctor and he was very nice", 40, 15)
        for j in range(4):
            y = -260 + 74 * j * (1.0 if not hairy else 1.08); th = [math.atan2(-420, e * 560) - e * 0.0]
            pts = []
            for q in range(5):
                a = -math.pi / 2 + e * (1.28 - 0.15 * q * (1 if not hairy else 0.9)); R = 610 - 0.42 * max(0, y + 300)
                pts.append(P(math.cos(a) * R, y + 14 * q * (1 if j > 1 else 0.3), math.sin(a) * R))
            rr = [30 * k, 30 * k, 27 * k, 25 * k, 18 * k]
            tube(w, pts, rr, dm, "it was the hairy one" if hairy else "he was a doctor and he was very nice", 8, 36, lambda t, g: (GLASS if t > 3.6 else W.BLUE if g == 0 else HIM) if hairy else (HIM if t > 3.75 else DOOR if 1.3 < t < 1.5 and j == 1 else W.BLUE))
            if hairy:
                for q in range(12):
                    t = q / 12 * 3; i = int(t); p = pts[i] * (1 - t + i) + pts[i + 1] * (t - i); v = W.unit(p + UP * 60 * math.sin(3 * q))
                    fill(w, p + v * 54, np.cross(v, UP), v + UP * 0.6 * math.sin(2 * q), (13, 13, 46), HIM if q % 3 else W.BLUE, "it was the hairy one", 446, 1130)
        if hairy:
            for q in range(70):
                g = q * W.GOLDEN; t = (q * 0.7549) % 1; p = ar[0] * (1 - t) + ar[2] * t; d = W.unit(ar[2] - ar[0]); x, y = W.tangent_pair(d); v = x * math.cos(g) + y * math.sin(g)
                pp = p + v * (128 - 20 * t + 36)
                if 480 < np.linalg.norm(pp) < 1112: fill(w, pp, d, v + d * 0.6, (15, 13, 62), HIM if q % 4 else W.BLUE, "his hands got hairy", 446, 1130)
    for e in (-1, 1):                                                        # there were two doors
        bad = e > 0; x0 = e * 560; z0 = 520; f = W.unit(P(-e * 0.45, 0, -1)); s = np.cross(UP, f)
        for i in range(-3, 4):
            for m in range(13):
                p = P(x0, -760 + 62 * m, z0) + s * 56 * i
                rim = abs(i) == 3 or m == 12
                if bad and ((i * 5 + m * 3) % 11 == 0): continue
                if np.linalg.norm(p) < 1112 and np.linalg.norm(p) > 470: fill(w, p, f + s * (0.18 * math.sin(3 * i + m) if bad else 0), UP + s * (0.12 * math.sin(m) if bad else 0), (54, 40 if rim else 24, 60), W.BLUE if rim and not bad else HIM if rim else (GLASS if (m % 4 == 1 and abs(i) < 2 and not bad) else DOOR), "he had got his own door round the back" if bad else "the front door had got a bell", 446, 1130)
        if not bad:
            for q in range(3):
                for i in range(-4 + q, 5 - q):
                    p = P(x0, 50 + 44 * q, z0) + s * 54 * i + f * 30
                    if np.linalg.norm(p) < 1112: fill(w, p, f, s, (42, 34, 52), W.BLUE if i % 2 else DOOR, "the front door had got a bell", 446, 1130)
            ball(P(x0, -330, z0) + f * 60 + s * 120, 30, W.BLUE, "the front door had got a bell", 14, 13)
    c = P(-420, -880, -560); f = W.unit(P(0.75, 0, -0.5)); k = 2.0             # he was a doctor
    man(w, c, UP, f, DOOR, k, ((0.6, 0.9), (0.3, 0.1)), 0.15, hat=DOOR, part="he was tired of it")
    for m in range(4):
        for i in range(8):
            a = math.tau * i / 8; fill(w, c + UP * (234 + 30 * m) * k * 1.0 * (1 if m == 0 else 1) + P(math.cos(a), 0, math.sin(a)) * 30 * k, P(math.cos(a), 0, math.sin(a)), UP, (22 * k, 13, 29), W.BLUE if m == 0 else DOOR, "he was tired of it", 446, 1130) if np.linalg.norm(c + UP * (234 + 30 * m) * k) < 1090 else None
    c = P(320, -870, -600); f = W.unit(P(0.7, 0, -0.55)); s = np.cross(UP, f)   # and that one was horrible
    man(w, c, W.unit(UP + f * 0.35), f, HIM, 1.55, ((0.9, 0.7), (0.9, 0.2)), 0.6, hat=HIM, part="all his clothes were too big")
    for m in range(4):
        for i in range(12):
            a = math.tau * (i + 0.5 * (m % 2)) / 12; v = f * math.cos(a) + s * math.sin(a); p = c + UP * (250 - 62 * m) + f * (40 - 10 * m) + v * (74 + 20 * m)
            if np.linalg.norm(p) < 1112 and math.cos(a) < 0.6: fill(w, p, v, UP, (38 + 10 * m, 14, 60), W.BLUE if m == 3 or i % 5 == 0 else DOOR, "all his clothes were too big", 446, 1130)
    for n in range(9):                                                       # and he ran out of the salt
        a = math.tau * n / 9 + 0.4; b = P(-40 + 96 * math.cos(a), -850, -760 + 46 * math.sin(a))
        fill(w, b, UP, P(math.cos(3 * n), 0, math.sin(3 * n)), (30, 30, 34), W.BLUE if n % 2 else GLASS, "he ran out of the salt", 446, 1130)
    for i in range(-14, 15):
        for kk in range(-14, 15):
            p = P(64 * i, -912, 64 * kk)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, X, (59, 18, 59), W.BLUE if (i + kk) % 2 else HIM if i > 0 else DOOR if i < 0 else GLASS, "it was the same house", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was the hairy one", "he was a doctor and he was very nice", "his hands got hairy", "his bones hurt", "he was tired of it", "all his clothes were too big", "he ran out of the salt", "limb", "he made a drink", "it was red and then it was purple and then it was green", "he had got his own door round the back", "the front door had got a bell", "it was the same house")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hairy": eye([840, -60, -1060], [380, -200, -260], 84),
    "two": eye([-60, -520, -1290], [-20, -640, -300], 82),
    "doors": eye([-560, 640, -1000], [40, -80, 100], 102),
}
PARTS = {"nucleus": "Flasks", "membrane": "Spiders", "cytoplasm": ("Bubbles", "even"), "sky": "Downtown"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Frond", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("ViolinBeetle", "Space", 4), ("Zebra", "Mass", 2), ("Aphrodita", "Time", 4), ("Pseudobiceros", "Charge", 4), ("LaceBug", "Space", 4))]
HIVES = []
