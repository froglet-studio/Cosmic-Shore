"""It is a loom and there is something gold on the rug.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hethoughtthatithadcomeback"
SEED = 3315
NAME = "He Thought That It Was His Money and It Was Soft"
DESCRIPTION = "He weaves cloth, all day, and nobody comes. They said that he stole something once and he did not. It was his friend. So he went and lived by a pit full of water, and he can not see very well. And they pay him in gold ones. And he keeps them under the floor, under two bricks, with sand on. And at night he shuts the shutters and he gets them out, and he puts them in heaps, and he puts his hands in them. For fifteen years. And one foggy night he went out for some string, and he did not lock the door, and he came back, and it was only the hole. And he ran to the pub and he shouted. And they looked for a man with earrings. And then it was New Year's Eve and there was snow, and he was stood at the door with it open, and he went stiff. He does that. He does not know that he does it. And when he came back he shut the door, and there was gold on the floor by the fire. It was all shining. And he got down on his knees, and he put his hand out, and it was not hard. It was warm. It was hair. She was two. She had walked in while he was not there. And he said, it is come to me. And he tied her to the loom with a bit of cloth so that she would not fall in the pit, and she cut it. And sixteen years after that the pit went dry."
SUBJECT = "Silas Marner by George Eliot: the lonely weaver at his loom, the hoard of guineas stolen from under the bricks, and Eppie, a golden-haired child asleep on the hearth on New Year's Eve"
ORIGIN = {
    "maker": "a carpenter, for a weaver",
    "today": "it is asleep on the rug",
    "needs": "somebody to talk to",
}
LOOM, LINEN, GOLD = W.TEAMS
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
    for x in (-640, 640):                                                     # he weaves cloth all day and nobody comes
        for z in (-560, 560): [fill(w, P(x + 42 * nx, -860 + 74 * m, z + 42 * nz), P(nx, 0, nz), UP, (80, 16, 70), W.BLUE if m % 7 == 3 else LOOM, "it is a loom", 446, 1130) for m in range(22) for nx, nz in ((1, 0), (-1, 0), (0, 1), (0, -1)) if np.linalg.norm(P(x, -860 + 74 * m, z)) < 1070]
        for y in (-560, 640): [fill(w, P(x + 0 * m, y, -500 + 84 * m), UP, Z, (78, 40, 79), W.BLUE if m % 4 == 0 else LOOM, "it is a loom", 446, 1130) for m in range(13) if 452 < np.linalg.norm(P(x, y, -500 + 84 * m)) < 1080]
    for y, z in ((700, -560), (700, 560), (700, 0), (-600, -600)): [fill(w, P(84 * i, y, z), UP, X, (76, 60, 79), W.BLUE if i % 5 == 0 else GOLD if y == 700 else LOOM, "it is a loom", 446, 1130) for i in range(-7, 8) if np.linalg.norm(P(84 * i, y, z)) < 1090]
    fell = P(0, -470, -620); back = P(0, -60, 800)
    for i in range(-7, 8):                                                    # over and under and over and under
        x = i * 78
        for g in (-1, 1):
            if (i % 2 == 0) == (g > 0) and abs(i) % 2 == 0 and False: continue
            top = P(x, 0, 0) + (UP * (510 if g > 0 else -520)); mids = [P(x + (20 if g > 0 else -20), fell[1], fell[2]), top + X * 20 * g, P(x + 20 * g, back[1], back[2])]
            for a0, b0 in zip(mids, mids[1:]): d = W.unit(b0 - a0); L = np.linalg.norm(b0 - a0); k = max(1, round(L / 88)); [fill(w, a0 + (b0 - a0) * (m + 0.5) / k, W.unit(np.cross(d, X)), d, (13, 13, L / k * 0.9), W.BLUE if g > 0 else LINEN, "over and under", 446, 1130) for m in range(k) if 452 < np.linalg.norm(a0 + (b0 - a0) * (m + 0.5) / k) < 1100]
    for f0, z in enumerate((-70, 70)): [fill(w, P(39 * i, 610 - 46 * m, z), -Z, UP, (13, 13, 42), GOLD if m == 3 else W.BLUE, "over and under", 446, 1130) for i in range(-13, 14) for m in range(4) if np.linalg.norm(P(39 * i, 610 - 46 * m, z)) > 456]
    for r in range(6):                                                        # it was good strong linen
        for i in range(-8, 9): y = -480 - 44 * r; z = -640 - 38 * r + 8 * r * r; fill(w, P(i * 72, y - 22 * r * 0.4, z), P(0, 0.5 + 0.1 * r, -1), X, (52, 26, 67), W.BLUE if (i + r) % 4 == 0 else GOLD if (i - r) % 4 == 0 else LINEN, "it was good strong linen", 446, 1130)
    for m in range(17): [fill(w, P(-600 + 75 * m, -750 + math.sin(b) * 74, -640 + math.cos(b) * 74), P(0, math.sin(b), math.cos(b)), X, (54, 20, 70), W.BLUE if (m + j) % 5 == 0 else LINEN, "it was good strong linen", 446, 1130) for j, b in enumerate([math.tau * z / 8 for z in range(8)])]
    rg = P(-830, -500, -330)                                                  # it was warm and it was hair
    for i in range(-3, 4): [fill(w, rg + P(i * 78, 0, j * 78), UP, X, (74, 20, 74), LINEN if (i + j) % 2 else W.BLUE, "there was something gold on the rug", 446, 1130) for j in range(-3, 3) if np.linalg.norm(rg + P(i * 78, 0, j * 78)) < 1105]
    hd0 = rg + P(120, 96, -30); ball(hd0, 78, W.BLUE, "it was warm and it was hair", 30, 13)
    for n, v in enumerate(W.fibonacci(46)):
        if v[2] < -0.45 and v[1] < 0.5 and v[1] > -0.6: continue
        [fill(w, hd0 + v * (92 + 22 * m) + P(0, -10 * m, 0), W.tangent_pair(v)[0], W.unit(v + P(0.5 * math.sin(n), 0.3, 0)), (30 - 6 * m, 24, 30), GOLD, "it was warm and it was hair", 446, 1130) for m in range(2)]
    tube(w, [rg + P(40, 60, 0), rg + P(-60, 70, 0), rg + P(-170, 54, 0), rg + P(-250, 34, 0)], [54, 66, 56, 30], LINEN, "it was warm and it was hair", 10, 42, lambda t, k: W.BLUE if k % 4 == 0 else LINEN)
    c = P(860, -480, -300); [fill(w, c + P(i * 78, -20, j * 78), UP, X, (74, 24, 74), LOOM if (i + j) % 2 else W.BLUE, "he can not see very well", 446, 1130) for i in range(-1, 3) for j in range(-3, 3)]; sit(w, c, W.unit(P(-0.8, 0, -0.6)), LOOM, 1.9, ((1.8, 0.2), (1.5, 0.5)), "he can not see very well"); hd = c + UP * 420
    for g in (-1, 1): [fill(w, hd + P(-60, 10, 34 * g - 10) + P(-0.3, math.cos(b), math.sin(b)) * 24, P(-1, 0, 0), P(0, -math.sin(b), math.cos(b)), (10, 12, 14), GOLD, "he can not see very well", 446, 1130) for b in [math.tau * j / 7 for j in range(7)]]
    for n in range(5): p = P(-720 + 60 * n, -480 - 0 * n, -500 + 10 * (n % 2)); [disc(p + UP * 24 * m, UP, 36, GOLD, "he puts them in heaps", 26, 18, lambda t: GOLD if t > 0.4 else W.BLUE) for m in range(2 + (n * 3) % 4)] if np.linalg.norm(p) < 1080 else None
    for i in range(-5, 6): [fill(w, P(i * 130, -920, j * 130), UP, X, (122, 22, 122), W.BLUE if (i + j) % 5 == 0 else LOOM if (i + j) % 2 else LINEN, "he keeps them under the floor", 446, 1130) for j in range(-4, 5) if np.linalg.norm(P(i * 130, -920, j * 130)) < 1090 and (i, j) != (1, -4)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was warm and it was hair", "he can not see very well", "he puts them in heaps", "there was something gold on the rug", "over and under", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "child": eye([-1000, -240, -1160], [-640, -440, -200], 72),
    "weaver": eye([1100, -160, -1100], [560, -340, 0], 74),
    "above": eye([-620, 560, -1200], [0, 60, 0], 84),
}
PARTS = {"nucleus": "Spinningwheel", "membrane": "Spillikins", "cytoplasm": ("Coin", "even"), "sky": "Snowfirs"}
FLORA = [
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Frond", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("PeacockSpider", "Space", 4), ("Spoonbill", "Time", 3), ("Casuarius", "Charge", 2), ("Albatross", "Mass", 1), ("Greyhound", "Mass", 4))]
HIVES = []
