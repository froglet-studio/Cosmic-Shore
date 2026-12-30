"""It is a hole in a mountain and there are two people making it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hetookonelotherestwastheengine"
SEED = 3368
NAME = "It Stopped for a Lie Down"
DESCRIPTION = "They were putting a railway in, and there was a mountain, and it would not move. So you had one man who held a spike and he turned it round, and you had another man who hit it. And the one who held it had to be very sure of the other one. And he was the best that there was. He had a hammer in each hand. And he used to sing, and it went down on the end of every line. And a man came with an engine, in a crate, and it was all steam, and he said, that will do the work of twenty, and it will not want any dinner. And the boss had a think. And he said to the boss, a man is only a man, but before I let that thing beat me I will have a race with it. And they lined up, and it was him on the right and that on the left. And it went chuff, and it shook all of the dust down. And you could not see him, you could only see the hammers. And they were red and then they were white. And his mate said, there is a storm coming. And he said, that is only me. And the engine got a stone stuck, and it had to stop. And they blew the whistle, and they got the tape out. And the engine had done nine foot. And he had done fourteen. And everybody threw their hats up. And he put them both down, very careful, next to each other. And he said, I think that I will just sit down."
SUBJECT = "John Henry the steel driving man, American folk ballad: hammer in each hand races the steam drill through Big Bend Tunnel, the shaker holding the steel, Captain, Polly Ann, railroad."
ORIGIN = {
    "maker": "somebody who sings while he does it",
    "today": "there is dust coming down",
    "needs": "fourteen foot",
}
ROCK, STEEL, FIRE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    for i in range(560):                                                      # there was a mountain and it would not move
        t = (i + 0.5) / 560; a = i * W.GOLDEN; r = 480 + 520 * ((i * 0.7549) % 1) ** 0.8; x, y = math.cos(a) * r, math.sin(a) * r; top = 760 - 0.62 * abs(x) + 60 * math.sin(x * 0.011)
        if y > top or y < -560 or math.hypot(x, y) < 560: continue
        z = -90 + 250 * (r - 480) / 520 + 60 * math.sin(i * 1.7); p = P(x, y, z); n = P(math.cos(a) * 0.4 + 0.5 * math.sin(i * 2.1), math.sin(a) * 0.4 + 0.5 * math.cos(i * 1.3), -1); fill(w, p, n, P(math.cos(i), math.sin(i), 0.2), (128, 15, 112), W.BLUE if i % 8 == 0 else ROCK, "there was a mountain", 446, 1130) if np.linalg.norm(p) < 1090 else None
    for i in range(24):                                                       # they were putting a railway in
        a = math.radians(-28 + 236 * i / 23); v = P(math.cos(a), math.sin(a), 0); [fill(w, v * 508 + Z * (-190 + 110 * m), v, P(-v[1], v[0], 0), (100, 50, 78), W.BLUE if (i + m) % 4 == 0 else STEEL if i % 2 else ROCK, "a hole in a mountain", 446, 1130) for m in range(3)]
    fl = -600
    for g in (-1, 1): [fill(w, P(g * 130, fl + 34, -760 + 78 * m), UP, Z, (30, 30, 74), STEEL if m % 4 else W.BLUE, "they were putting a railway in", 446, 1130) for m in range(14)]
    for m in range(14): fill(w, P(0, fl - 2, -760 + 78 * m), UP, X, (44, 26, 400), FIRE if m % 2 else ROCK, "they were putting a railway in", 446, 1130)
    for i in range(200): a = i * W.GOLDEN; r = 900 * math.sqrt((i + 0.5) / 200); p = P(math.cos(a) * r, fl - 44 - 0.00012 * r * r, math.sin(a) * r - 60); fill(w, p, UP + P(0.3 * math.sin(i * 3), 0, 0.3 * math.cos(i * 2)), X, (82, 11, 88), W.BLUE if i % 6 == 0 else ROCK, "they shook all of the dust down", 446, 1130) if np.linalg.norm(p) < 1105 else None
    c = P(440, fl, -520); k0 = 2.75; man(w, c, UP, P(-0.75, 0, 0.55), FIRE, k0, ((0.1, 0.1), (0.1, 0.1)), 0.7, part="he had a hammer in each hand"); hd = c + UP * 182 * k0      # and he had a hammer in each hand
    for h in range(5): R = 78 + (18 if h == 1 else 8 * h * 0.5); k = 13; [fill(w, c + UP * (384 - 46 * h) + P(math.cos(a) * R * 1.15, 0, math.sin(a) * R), P(math.cos(a), 0.15, math.sin(a)), UP, (math.tau * R / k * 1.05, 20, 44), W.BLUE if h == 4 else ROCK if abs(math.sin(a)) < 0.3 and h else FIRE, "he had a hammer in each hand", 446, 1130) for a in [math.tau * z / k for z in range(k)]]
    for sh, el, hn, d in ((c + P(-90, 370, -40), c + P(-190, 450, -70), c + P(-170, 600, -60), W.unit(P(-0.75, 0.62, 0.1))), (c + P(110, 370, 30), c + P(230, 420, 0), c + P(300, 560, -10), W.unit(P(0.5, 0.85, 0.05)))): tube(w, [sh, el, hn], [44, 38, 32], FIRE, "he had a hammer in each hand", 8, 40, lambda t, k: W.BLUE if t > 0.85 else FIRE); rod(hn - d * 90, hn + d * 230, 24, W.BLUE, "you could only see the hammers", 48); e = W.unit(np.cross(d, Z)); [fill(w, hn + d * 250 + e * 52 * q + Z * 30 * s, Z * s, e, (76, 50, 49), W.BLUE if abs(q) == 2 else STEEL, "you could only see the hammers", 446, 1130) for q in (-2, -1, 0, 1, 2) for s in (-1, 1)]
    c = P(130, fl + 20, -330); sit(w, c + P(70, 0, -260), P(-0.3, 0, 1), STEEL, 1.5, ((1.4, 0.3), (1.4, 0.2)), "the one who held it"); rod(P(150, fl + 150, -500), P(-30, fl + 200, -330), 22, W.BLUE, "the one who held it", 44)
    b0 = P(-520, fl + 230, -480); ax = W.unit(P(0.42, 0.02, 0.62)); s = W.unit(np.cross(UP, ax)); u = np.cross(ax, s)      # and it went chuff
    for m in range(-3, 4): [fill(w, b0 + ax * 82 * m + (s * math.cos(a) + u * math.sin(a)) * 150, s * math.cos(a) + u * math.sin(a), ax, (62, 24, 78), W.BLUE if m in (-3, 1) else FIRE if m == 3 else STEEL, "and it went chuff", 446, 1130) for a in [math.tau * z / 14 for z in range(14)]]
    for e in (-1, 1): disc(b0 + ax * 292 * e, ax * e, 140, STEEL, "and it went chuff", 46, 16, lambda t: FIRE if t < 0.4 else W.BLUE if t < 0.7 else STEEL)
    for m in range(5): [fill(w, b0 - ax * 150 + UP * (190 + 56 * m) + P(math.cos(a), 0, math.sin(a)) * (48 + 9 * m), P(math.cos(a), 0, math.sin(a)), UP, (40 + 7 * m, 16, 52), W.BLUE if m == 4 else STEEL, "and it went chuff", 446, 1130) for a in [math.tau * z / 8 for z in range(8)]]
    for n in range(8): p = b0 - ax * 150 + UP * (500 + 70 * n) + X * (-26 * n + 30 * math.sin(n * 2)); ball(p, 50 + 8 * n, W.BLUE, "it was all steam", 34, 12) if np.linalg.norm(p) < 1020 and np.linalg.norm(p) > 540 else None
    for g in (-1, 1): [fill(w, b0 + s * g * 176 - UP * 150 - ax * 150 * (2 * q - 1) + (ax * math.cos(a) + UP * math.sin(a)) * 84, ax * math.cos(a) + UP * math.sin(a), s, (24, 22, 40), W.BLUE if i % 3 == 0 else FIRE, "and it went chuff", 446, 1130) for q in (0, 1) for i, a in enumerate([math.tau * z / 12 for z in range(12)])]
    for q in range(2): rod(b0 + ax * 300 - UP * 60 * (2 * q - 1), b0 + ax * 520 - UP * 40 * (2 * q - 1), 30, STEEL, "nine foot", 50, 3)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "you could only see the hammers", "the one who held it", "he had a hammer in each hand", "limb", "nine foot", "it was all steam", "and it went chuff")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([260, -160, -1560], [260, -200, 0], 64),
    "engine": eye([-1100, 60, -1080], [-200, -260, 0], 78),
    "above": eye([420, 700, -1160], [0, -160, 0], 84),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Signals", "cytoplasm": ("Mallet", "even"), "sky": "Coal"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lantern", "Charge", 4), ("Beetle", "Mass", 4))]
HIVES = []
