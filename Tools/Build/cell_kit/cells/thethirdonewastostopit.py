"""It is a hand and it is not a person's one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thethirdonewastostopit"
SEED = 3304
NAME = "It Is a Very Good Idea to Read All of It First"
DESCRIPTION = "It was in a soldier's pocket and it was all dried up, and he threw it on the fire, and the old man got it out again. And it does three wishes for you. And the soldier said, I would not if I were you. The last one that a man did was to be dead. And they did not really want anything. So they had two hundred pounds, for the house. And it moved. It moved in his hand like a snake. And in the morning there was no money, and they laughed about it. And then a man came to the gate, and he went past it three times. And he was from the factory. And he said, your son got caught in the machine. And here is some money because we are sorry. And it was two hundred pounds. And after a week she sat up in bed and she said, the paw. We have only had one. Wish him back. And he did not want to, and he did it. And the candle went out. And it was all quiet, and the stairs creaked. And then there was a knock. And she ran down, and the bolt was too high up, and she got a chair. And he was on the floor in the dark feeling about for it. And he found it. And he did the last one. And there was nobody there. Only the lamp across the road."
SUBJECT = "The Monkey's Paw by W. W. Jacobs: a withered mummified paw that grants three wishes, two hundred pounds, the knocking at the bolted front door and the empty road"
ORIGIN = {
    "maker": "a holy man who wanted to make a point",
    "today": "it has got one left in it",
    "needs": "a drawer with a lock on",
}
PAW, DOOR, NIGHT = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    pc = P(0, -560, 60)                                                       # it is a hand and it is all dried up
    for h in range(15):
        t = h / 14; y = -1060 + 520 * t; R = P(96 + 150 * t ** 1.6 + 14 * math.sin(h * 1.9), 0, 84 + 96 * t ** 1.4 + 10 * math.sin(h * 1.3)); k = max(9, round(math.tau * (R[0] + R[2]) / 2 / 46))
        for i in range(k): a = math.tau * (i + 0.5 * (h % 2)) / k; v = P(math.cos(a), 0, math.sin(a)); p = P(v[0] * R[0], y, 40 + v[2] * R[2]); fill(w, p, v + UP * -0.2, UP, (math.tau * (R[0] + R[2]) / 2 / k * 0.93, 26, 35), W.BLUE if (i * 3 + h) % 10 == 0 else PAW, "it was all dried up", 446, 1130) if np.linalg.norm(p) < 1110 else None
    fing = [(-1.05, -0.35, 1.0), (-0.42, -0.62, 1.12), (0.30, -0.66, 1.08), (0.98, -0.40, 0.94)]
    for n, (x, z, L) in enumerate(fing):                                      # and it moved in his hand like a snake
        az = math.atan2(z * -1, x); out = W.unit(P(x, 0, 0.62)) if n in (0, 3) else W.unit(P(x * 1.1, 0, 0.85)); pts = []
        for m in range(8): th = -1.05 + m * (0.31 if n != 1 else 0.33) * L; R = 520 + 26 * math.sin(m * 2.1); pts.append(out * R * math.cos(th) + UP * R * math.sin(th))
        tube(w, pts, [86, 80, 88, 70, 78, 62, 66, 44], PAW, "and it moved in his hand like a snake", 10, 46, lambda t, k: W.BLUE if k % 6 == 5 else PAW)
        d = W.unit(pts[-1] - pts[-2]); [fill(w, pts[-1] + d * (34 + 38 * m) - out * 13 * m * m, out, d, (46 - 13 * m, 30 - 6 * m, 42), W.BLUE, "and it has got claws", 446, 1130) for m in range(3)]
        for q in range(9): v = W.unit(pts[1 + q % 6] + P(math.sin(q * 3), math.cos(q * 5), math.sin(q * 7)) * 90); fill(w, pts[1 + q % 6] + (v * 112), W.tangent_pair(v)[0], v, (10, 10, 62), PAW, "it was all dried up", 446, 1130)
    tube(w, [P(200, -600, -60), P(420, -480, -210), P(500, -300, -330), P(440, -130, -420)], [84, 78, 64, 44], PAW, "and it moved in his hand like a snake", 10, 46, lambda t, k: W.BLUE if k % 6 == 5 else PAW)
    [fill(w, P(420 - 18 * m, -90 + 36 * m, -434 - 8 * m), -Z, UP, (42 - 11 * m, 28, 40), W.BLUE, "and it has got claws", 446, 1130) for m in range(3)]
    dc = P(-690, -160, -140); dn = W.unit(P(0.62, 0, -0.78)); dx = np.cross(UP, dn)     # and then there was a knock
    for i in range(-3, 4):
        for j in range(-6, 7): fill(w, dc + dx * i * 58 + UP * j * 72, dn, UP, (54, 40, 67), NIGHT if j == 5 and abs(i) < 3 else W.BLUE if (i in (-2, 2) and j in (-4, 0, 3)) or (abs(i) == 1 and j in (-1, 2)) else DOOR, "and then there was a knock", 446, 1130)
    for g in (-1, 1): [fill(w, dc + dx * g * 236 + UP * j * 72, dn, UP, (56, 76, 68), NIGHT if j % 4 else W.BLUE, "and then there was a knock", 446, 1130) for j in range(-6, 8)]
    [fill(w, dc + dx * i * 62 + UP * 508, dn, dx, (68, 84, 58), NIGHT, "and then there was a knock", 446, 1130) for i in range(-4, 5)]
    [fill(w, dc + dx * (-150 + 40 * m) + UP * 396 + dn * 44, dn, dx, (24, 28, 38), W.BLUE if m < 5 else PAW, "the bolt was too high up", 446, 1130) for m in range(7)]
    for r in range(3): [fill(w, dc + UP * 100 + dn * (60 + 74 * r) + (dx * math.cos(a) + UP * math.sin(a)) * (84 + 66 * r), dx * math.cos(a) + UP * math.sin(a), dn, (math.tau * (84 + 66 * r) / 16 * 0.55, 13, 26), W.BLUE, "and then there was a knock", 446, 1130) for a in [math.tau * j / 16 for j in range(16)]]
    ch = dc + dn * 170 + dx * 60 - UP * 440; [fill(w, ch + dx * 40 * a + dn * 40 * b + UP * 62, dx, UP, (18, 18, 118), PAW, "and she got a chair", 446, 1130) for a in (-1, 1) for b in (-1, 1)]; [fill(w, ch + dn * 36 * b + UP * 130, UP, dx, (66, 16, 108), PAW, "and she got a chair", 446, 1130) for b in (-1, 1)]
    man(w, ch + UP * 140, UP, -dn, W.BLUE, 1.25, ((2.8, 0.2), (2.4, 0.2)), 0.0, hat=None, part="and she ran down")
    for m in range(9): st = P(-860 + 60 * m, -560 - 34 * m, 300 - 10 * m); [fill(w, st + P(0, 0, 70 * q), UP, Z, (84, 60, 66), W.BLUE if m % 3 == 0 else DOOR, "and the stairs creaked", 446, 1130) for q in range(-2, 3) if np.linalg.norm(st + P(0, 0, 70 * q)) < 1090]
    lp = P(760, -560, -260)                                                   # only the lamp across the road
    for m in range(15): [fill(w, lp + UP * 70 * m + P(math.cos(a), 0, math.sin(a)) * (30 if m else 54), P(math.cos(a), 0, math.sin(a)), UP, (30 if m else 54, 14, 66), W.BLUE if m in (1, 9) else NIGHT, "only the lamp across the road", 446, 1130) for a in [math.tau * j / 6 for j in range(6)] if np.linalg.norm(lp + UP * 70 * m) < 1090]
    lt = lp + UP * 1080 * 0.0 + P(-60, 860, -30); lt = P(690, 420, -270)
    for a in [math.tau * j / 6 for j in range(6)]: v = P(math.cos(a), 0, math.sin(a)); [fill(w, lt + v * (96 + 26 * m) + UP * (-70 + 70 * m), v - UP * 0.35, UP, (84 + 24 * m, 14, 64), W.BLUE, "only the lamp across the road", 446, 1130) for m in range(3)]; [fill(w, lt + v * (150 - 56 * m) + UP * (156 + 30 * m), v * 0.5 + UP, v, (130 - 50 * m, 22, 56), NIGHT, "only the lamp across the road", 446, 1130) for m in range(3)]
    for i in range(170):                                                      # and there was nobody there
        a = i * W.GOLDEN; r = 940 * math.sqrt((i + 0.5) / 170); p = P(math.cos(a) * r, -850 + 14 * math.sin(i), math.sin(a) * r)
        if math.hypot(p[0], p[2] - 40) > 170 and np.linalg.norm(p) < 1098: fill(w, p, UP, P(math.cos(a), 0, math.sin(a)), (78, 20, 74), W.BLUE if i % 7 == 0 else DOOR if p[0] < -100 else NIGHT, "and there was nobody there", 446, 1130)
    man(w, P(330, -830, -560), UP, W.unit(P(-0.9, 0, -0.2)), DOOR, 1.35, ((1.2, 0.3), (0.9, 0.7)), 0.2, hat=None, part="and he did the last one")
    for n in range(12): p = P(60 + 30 * (n % 4), -820 + 13 * (n // 4) * 2, -690 + 24 * (n % 3)); disc(p, UP, 22, W.BLUE if n % 3 else PAW, "two hundred pounds", 18, 16)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and it has got claws", "the bolt was too high up", "and she got a chair", "and she ran down", "and he did the last one", "and it moved in his hand like a snake", "two hundred pounds", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "door": eye([-240, 80, -1240], [-420, -60, 0], 82),
    "lamp": eye([1060, 240, -620], [240, -40, 0], 84),
    "under": eye([420, -760, -940], [0, -240, 0], 92),
}
PARTS = {"nucleus": "Campfires", "membrane": "Casements", "cytoplasm": ("Coin", "even"), "sky": "Headstones"}
FLORA = [
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Dahlia", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hedgehog", "Space", 2), ("Lemur", "Mass", 3), ("MoonMoth", "Charge", 4), ("StarMole", "Time", 4), ("Tarsier", "Space", 4))]
HIVES = []
