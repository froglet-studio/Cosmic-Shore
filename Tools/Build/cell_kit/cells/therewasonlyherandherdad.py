"""It is only a small boat and there is only her and her dad.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasonlyherandherdad"
SEED = 3278
NAME = "There Were Nine of Them on the Rock"
DESCRIPTION = "She lived in a lighthouse. It was on a rock and there was not anything else on the rock. And she was twenty two, and she did the lamp when it was her turn. And it was a horrible night, and at about a quarter to five she looked out of her window, and there was a ship, and it was in two halves, and only one of the halves was there. And when it got a bit lighter there was something on the big rock, and it was moving. It was people. And the lifeboat could not come. So her dad said, it takes three men to row that boat, and I have got none. And she had already got her coat on. They had to go the long way round, and it was nearly a mile. And he jumped out on to the rock, and she had to hold the boat there all by herself, with the oars, and it wanted to go everywhere. And they got five the first time and the rest of them the second. And then everybody wanted a bit of her hair. She had to stop, or she would not have had any. And somebody wanted her to be in a circus. And she said, no thank you, I have got the lamp to do."
SUBJECT = "Grace Darling, 1838: the lighthouse keeper's daughter of Longstone on the Farne Islands rowing a coble with her father to the wrecked paddle steamer Forfarshire on Big Harcar rock, rescuing nine survivors"
ORIGIN = {
    "maker": "a lighthouse keeper, for himself and one other",
    "today": "she is on her way back for the rest of them",
    "needs": "three men, usually",
}
SEA, BOAT, ROCK = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    hull = lambda t, a: P(t * 900, -120 + 150 * t ** 4 + (1 - abs(t) ** 2.6) ** 0.5 * -430 * math.cos(a) + 100 * (1 - math.cos(a)) * 0.6, math.sin(a) * 470 * (1 - abs(t) ** 2.4) ** 0.6)
    tl = 0.13; tilt = lambda v: P(v[0] * math.cos(tl) - v[1] * math.sin(tl), v[0] * math.sin(tl) + v[1] * math.cos(tl), v[2])      # it was only a small boat
    for i in range(29):
        t = -0.97 + 1.94 * i / 28
        for j in range(-7, 8):
            a = j / 7 * 1.42; p = hull(t, a); pa = hull(t, a + 0.02) - hull(t, a - 0.02); pt = hull(min(0.99, t + 0.01), a) - hull(max(-0.99, t - 0.01), a)
            if np.linalg.norm(pa) < 1e-3: continue
            n = W.unit(np.cross(pa, pt)); wd = np.linalg.norm(pa) / 0.04 * 1.42 / 7; fill(w, tilt(p), tilt(n), tilt(W.unit(pt)), (max(16, wd * 0.93), 20, 60), W.BLUE if abs(j) == 7 or j % 4 == 0 and i % 6 == 0 else ROCK if abs(j) == 6 else BOAT, "it was only a small boat", 446, 1130)
    for x in (-640, 640): [fill(w, tilt(P(x, -10, z)), UP, Z, (70, 20, 50), W.BLUE, "it was only a small boat", 446, 1130) for z in (-150, -100, -50, 0, 50, 100, 150)]
    for (x, dm, fx, hh, nm) in ((-560, ROCK, 1, W.BLUE, "there is only her and her dad"), (620, SEA, -1, BOAT, "her dad said it takes three men")):
        c = tilt(P(x, 20, -20)); man(w, c, UP, X * fx, dm, 1.7, ((1.35, 0.25), (1.35, 0.25)), 0.25, hat=hh, part=nm)
        for g in (-1, 1):                                                     # with the oars
            a0 = c + P(90 * fx, 215, 40 * g); b0 = P(x + 60 * fx, -480, 760 * g); b0 = b0 * min(1, 1060 / np.linalg.norm(b0)); d = W.unit(b0 - a0); L = np.linalg.norm(b0 - a0); k = int(L / 50); [fill(w, a0 + d * L * (i + 0.5) / k, X, d, (78 if i > k - 5 else 24, 18, 47), W.BLUE if i == k - 5 else ROCK if dm is SEA else SEA, "with the oars", 446, 1130) for i in range(k)]
    hd = tilt(P(-560, 20, -20)) + UP * 345
    for i in range(12): [fill(w, hd + P(-40 - 38 * m, 12 * math.sin(m + i) + 40 - 9 * i, -40 + 8 * i), -Z, X, (14, 13, 36), BOAT if i % 3 else W.BLUE, "everybody wanted a bit of her hair", 446, 1130) for m in range(5)]
    for h in range(11):                                                       # and it wanted to go everywhere
        for i in range(34):
            x = (i - 16.5) * 62; z = (h - 5) * 118; y = -640 + 130 * math.sin(x * 0.0068 + h * 0.9) + 60 * math.sin(x * 0.013 - h * 0.5); p = P(x, y, z); r = np.linalg.norm(p); sl = 130 * 0.0068 * math.cos(x * 0.0068 + h * 0.9)
            if r < 1105: fill(w, p, P(-sl, 1, 0.35), P(1, sl, 0), (100, 20, 57), W.BLUE if math.sin(x * 0.0068 + h * 0.9) > 0.82 else SEA, "it wanted to go everywhere", 446, 1130)
    q = P(700, 420, 330)                                                      # and there was something on the big rock and it was moving
    for i in range(70): v = W.fibonacci(70)[i]; p = q + v * P(270, 170, 180); fill(w, p, v / P(270, 170, 180), W.tangent_pair(v)[0], (66, 26, 66), W.BLUE if i % 9 == 0 else ROCK, "something on the big rock", 446, 1130) if v[1] > -0.8 else None
    for n in range(9): a = math.tau * n / 9; c = q + P(math.cos(a) * 150, 150, math.sin(a) * 100); man(w, c, UP, W.unit(P(-0.6, 0, -0.8)), (SEA, BOAT)[n % 2], 0.62, ((2.4, 0.4), (1.2, 0.5)), 0.1, hat=None, part="there were nine of them on the rock") if np.linalg.norm(c) < 960 else None
    s = P(300, 770, 420)                                                      # it was in two halves and only one of the halves was there
    for i in range(8): [fill(w, s + P(-i * 58 + 60, 90 * abs(u) ** 2 * 2 - 10 * i, u * (110 - 8 * i)), P(0, -1 + abs(u), u), X, (50, 18, 54), W.BLUE if abs(u) > 0.9 else BOAT, "only one of the halves was there", 446, 1130) for u in (-1, -0.5, 0, 0.5, 1)]
    l = P(-560, 330, 520)                                                     # she lived in a lighthouse
    for m in range(9): r = 92 - 5 * m; [fill(w, l + UP * 54 * m + P(math.cos(b), 0, math.sin(b)) * r, P(math.cos(b), 0, math.sin(b)), UP, (r * 0.74, 18, 50), W.BLUE if m % 3 == 2 else BOAT if m < 8 else SEA, "she lived in a lighthouse", 446, 1130) for b in [math.tau * j / 8 for j in range(8)]]
    for g in (-0.10, 0, 0.10): d = W.unit(P(0.95, 0.10 + g, -0.1)); [fill(w, l + UP * 440 + d * (120 + 66 * m), -Z, d, (16 + 5 * m, 12, 58), W.BLUE, "I have got the lamp to do", 446, 1130) for m in range(11)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there is only her and her dad", "everybody wanted a bit of her hair", "her dad said it takes three men", "there were nine of them on the rock", "with the oars", "she lived in a lighthouse", "only one of the halves was there", "it was only a small boat", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([-900, 420, -760], [-300, 180, 0], 82),
    "rock": eye([240, 760, -760], [520, 380, 300], 84),
    "under": eye([420, -760, -760], [0, -160, 0], 92),
}
PARTS = {"nucleus": "Mermaidrock", "membrane": "Buoys", "cytoplasm": ("Backwardsonpurpose", "streams"), "sky": "Heavysea"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 6), ("Crab", "Mass", 3), ("Lantern", "Charge", 3))]
HIVES = []
