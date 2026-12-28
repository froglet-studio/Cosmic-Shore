"""It is ours, and that is their bottle.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theytookdowntheflagandtheyfoldeditupnicely"
SEED = 3906
NAME = "They Had a War and You Had to Leave a Bottle"
DESCRIPTION = "It is a rock and there is not anything on it. And it is right in the middle, and Canada said that it was theirs, and Denmark said that it was theirs. And there was not a tree, and there was not even a rabbit. And some of them came in a boat and they put a flag up, and they left a bottle, and there was a note, and it said welcome to Canada. And then the other ones came, and they took the flag down and they folded it up. And they drank it. And they put their own flag up, and a different bottle, and it said welcome to the Danish island. And they did it for forty years. And nobody was hurt, only a bit in the morning. And then they said, shall we cut it in half. And so there is a line now down a rock."
SUBJECT = "The Whisky War over Hans Island between Canada and Denmark, 1984 to 2022, flags, Canadian whisky and Danish schnapps, rock split in half"
ORIGIN = {
    "maker": "some soldiers, they have only come to do the flag",
    "today": "welcome to our island, it is ours",
    "needs": "a bottle, there is a note on it",
}
ROCK, CANADA, DENMARK = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it is a rock and they have cut it in half, and the core is in the crack
    for r in range(13):
        ph = -1.18 + 0.2 * r; k = max(6, round(math.tau * 640 * math.cos(ph) / 104))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a) * math.cos(ph), math.sin(ph), math.sin(a) * math.cos(ph)); e = 1 if d[0] > 0 else -1; j1 = math.sin(n * 2.3 + r * 1.7); R = 560 + 34 * j1 + 60 * math.sin(3 * a + r * 0.6); q = P(d[0] * R + e * 95, d[1] * R * 0.80 + 26 * e, d[2] * R)
            if abs(d[0]) < 0.40 + 0.05 * math.sin(r * 2.1) or np.linalg.norm(q) < 470 or np.linalg.norm(q) > 1080: continue
            fill(w, q, W.unit(d + P(0.22 * j1, 0.2 * math.sin(n + r), 0.22 * math.cos(n * 1.9))), W.unit(P(-d[2], 0.2 * j1, d[0])), (100, 20, 100), W.BLUE if (2 * n + 3 * r) % 7 == 0 else (CANADA if e < 0 else DENMARK) if (n + r) % 6 == 0 else ROCK, "it is only a rock and there is not a tree on it", 446, 1130)
    # that is the line, it goes down the middle
    for i in range(26): b = math.tau * i / 26; q = P(0, math.sin(b) * 500, -math.cos(b) * 500); [fill(w, q + P(e * 26, 0, 0), W.unit(q), P(0, math.cos(b), math.sin(b)), (30, 17, 62), CANADA if e < 0 else DENMARK, "there is a line now and it goes down a rock", 446, 1130) for e in (-1, 1) if i % 2 == 0]
    # there are two flags, and each of them folds up the other one
    for e in (-1, 1):
        C = CANADA if e < 0 else DENMARK; p0 = P(e * 330, 430, -120); part = "it said welcome to Canada" if e < 0 else "it said welcome to the Danish island"
        [fill(w, p0 + UP * 60 * m, Z, UP, (19, 19, 55), W.BLUE if m % 2 else ROCK, part, 446, 1130) for m in range(10) if np.linalg.norm(p0 + UP * 60 * m) < 1090]
        for i in range(7):
            for r in range(5): q = p0 + P(e * (38 + 54 * i), 330 + 50 * r - 4 * i, 26 * math.sin(i * 0.9)); mark = (i in (0, 6) or (i, r) in ((3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (2, 2), (4, 2), (2, 3), (4, 3))) if e < 0 else not (i == 2 or r == 2); (fill(w, q, W.unit(P(0.25 * math.cos(i * 0.9), 0, -1)), X, (46, 11, 50), C if mark else W.BLUE, part, 446, 1130) if np.linalg.norm(q) < 1090 else None)
        c = P(e * 215, 420, -330); [fill(w, c + UP * (26 + 50 * m) + P(math.cos(b), 0, math.sin(b)) * (54, 54, 46, 20, 22)[m], P(math.cos(b), 0, math.sin(b)), UP, ((54, 54, 46, 20, 22)[m] * 0.86, 13, 46), W.BLUE if m == 1 else C, "and they drank it", 446, 1130) for m in range(5) for b in [math.tau * n / 8 for n in range(8)]]
        for i in range(3): c = P(e * (470 + 95 * i), 330 - 95 * i, -420 + 70 * i); f = W.unit(P(-e, 0, -0.5)); part2 = "they folded it up very nicely"; man(w, c, UP, f, C, 1.15, ((0.9, 1.0), (0.9, 1.1)) if i == 0 else ((0.5, 2.4), (0.4, 0.4)), 0.15, part=part2); hd(c + UP * 225, 35, f, W.BLUE, ROCK, part2, i == 1); [fill(w, c + P(math.cos(b), 0, math.sin(b)) * 40 - UP * 12, UP, P(math.cos(b), 0, math.sin(b)), (44, 15, 56), W.BLUE if n % 3 == 0 else ROCK, "it is only a rock and there is not a tree on it", 446, 1130) for n in range(6) for b in [math.tau * n / 6]]
    # there is the sea and there is some ice in it and they have each got a boat
    for r in range(9): R = 60 + 94 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, W.unit(P(0.18 * math.sin(4 * a + r), 1, 0.18 * math.cos(3 * a + r))), P(-math.sin(a), 0, math.cos(a)), (86, 11, math.tau * R / k * 0.9), W.BLUE if (n + 2 * r) % 5 < 2 else CANADA if math.cos(a) < 0 else DENMARK, "it is right in the middle of the sea", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, -760 + 14 * math.sin(4 * a + r), math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for e in (-1, 1): c = P(e * 420, -730, -640); f = P(e, 0, 0); C = CANADA if e < 0 else DENMARK; [fill(w, c + f * 62 * (i - 2.5) + Z * g * (58 - 5 * abs(i - 2.5) ** 1.5) + UP * (22 + 40 * m), W.unit(Z * g - UP * 0.3), X, (38, 14, 58), W.BLUE if m and i % 2 else C, "you have to come in a boat", 446, 1130) for m in range(2) for i in range(6) for g in (-1, 1)]; [fill(w, c + UP * (130 + 46 * m) - f * 30, UP, X, (70 - 22 * m, 38, 110 - 40 * m), W.BLUE if m == 1 else C, "you have to come in a boat", 446, 1130) for m in range(3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it said welcome to Canada", "it said welcome to the Danish island", "they folded it up very nicely", "and they drank it", "you have to come in a boat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "rock": eye([0, 200, -1950], [0, 60, 0], 66),
    "flags": eye([-350, 850, -1600], [-60, 640, -200], 50),
    "sea": eye([600, -300, -1750], [100, -640, -500], 50),
}
PARTS = {"nucleus": "Lightship", "membrane": "Buoys", "cytoplasm": ("Snowflake", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cooksonia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.43},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "Bladderwrack", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Octopus", "Time", 4), ("Pagurus", "Charge", 4), ("Aurelia", "Mass", 4), ("Chimaera", "Space", 4), ("EagleRay", "Charge", 2))]
HIVES = []
