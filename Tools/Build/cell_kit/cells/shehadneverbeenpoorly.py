"""It is a pudding and it is ever so nice.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadneverbeenpoorly"
SEED = 3348
NAME = "Everybody Had Said How Good It Was"
DESCRIPTION = "She was a cook, and she was a very good one. And she used to go and work for rich people in the summer, and they loved her. And then they would all get poorly. Not at once. It was after about three weeks. And she would be so kind. She stopped up all night with them and she put flannels on their heads. And then she went and she got another job. And it was seven houses. And a man was working it out, and he was good at drains. And it was not the drains. And it was not the clams. And he said, who did the cooking. And there was a thing that she did on Sundays, and it was ice cream, and it had cut up peaches in it. And if you cook a thing then it kills them, but you do not cook ice cream. And he went to see her in her kitchen, and he said, I need some of your, and he said what of. And she got a big fork. And she chased him down the passage, and out of the gate. And they sent a lady, and they sent five policemen, and they found her in a cupboard, because a bit of her dress was in the door. And she said, I have never been ill in my life. And that was true. That was the trouble with it. And they put her on an island by herself, in a little house, for twenty-six years. And she had a dog."
SUBJECT = "Typhoid Mary, Mary Mallon the healthy carrier cook, New York 1907: peach ice cream, seven families fell ill, the sanitary engineer George Soper chased off with a carving fork, quarantine on North Brother Island"
ORIGIN = {
    "maker": "a very good cook",
    "today": "somebody has asked for some more",
    "needs": "to be boiled first",
}
GLASS, CLOTH, PEACH = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for h in range(8):                                                        # it is a pudding and it is ever so nice
        R = (500, 530, 520, 462, 360, 230, 110, 70)[h]; y = (-60, -150, -240, -330, -410, -480, -540, -600)[h]; k = max(9, round(math.tau * R / 78)); [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a), -0.24 * max(0, h - 1), math.sin(a)), UP + P(math.cos(a), 0, math.sin(a)) * 0.24 * max(0, h - 1), (math.tau * R / k * 0.93, 20, 88), W.BLUE if i % 3 == 0 and h < 6 else GLASS, "it is a pudding", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(R, y, 0)) > 470]
    for r in range(3): R = 540 + 40 * r; k = 40; [fill(w, P(math.cos(a) * R, -30 + 16 * r + 20 * math.cos(8 * a), math.sin(a) * R), UP - P(math.cos(a), 0, math.sin(a)) * 0.4, P(-math.sin(a), 0, math.cos(a)), (40, 18, math.tau * R / k * 0.92), W.BLUE if r == 2 else GLASS, "it is a pudding", 446, 1130) for a in [math.tau * z / k for z in range(k)]]
    for h in range(3): R = (110, 190, 270)[h]; k = round(math.tau * R / 70); [fill(w, P(math.cos(a) * R, -640 - 26 * h, math.sin(a) * R), P(math.cos(a), 1.2, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (76, 22, math.tau * R / k * 0.92), W.BLUE if h == 2 else GLASS, "it is a pudding", 446, 1130) for a in [math.tau * z / k for z in range(k)]]
    for n in range(11):                                                       # and it had cut up peaches in it
        a = math.tau * n / 11 + 0.2; e = P(math.cos(a), 0, math.sin(a)); s = P(-math.sin(a), 0, math.cos(a)); c = e * 610 + UP * (60 + 26 * (n % 2)); tl = 0.4 * math.sin(n * 2)
        for m in range(-3, 4): b = m * 0.34; [fill(w, c + (s * math.sin(b) + (UP * 0.8 + e * 0.6) * math.cos(b)) * (126 - 34 * q) - UP * 40, e * 0.8 - UP * 0.6 if q else s * math.sin(b) + (UP * 0.8 + e * 0.6) * math.cos(b), s * math.cos(b) - (UP * 0.8 + e * 0.6) * math.sin(b), (44, 28 - 5 * abs(m) * 0.8, 40), W.BLUE if q == 2 else PEACH, "cut up peaches", 446, 1130) for q in range(3)]
    for g, tl in ((-1, -0.30), (1, 0.22)):                                    # there was a wafer
        ax = W.unit(P(tl, 1, 0.14)); s = W.unit(P(1, -tl, 0)); b0 = P(g * 230, 440, 80)
        for r in range(6): [fill(w, b0 + ax * (44 + 52 * r) + s * q * 40 * (0.5 + 0.17 * r), -Z, ax, (38 * (0.5 + 0.17 * r), 22, 49), W.BLUE if (r + q) % 2 == 0 else PEACH, "there was a wafer", 446, 1130) for q in (-2, -1, 0, 1, 2) if abs(q) <= 1 + r // 3]
    ball(P(20, 540, -60), 84, PEACH, "cut up peaches", 36, 16, lambda q: W.BLUE if q[1] > 0.8 else PEACH)
    for i in range(150):                                                      # they had all sat down
        a = i * W.GOLDEN; r = 900 * math.sqrt((i + 0.5) / 150); p = P(math.cos(a) * r, -720 - 0.00012 * r * r, math.sin(a) * r * 0.86); 
    for x in range(-11, 12):
        for z in range(-9, 9): p = P(x * 84, -800 - 0.00005 * (x * 84) ** 2, z * 84); r = np.linalg.norm(p); fill(w, p, UP, X, (80, 20, 80), W.BLUE if (x // 2 + z // 2) % 2 else CLOTH, "she did it on Sundays", 446, 1130) if r < 1105 else None
    c = P(-360, -780, -600); f = W.unit(P(0.95, 0, -0.1)); k0 = 1.75; man(w, c, UP, f, CLOTH, k0, ((1.8, 1.5), (0.6, 0.7)), 0.8, part="she got a big fork"); hd = c + UP * 182 * k0      # and she chased him down the passage
    for h in range(5): R = 52 + 22 * h; k = round(math.tau * R / 40); [fill(w, c + P(math.cos(a) * R, 172 - 36 * h, math.sin(a) * R) - f * 6 * h, P(math.cos(a), 0.5, math.sin(a)), UP - P(math.cos(a), 0, math.sin(a)) * 0.5, (37, 13, 39), W.BLUE if P(math.cos(a), 0, math.sin(a)) @ f > 0.5 else CLOTH, "she got a big fork", 446, 1130) for a in [math.tau * z / k for z in range(k)]]
    ball(hd + UP * 34, 60, W.BLUE, "she got a big fork", 28, 12, None, lambda q: q[1] > 0); h1 = c + f * 200 + UP * 330; d = W.unit(P(0.9, -0.1, 0)); rod(h1 - d * 60, h1 + d * 90, 17, PEACH, "she got a big fork", 36); [rod(h1 + d * 100 + UP * g * 26, h1 + d * 200 + UP * g * 26, 13, W.BLUE, "she got a big fork", 34) for g in (-1, 1)]; rod(h1 + d * 98 - UP * 34, h1 + d * 98 + UP * 34, 14, W.BLUE, "she got a big fork", 28)
    c = P(190, -786, -640); man(w, c, UP, P(1, 0, -0.1), GLASS, 1.7, ((1.6, 1.3), (-1.2, 1.4)), 1.1, part="out of the gate"); hd = c + UP * 182 * 1.7; disc(hd + UP * 74 - X * 46, UP + X * 0.5, 52, GLASS, "out of the gate", 26, 12); [fill(w, c + P(-90 - 50 * m, 300 - 60 * m + 20 * (m % 2), 20 * math.sin(m * 2)), P(0.3, 1, 0.2 * m), X, (40, 11, 50), W.BLUE, "out of the gate", 446, 1130) for m in range(3)]
    for n in range(7):                                                        # and then they would all get poorly
        a = math.radians(20 + 23 * n); c = P(math.cos(a) * 840, -790, math.sin(a) * 700); c = c * min(1, 1075 / np.linalg.norm(c)); sit(w, c + UP * 50, P(-c[0], 0, -c[2]), (GLASS, PEACH, CLOTH)[n % 3], 1.6, ((1.4, 0.9), (0.2, 1.4)), "they would all get poorly"); [fill(w, c + UP * (124 * 1.6 + 84) + P(math.cos(b) * 40, 0, math.sin(b) * 40), P(math.cos(b), 0.6, math.sin(b)), P(-math.sin(b), 0, math.cos(b)), (30, 13, 30), W.BLUE, "they would all get poorly", 446, 1130) for b in [math.tau * z / 7 for z in range(7)]]
    sp = P(770, -420, -480); rod(sp + P(60, 230, 60), sp + P(-10, 20, -10), 22, GLASS, "somebody has asked for some more", 46, 4); [fill(w, sp + P(-40, -50, -30) + q * P(74, 34, 56), q, W.tangent_pair(q)[0], (36, 14, 36), W.BLUE if q[1] > 0 else GLASS, "somebody has asked for some more", 446, 1130) for q in W.fibonacci(28) if q[1] < 0.35]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she got a big fork", "out of the gate", "somebody has asked for some more", "there was a wafer", "cut up peaches", "limb", "they would all get poorly")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "chase": eye([-60, -420, -1500], [-60, -600, 0], 66),
    "top": eye([460, 700, -1160], [0, 100, 0], 80),
    "guests": eye([-1060, 40, -1000], [100, -420, 100], 84),
}
PARTS = {"nucleus": "Pollen", "membrane": "Restaurant", "cytoplasm": ("Ladybird", "even"), "sky": "Seaside"}
FLORA = [
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Artichoke", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Space", 4), ("Meleagris", "Charge", 4), ("Goose", "Time", 4), ("Squirrel", "Mass", 3), ("Weevil", "Charge", 3))]
HIVES = []
