"""It is in the river and there are three of them minding it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyweremeanttobeminding"
SEED = 3250
NAME = "They Did Tell Him How You Do It"
DESCRIPTION = "There was some gold and it was at the bottom of a river, on a rock, and when the sun got down there it lit up and the whole of the river went gold. And there were three sisters and they were meant to be looking after it. And mostly they were swimming about. And a dwarf came up out of a crack, and he was all over slime, and he liked them. And they were not nice. One of them said, come on then, up here, and he climbed all the way up and she swam off, and then the next one did it. And they laughed at him. And he said, what is that. And they told him. They just told him. They said, if you made a ring out of that you could be in charge of the entire world, only you cannot, because you have to say that you will never love anybody ever again. And they thought that was really funny. And he looked at the gold. And he looked at them. And he said it. And it went dark, and there are four operas, and it takes fifteen hours to get it back."
SUBJECT = "The Rhinegold by Wagner: the three Rhinemaidens swimming round the shining gold on its rock at the bottom of the Rhine, and Alberich the Nibelung dwarf climbing up to steal it and curse love"
ORIGIN = {
    "maker": "three sisters who thought that it was funny",
    "today": "they are still laughing",
    "needs": "a grown up",
}
RIVER, DWARF, GOLD = W.TEAMS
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
    for i in range(150):                                                     # there was some gold and it was on a rock
        q = W.fibonacci(150)[i]
        if q[2] < -0.42 and math.hypot(q[0], q[1]) < 0.86: continue
        d = W.unit(q + 0.35 * P(math.sin(5 * i), math.sin(3 * i), math.sin(7 * i))); L = 2 + (i * 7) % 4 - (q[1] < -0.3)
        for k in range(L): p = q * 470 + d * (30 + 58 * k); fill(w, p, W.tangent_pair(d)[0], d, (62 - 13 * k, 62 - 13 * k, 57), W.BLUE if k == L - 1 and i % 2 else GOLD, "it lit up and the whole of the river went gold", 446, 1130) if np.linalg.norm(p) > 478 else None
    for m in range(8):                                                       # the rock
        r = 250 + 40 * m + 24 * math.sin(m * 2.1); y = -520 - 56 * m; n = round(math.tau * r / 84)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); rr = r * (1 + 0.12 * math.sin(3 * a + m)); p = v * rr + UP * y
            if 500 < np.linalg.norm(p) < 1112: fill(w, p, v + UP * 0.3 * math.sin(i * 2 + m), UP + P(0.2 * math.sin(i), 0, 0), (math.tau * r / n * 1.02, 44, 60), W.BLUE if (i * 5 + m) % 8 == 0 else GOLD if m == 0 and i % 2 else DWARF, "it was at the bottom of a river, on a rock", 446, 1130)
    def maid(pts, r0, hr, part):                                             # and mostly they were swimming about
        pts = [P(*p) for p in pts]; f = W.unit(pts[0] - pts[1])
        tube(w, pts, [62, 84, 58, 80, 54, 26], RIVER, part, 13, 46, lambda t, g: W.BLUE if g % 6 == 0 or t < 0.55 else RIVER)
        h = pts[0] + f * 84; ball(h, (62, 62, 62), W.BLUE, part, 26, 13); s = W.unit(np.cross(f, UP)); u = np.cross(s, f)
        for g in (-1, 1): 
            fill(w, h + f * 54 + s * 24 * g + u * 12, f, s, (15, 14, 17), DWARF, part, 446, 1130)
            T.limb(w, [pts[0] - f * 20 + s * 60 * g, pts[0] + s * 160 * g + f * 60, pts[0] + s * (110 if g > 0 else 210) * g + f * (230 if g > 0 else 20)], 24, W.BLUE, 36)
        fill(w, h + f * 60 - u * 22, f, s, (15, 14, 32), GOLD, part, 446, 1130)
        for i in range(9):                                                   # her hair goes everywhere
            a = math.pi * (i / 8 - 0.5) * 1.5; o = u * math.cos(a) + s * math.sin(a); q = h + o * 60
            for m in range(8): d = W.unit(-f + o * (0.7 - 0.10 * m) + u * 0.4 * math.sin(m * 0.8 + hr)); fill(w, q, o, d, (34 - 2 * m, 14, 50), W.BLUE if m == 7 else GOLD if hr == 1 else DWARF if hr == 2 else RIVER, part, 446, 1130) if 520 < np.linalg.norm(q) < 1112 else None; q = q + d * 50
        e = pts[-1]; b = W.unit(pts[-1] - pts[-2])
        for g in (-1, 1):
            for m in range(3): fill(w, e + b * (30 + 40 * m) + s * g * (26 + 26 * m), u, b + s * g * 0.6, (52 - 10 * m, 14, 48), W.BLUE if m == 2 else RIVER, part, 446, 1130) if np.linalg.norm(e + b * 130) < 1112 else None
    maid([(-340, 560, -520), (-560, 470, -420), (-740, 300, -280), (-840, 60, -150), (-800, -190, -60), (-680, -380, -30)], 0, 1, "there were three sisters and they were meant to be looking after it")
    maid([(620, 250, -520), (740, 60, -400), (780, -170, -250), (720, -400, -110), (560, -540, 60), (390, -600, 240)], 0, 2, "there were three sisters and they were meant to be looking after it")
    maid([(130, 740, -330), (330, 780, -170), (560, 730, 20), (720, 560, 220), (740, 330, 380), (640, 120, 520)], 0, 3, "there were three sisters and they were meant to be looking after it")
    c = P(-210, -650, -610); f = W.unit(P(0.35, 0.1, 0.9)); man(w, c, W.unit(UP + X * 0.1), W.unit(P(0.3, 0, 0.9)), DWARF, 1.65, ((0.6, 1.5), (0.6, 1.1)), 0.45, hat=None, part="a dwarf came up out of a crack and he was all over slime")      # and he climbed all the way up
    for i in range(11):
        for m in range(4): fill(w, c + P(-50 + 10 * i, 300 - 36 * m - 2 * abs(i - 5), -20 - 14 * m) + P(0, 0, -30), -Z, UP + X * 0.1 * (i - 5), (13, 13, 38), W.BLUE if m == 3 else GOLD if i % 3 == 0 else DWARF, "a dwarf came up out of a crack and he was all over slime", 446, 1130)
    for i in range(-15, 16):                                                 # the river
        for k in range(-15, 16):
            x, z = 66 * i, 66 * k; h = 880 + 30 * math.sin(0.012 * x + 0.008 * z) + 16 * math.sin(0.03 * z); p = P(x, h, z)
            if np.linalg.norm(p) < 1112 and (i * 2 + k * 3) % 7 > 1: fill(w, p, UP - X * 0.36 * math.cos(0.012 * x + 0.008 * z), Z, (62, 18, 62), W.BLUE if (i + k) % 5 == 0 else GOLD if x * x + z * z < 190 ** 2 else RIVER, "when the sun got down there it lit up", 446, 1130)
    for i in range(12):                                                      # when the sun got down there
        a = math.tau * i / 12
        for m in range(4): p = P(math.cos(a) * (120 + 74 * m), 830 - 66 * m, math.sin(a) * (120 + 74 * m) + 0); fill(w, p, P(-math.sin(a), 0, math.cos(a)), P(math.cos(a) * 1.1, -1, math.sin(a) * 1.1), (13, 13, 84), W.BLUE if m % 2 else GOLD, "when the sun got down there it lit up", 446, 1130) if np.linalg.norm(p) > 560 else None
    for n in range(20):                                                      # weed and stones
        a = math.tau * n / 20 + 0.15; b = P(math.cos(a) * 640, -880, math.sin(a) * 640)
        if n % 3 == 0: ball(b, (70, 46, 60), DWARF, "it was at the bottom of a river, on a rock", 34, 15, lambda q: W.BLUE if q[1] > 0.75 else DWARF)
        else:
            for m in range(6): q = b + UP * 58 * m + P(40 * math.sin(m * 0.8 + n), 0, 0); fill(w, q, Z, UP + X * 0.55 * math.cos(m * 0.8 + n), (34 - 4 * m, 14, 58), W.BLUE if m == 5 else RIVER, "it was at the bottom of a river, on a rock", 446, 1130) if np.linalg.norm(q) < 1112 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there were three sisters and they were meant to be looking after it", "a dwarf came up out of a crack and he was all over slime", "limb", "it lit up and the whole of the river went gold", "it was at the bottom of a river, on a rock", "when the sun got down there it lit up")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "dwarf": eye([-300, -300, -1330], [-60, -400, -200], 82),
    "sister": eye([620, 300, -1130], [200, 60, -100], 86),
    "above": eye([-560, 760, 860], [0, 60, 0], 96),
}
PARTS = {"nucleus": "Brassdiver", "membrane": "Hydrodam", "cytoplasm": ("Quietafternoon", "streams"), "sky": "Anglers"}
FLORA = [
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Llareta", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
    {"species": "DesertRose", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Podiceps", "Space", 4), ("Salamander", "Charge", 4), ("Macrochelys", "Mass", 4), ("Swan", "Mass", 3), ("Betta", "Time", 4))]
HIVES = []
