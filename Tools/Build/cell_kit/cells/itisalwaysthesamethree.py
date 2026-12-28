"""She has got three questions and nobody has ever got past the second one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisalwaysthesamethree"
SEED = 3285
NAME = "Nobody Is Allowed to Go to Sleep"
DESCRIPTION = "She was a princess and she did not want to get married, not to anybody, ever. So she had three riddles. And if you got them right, then you could marry her, and if you got one wrong, they cut your head off. And they put it on a pole. There were quite a lot of poles. And there was a great big gong, and if you wanted a go, you had to hit it three times. And everybody told him not to. There were three men whose whole job was telling him not to. And he hit it. And she said, what is born every night and dies in the morning. And he said, hope. And she said, what is like a flame and it is not a flame. And he said, blood. And she said, what is ice and it sets you on fire. And he said, that is you. And she was furious. So he said, all right, I have got one for you. You have got until the morning to find out what my name is, and then you can cut my head off. And she said, nobody in the whole of Peking is going to bed. And there were people with lanterns running about all night. And he was not even worried. He was singing."
SUBJECT = "Turandot, the opera by Puccini: the ice princess of Peking and her three riddles, the great gong, the heads of the suitors on poles, the unknown prince Calaf, Ping Pang and Pong, lanterns, Nessun dorma, the moon"
ORIGIN = {
    "maker": "a princess, who would rather not",
    "today": "it is ten to five in the morning",
    "needs": "anybody who knows his name",
}
NIGHT, ROOF, GONG = W.TEAMS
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
    for ri, R in enumerate((480, 530, 580, 630, 680, 730)):                   # and there was a great big gong
        k = round(math.tau * R / 58)
        for i in range(k): a = math.tau * (i + 0.5 * (ri % 2)) / k; v = P(math.cos(a), math.sin(a), 0); fill(w, v * R + Z * (20 + 16 * math.sin(ri * 1.6)), -Z + v * 0.3 * math.cos(ri * 1.6), v, (math.tau * R / k * 0.94, 24, 46), W.BLUE if ri == 2 else NIGHT if ri == 5 and i % 4 == 0 else GONG, "a great big gong", 446, 1130)
    for i in range(16): a = math.tau * i / 16; v = P(math.cos(a), math.sin(a), 0); [fill(w, v * 605 + P(math.cos(b), math.sin(b), 0) * 17 - Z * 20, -Z, P(-math.sin(b), math.cos(b), 0), (14, 16, 26), ROOF, "a great big gong", 446, 1130) for b in (0, 2.1, 4.2)]
    for g in (-1, 1):                                                         # it was hung up on a gate
        for y in range(-13, 13): [fill(w, P(g * 860 + 42 * math.cos(b), y * 46 + 10, 40 + 42 * math.sin(b)), P(math.cos(b), 0, math.sin(b)), UP, (56, 18, 43), W.BLUE if y % 6 == 0 else ROOF if g > 0 or True else NIGHT, "if you wanted a go you had to hit it", 446, 1130) for b in [math.tau * j / 5 for j in range(5)] if np.linalg.norm(P(g * 900, y * 46 + 10, 40)) < 1095]
        for m in range(8): fill(w, P(g * (330 - 14 * m), 724 - 10 * m + 0 * g, 30), -Z, UP, (18, 18, 40), NIGHT, "if you wanted a go you had to hit it", 446, 1130) if m < 1 else None
    for tier, (y0, half, dep) in enumerate(((770, 720, 230), (930, 420, 170))):       # and the roof turned up at the corners
        for i in range(-10, 11):
            t = i / 10; lift = 95 * abs(t) ** 3
            for s in (-1, 1): [fill(w, P(t * half * (1 - 0.13 * m), y0 + lift + 34 * m, 40 + s * dep * (1 - 0.27 * m) * 0.8), P(0, 1, s * 0.6), P(0, 0.4, -s), (half * 0.094 * (1 - 0.13 * m), 18, 62), GONG if m == 0 else W.BLUE if i % 5 == 0 else (NIGHT, ROOF)[tier], "and the roof turned up at the corners", 446, 1130) for m in range(4) if np.linalg.norm(P(t * half * (1 - 0.13 * m), y0 + lift + 34 * m, 40 + s * dep * 0.8)) < 1100]
    c = P(0, 480, -330); ball(c + UP * 60, (150, 24, 110), GONG, "she was a princess", 40, 18); man(w, c + UP * 84, UP, -Z, NIGHT, 1.6, ((0.7, 0.4), (0.7, 0.4)), 0.0, hat=GONG, part="she was a princess"); hd = c + UP * (84 + 320)
    for i in range(17): a = math.pi * (0.04 + 0.92 * i / 16); d = P(math.cos(a), math.sin(a), 0.12); [fill(w, hd + d * (62 + 40 * m), -Z, d, (15 + 7 * m, 13, 38), W.BLUE if m == 3 else GONG if i % 2 else ROOF, "not to anybody ever", 446, 1130) for m in range(4)]
    for i in range(19): a = -math.pi * (0.06 + 0.88 * i / 18); [fill(w, c + P(math.cos(a) * (90 + 44 * m), 150 + math.sin(a) * (60 + 40 * m), -30 - 16 * m), -Z + UP * 0.3, P(math.cos(a), math.sin(a), 0), (26 + 7 * m, 14, 42), W.BLUE if m == 2 else NIGHT, "she was a princess", 446, 1130) for m in range(3)]
    for h in range(8):                                                        # and nobody was going to bed
        z = -720 + 62 * h; y = -900 + 46 * h; n = 11 - abs(h - 5) // 2; [fill(w, P((i - (n - 1) / 2) * 88, y, z), UP, X, (62, 46, 84), W.BLUE if (i + h) % 7 == 0 else (ROOF, NIGHT)[h % 2], "nobody in the whole of Peking is going to bed", 446, 1130) for i in range(n) if np.linalg.norm(P((i - (n - 1) / 2) * 88, y, z)) < 1105]
    c = P(430, -790, -480); man(w, c, UP, W.unit(P(-0.5, 0.0, 0.5)), GONG, 1.9, ((2.3, 0.4), (1.9, 0.5)), 0.4, hat=NIGHT, part="and he hit it"); d = W.unit(P(-0.3, 0.75, 0.4)); st = c + P(-60, 440, 40); [fill(w, st + d * 40 * (m - 2), -Z, d, (20, 20, 38), W.BLUE, "and he hit it", 446, 1130) for m in range(5)]; ball(st + d * 150, (62, 56, 62), ROOF, "and he hit it", 30, 14)
    for n in range(3): c = P(-520 + 150 * n, -800 + 24 * n, -500 - 40 * n); man(w, c, UP, W.unit(P(0.8, 0, -0.6)), (NIGHT, GONG, ROOF)[n], 1.25, ((2.4, 0.9), (1.2, 0.4)) if n != 1 else ((1.6, 0.5), (2.5, 0.9)), 0.15, hat=(GONG, NIGHT, W.BLUE)[n], part="there were three men whose whole job was telling him not to")
    for n in range(12):                                                       # and there were quite a lot of poles
        g = 1 if n % 2 else -1; j = n // 2; b = P(g * (560 + 70 * (j % 3)), -760, -420 + 190 * j); L = 9 + 2 * (j % 3)
        if np.linalg.norm(b) > 1080: b = b * 1075 / np.linalg.norm(b)
        [fill(w, b + UP * 44 * m, -Z, UP, (20, 20, 42), W.BLUE if m % 4 == 3 else ROOF, "and there were quite a lot of poles", 446, 1130) for m in range(L)]; t = b + UP * (44 * L + 30); ball(t, (42, 50, 42), NIGHT, "and they put it on a pole", 25, 13); [fill(w, t + P(15 * s, 6, -42), -Z, X, (13, 13, 8), GONG, "and they put it on a pole", 446, 1130) for s in (-1, 1)]; fill(w, t + UP * 62, -Z, UP, (28, 28, 34), GONG if j % 2 else ROOF, "and they put it on a pole", 446, 1130)
    for n in range(26):                                                       # and there were people with lanterns running about all night
        a = n * W.GOLDEN; R = 560 + 500 * ((n * 0.7549) % 1); p = P(math.cos(a) * R, -500 + 1050 * ((n * 0.5698) % 1), 300 + 380 * abs(math.sin(a)))
        if np.linalg.norm(p) > 1030 or np.linalg.norm(p) < 540: continue
        [fill(w, p + P(math.cos(b) * rr, y, math.sin(b) * rr), P(math.cos(b), y * 0.01, math.sin(b)), UP, (rr * 0.98, 13, 32), W.BLUE if y == 0 and k == 0 else GONG if n % 2 else NIGHT, "there were people with lanterns running about all night", 446, 1130) for y, rr in ((-34, 30), (0, 42), (34, 30)) for k, b in enumerate([math.tau * q / 6 for q in range(6)])]; fill(w, p - UP * 74, -Z, UP, (12, 12, 44), ROOF, "there were people with lanterns running about all night", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and he hit it", "she was a princess", "not to anybody ever", "and they put it on a pole", "there were three men whose whole job was telling him not to", "and there were quite a lot of poles", "there were people with lanterns running about all night", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hit": eye([760, -420, -980], [120, -260, 0], 84),
    "her": eye([-360, 760, -1040], [0, 560, 0], 82),
    "three": eye([-820, -560, -860], [-100, -360, 0], 84),
}
PARTS = {"nucleus": "Itsaysdrycleanonly", "membrane": "Heneedstogo", "cytoplasm": ("Lantern", "even"), "sky": "Threeriddles"}
FLORA = [
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PaperLantern", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.3},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Actias", "Time", 4), ("Caligo", "Space", 4), ("Chauliodus", "Charge", 4), ("Anglerfish", "Charge", 2), ("BarnOwl", "Mass", 4))]
HIVES = []
