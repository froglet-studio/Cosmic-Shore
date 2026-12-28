"""It is a map and there is nothing on it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "themapwasveryeasy"
SEED = 3147
NAME = "Everybody Could Understand the Map"
DESCRIPTION = "They went to look for one and there were ten of them, and all of them began with a B. And there was a baker who could only do wedding cakes, and there was a butcher who could only do beavers. And there was a beaver. So that was awkward. And the captain had only got one idea about sailing and it was to ring his bell. And he had bought a map, and it was a big one, and there was no land on it. There was not one bit. And they were so pleased, because they could all understand it. They said, the other ones have got islands and capes on, but this one is perfect. And it was just blank! And I thought about it, and it was right. If you are in the middle of the sea it is what it looks like. And they looked for it with thimbles, and they looked for it with forks, and they threatened it with a railway share. And you know if you have found one, because it gets up late and it does not get jokes. But some of them are a different sort. And if you find that sort then you just very softly stop. And the baker was up on a rock, and he shouted, it is a, and they never heard the end. And there was not a button or a feather. And children wrote to him to ask him what it was about, and he said that he was very sorry but he did not know. And the butcher and the beaver were friends for always. It was the sums that did it."
SUBJECT = "The Hunting of the Snark by Lewis Carroll, blank map, Bellman, Baker, Butcher and Beaver, Boojum, thimbles"
ORIGIN = {
    "maker": "a captain, and he paid a lot for it",
    "today": "they are all very pleased with it",
    "needs": "a thimble",
}
CREW, MAP, SEA = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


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
    for i in range(-13, 14):                                                 # it is a map and there is nothing on it
        for j in range(-11, 12):
            x, y = 62 * i, 62 * j
            if math.hypot(x, y) < 474:
                continue
            z = 40 + 0.00036 * x * x - 60 * math.sin(y / 330)
            if abs(i) > 11:
                z -= 150 * (abs(i) - 11) ** 1.4 * 0.6
            q = P(x, y, z)
            if np.linalg.norm(q) > 1085:
                continue
            edge = abs(i) == 11 or abs(j) == 10
            fill(w, q, P(-0.0007 * x, 0.18 * math.cos(y / 330), -1), UP, (58, 14, 58), W.BLUE if edge else MAP, "there is nothing on it", 446, 1130)
    for i in range(52):
        a = math.tau * i / 52
        o = P(math.cos(a), math.sin(a), 0)
        fill(w, o * 462 - Z * 60, -Z + o * 0.6, P(-o[1], o[0], 0), (48, 18, 53), W.BLUE if i % 4 else CREW, "there is nothing on it", 446, 1130)
    for k, L in ((0, "N"), (1, "E"), (2, "S"), (3, "W")):
        a = math.pi / 2 - math.tau * k / 4
        o = P(math.cos(a), math.sin(a), 0); t = P(-o[1], o[0], 0)
        for i in range(3):
            fill(w, o * (520 + 38 * i) - Z * 40, -Z, o, (78 - 25 * i, 18, 36), CREW, "it does say north", 446, 1130)
    bc = P(-430, 500, -560)                                                  # it was to ring his bell
    for m in range(6):
        r = 44 + 26 * m ** 0.8 + (18 if m == 5 else 0)
        n = max(8, round(math.tau * r / 38))
        for i in range(n):
            g = math.tau * i / n
            v = P(math.cos(g), 0, math.sin(g))
            fill(w, bc - UP * 38 * m + v * r, v + UP * 0.2, UP, (math.tau * r / n * 0.92, 15, 36), W.BLUE if m == 4 else CREW, "his bell", 446, 1130)
    ball(bc - UP * 236, 34, W.BLUE, "his bell", 22, 13)
    for i in range(6):
        fill(w, bc + UP * (34 + 40 * i), Z, UP, (18, 18, 37), W.BLUE if i % 2 else SEA, "his bell", 446, 1130)
    for i in range(-8, 9):                                                   # they went to look for one
        t = i / 8
        hw = 175 * (1 - abs(t) ** 2.6) + 8
        for j in range(4):
            for e in (-1, 1):
                fill(w, P(72 * i, -800 + 48 * j + 70 * t * t, -560 + e * hw * (0.62 + 0.13 * j)), P(0.6 * t * abs(t), -0.25, e), X + UP * 0.25 * t, (45, 16, 68), W.BLUE if j == 3 else SEA if j == 1 else CREW, "their ship", 446, 1130)
        for e in (-1, 0, 1):
            if hw > 60:
                fill(w, P(72 * i, -770 + 70 * t * t, -560 + e * hw * 0.5), UP, X, (hw * 0.46, 13, 68), CREW, "their ship", 446, 1130)
    for i, (x, z, d, h, up) in enumerate(((-470, -560, CREW, 1, 1.5), (-330, -620, MAP, 0, 0.3), (-190, -520, CREW, 1, 0.9), (-40, -630, SEA, 0, 1.4), (110, -520, MAP, 1, 0.2), (250, -620, CREW, 0, 1.2))):   # there were ten of them
        c = P(x, -740 + 16 * abs(x) / 470, z)
        man(w, c, UP, W.unit(P(-x * 0.4, 0, 1)) if i % 2 else W.unit(P(0.3, 0, -1)), d, 1.25, ((0.7, up), (0.5, 0.2)), 0.15, hat=W.BLUE if h else None, part="there were ten of them")
        s = P(1, 0, 0)
        for m in range(4):
            for e in (-1, 1):
                fill(w, c + UP * (150 - 26 * m) + P(0, 0, e * 46), Z, UP, (74 + 6 * m, 13, 25), W.BLUE if m == 0 else d, "there were ten of them", 446, 1130)
    b = P(410, -700, -600)                                                   # and there was a beaver
    f = W.unit(P(-0.8, 0, -0.5)); s = np.cross(UP, f)
    ball(b + UP * 80, (90, 104, 86), MAP, "there was a beaver", 34, 14)
    ball(b + UP * 200 + f * 34, (62, 56, 62), MAP, "there was a beaver", 30, 13)
    for e in (-1, 1):
        fill(w, b + UP * 176 + f * 98 + s * 11 * e, f, UP, (19, 13, 34), W.BLUE, "there was a beaver", 446, 1130)
        fill(w, b + UP * 224 + f * 84 + s * 30 * e, f, UP, (15, 13, 18), CREW, "there was a beaver", 446, 1130)
        fill(w, b + UP * 252 + s * 46 * e, f, UP, (28, 13, 28), W.BLUE, "there was a beaver", 446, 1130)
    for i in range(4):
        for k in (-1, 0, 1):
            fill(w, b - f * (100 + 38 * i) + s * 34 * k + UP * (12 + 10 * i), UP, f, (31, 16, 35), W.BLUE if (i + k) % 2 else SEA, "there was a beaver", 446, 1130)
    cr = P(760, -780, -160)                                                  # and the baker was up on a rock
    for j in range(13):
        r = 150 - 9 * j
        n = max(5, round(math.tau * r / 82))
        for i in range(n):
            g = math.tau * i / n + 0.7 * j
            v = P(math.cos(g), 0, math.sin(g))
            q = cr + UP * 62 * j + v * r + X * 20 * math.sin(j)
            if np.linalg.norm(q) < 1085:
                fill(w, q, v + UP * 0.3 * math.sin(j + i), UP, (math.tau * r / n * 0.95, 30, 64), W.BLUE if (i + j) % 6 == 0 else SEA, "a rock", 446, 1130)
    man(w, cr + UP * 800 + X * 10 - UP * 0, UP, W.unit(P(-0.9, 0, -0.3)), CREW, 1.15, ((0.4, 1.6), (0.4, 1.6)), 0.3, part="he shouted, it is a")
    for k in range(8):                                                       # and they threatened it with a railway share
        a = -2.6 + 0.30 * k
        c = P(math.cos(a) * 800, -330 + 70 * math.sin(3 * k), math.sin(a) * 700)
        if abs(c[0]) < 520 or np.linalg.norm(c) > 1020:
            continue
        for m in range(3):                                                   # with thimbles
            for i in range(8):
                g = math.tau * i / 8
                v = P(math.cos(g), 0, math.sin(g))
                fill(w, c + UP * 30 * m + v * (42 - 6 * m), v, UP, (28 - 3 * m, 13, 28), W.BLUE if m == 0 else CREW, "with thimbles", 446, 1130)
    for i in range(-16, 17):                                                 # and that is what it looks like
        for k in range(-16, 16):
            x, z = 62 * i, 62 * k
            if abs(x) < 600 and abs(z + 560) < 170:
                continue
            y = -845 + 34 * math.sin(x / 105) * math.cos(z / 140 + x / 300)
            q = P(x, y, z)
            if np.linalg.norm(q) < 1105 and (i + 2 * k) % 6:
                fill(w, q, UP - X * 0.3 * math.cos(x / 105), Z, (58, 13, 58), W.BLUE if y > -822 else SEA, "the middle of the sea", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he shouted, it is a", "there were ten of them", "limb", "there was a beaver", "his bell", "it does say north", "their ship", "with thimbles", "there is nothing on it", "a rock", "the middle of the sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "crew": eye([120, -380, -1200], [-60, -640, -560], 90),
    "rock": eye([260, 160, -1160], [640, -60, -160], 92),
    "back": eye([-420, 460, 980], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Sidecar", "membrane": "Compasses", "cytoplasm": ("Spoon", "even"), "sky": "Pencil"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Elkhorn", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Aurelia", "Time", 4), ("SeaSpider", "Space", 3), ("Enhydra", "Charge", 4), ("Eel", "Charge", 2), ("CombJelly", "Mass", 4))]
HIVES = []
