"""It is a ribbon and it is holding something that no chain could.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "somebodysfootsteps"
SEED = 3124
NAME = "It Was Made Out of a Cat Walking"
DESCRIPTION = "He was a wolf, and he was only little when they got him, and only one of them dared to feed him. And he got bigger every day. And they got a chain, and they said, you are so strong, can you break this? And he did. And they got another one, it was twice as thick, and he did. And so they went and asked the dwarfs. And they made a ribbon. And it had six things in it, and it was the noise a cat makes when it walks, and a lady's beard. And the roots of a mountain, and the breath of a fish, and I forget. And the spit of a bird. And that is why there are not any now, because they got used up. And it was as soft as anything. And he looked at it and he was not stupid. He said, if that is only a ribbon then there is no point me breaking it. And if it is a trick then you will not let me out. So one of you has to put your hand in my mouth. And they all looked at each other. And the one who used to feed him put his hand in. And he pulled, and he pulled, and it just got tighter. And everybody laughed. All of them laughed except for one. And I think about that a lot, because he knew. He put it in there and he knew. And you can not see what is holding him. If you go right up to it and you listen, there is not anything there. It is just that nobody has ever heard a cat walk."
SUBJECT = "Fenrir bound with the ribbon Gleipnir, Tyr's hand, Norse myth, six impossible things, cat's footfall"
ORIGIN = {
    "maker": "dwarfs, out of six things that there are none of now",
    "today": "it just gets tighter",
    "needs": "one of them to be brave, and one of them was",
}
WOLF, GODS, RIBBON = W.TEAMS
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
    for i, q in enumerate(W.fibonacci(430)):                                 # he was a wolf
        if q[2] < -0.50 and abs(q[0]) < 0.75 and abs(q[1]) < 0.75:
            continue
        fill(w, q * P(545, 520, 590), q, -UP + q * q[1] - Z * 0.3, (56, 14, 84), W.BLUE if q[1] < -0.55 or i % 13 == 0 else WOLF, "he was a wolf", 446, 1130)
    for i in range(40):
        a = math.tau * i / 40
        o = P(math.cos(a), math.sin(a), 0)
        fill(w, o * 500 - Z * 250, o * 0.7 - Z, o, (66, 14, 96), W.BLUE if i % 2 else WOLF, "he was a wolf", 446, 1130)
    for e in (-1, 1):
        tube(w, [P(330 * e, -280, -330), P(400 * e, -480, -430), P(380 * e, -690, -440), P(380 * e, -820, -470)], [122, 92, 72, 66], WOLF, "his legs", 11, 50, lambda t, g: W.BLUE if t > 2.5 else WOLF)
        tube(w, [P(560 * e, -330, 250), P(720 * e, -540, 60), P(700 * e, -760, 60)], [150, 132, 92], WOLF, "his legs", 12, 52, lambda t, g: W.BLUE if t > 1.6 else WOLF)
        for k in range(-1, 2):
            ball(P(380 * e + 46 * k, -850, -540), (30, 34, 62), W.BLUE, "his legs", 28, 12)
    h = P(110, 470, -560)
    f = W.unit(P(-0.90, -0.20, -0.36)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    tube(w, [P(120, 560, -60), P(150, 600, -260), h + u * 20 - f * 30], [190, 160, 134], WOLF, "his neck", 15, 46, lambda t, g: W.BLUE if int(t * 5) % 4 == 3 else WOLF)
    ball(h, (150, 126, 140), WOLF, "his face", 40, 14)
    for e, tl in ((1, 0.12), (-1, -0.40)):
        d = W.unit(f + u * tl)
        for m in range(8):
            wd = 84 - 6 * m
            for i in (-1, 0, 1):
                fill(w, h + d * (124 + 34 * m) + u * 14 * e + s * i * wd * 0.64, u * e + s * 0.6 * i, d, (wd * 0.63, 22, 32), WOLF if i else W.BLUE, "his face", 446, 1130)
            if m > 1:
                for i in (-1, 1):
                    fill(w, h + d * (124 + 34 * m) + s * i * wd * 0.62 - u * 14 * e, s, u, (14, 13, 34), W.BLUE, "his teeth", 446, 1130)
    for e in (-1, 1):
        n = W.unit(f * 0.55 + s * e * 0.68 + u * 0.46)
        for m in range(2):
            fill(w, h + n * (146 + 13 * m), n, f + u * 0.3, ((34, 16)[m], 12, (60, 18)[m]), (RIBBON, W.BLUE)[m], "his face", 446, 1130)
        for m in range(4):
            fill(w, h - f * (30 + 12 * m) + s * e * (82 + 5 * m) + u * (126 + 40 * m), f, u - f * 0.3, (96 - 22 * m, 24, 42), WOLF if m != 1 else W.BLUE, "his face", 446, 1130)
    N = 230                                                                  # it was as soft as anything
    for i in range(N):
        t = i / (N - 1)
        a = 5.2 * math.tau * t - 0.6
        y = -560 + 1010 * t
        r = 200 + 520 * math.sqrt(max(0, 1 - ((y + 60) / 720) ** 2))
        q = P(r * 0.93 * math.cos(a), y + 60 * math.sin(a + 1), r * math.sin(a))
        d = P(-math.sin(a), 0.10 + 0.08 * math.cos(a + 1), math.cos(a))
        L = r * 5.2 * math.tau / N
        o = W.unit(P(math.cos(a), 0, math.sin(a)))
        if abs(q[0]) < 250 and abs(q[1]) < 260 and q[2] < -300 and i % 1 == 0 and abs(y) < 100:
            pass
        for h2 in (-1, 1):
            fill(w, q + UP * 23 * h2 + o * 14, o, d, (42, 12, L * 0.92), W.BLUE if h2 > 0 and i % 5 == 0 else RIBBON, "it is a ribbon", 446, 1130)
    for k in range(2):
        for i in range(10):
            a = 0.5 * i
            q = P(560 + 28 * i, -600 - 14 * i + 40 * math.sin(a + k * 2), -440 - 26 * i + 70 * k)
            fill(w, q, UP + X * 0.5 * math.cos(a + 2 * k), P(1, 1.0 * math.cos(a + 2 * k), -0.8), (62, 11, 44), RIBBON if i % 4 else W.BLUE, "it is a ribbon", 446, 1130)
    c = P(-560, -420, -640)                                                  # and he knew
    f2 = W.unit(P(0.9, 0, 0.1))
    man(w, c, UP, f2, GODS, 2.7, ((0.95, 1.18), (0.2, 0.05)), 0.3, part="only one of them dared")
    s2 = np.cross(UP, f2)
    hd = c + UP * 2.7 * 184
    for m in range(5):
        for i in range(-2, 3):
            fill(w, hd + f2 * (78 - 7 * m) + s2 * 22 * i - UP * (34 + 25 * m), f2, UP, (20, 12, 28), W.BLUE if (i + m) % 3 == 0 else GODS, "only one of them dared", 446, 1130)
    for m in range(7):
        for i in range(-2, 3):
            fill(w, c - f2 * (86 + 11 * m) + s2 * 38 * i + UP * (370 - 46 * m), f2, UP + f2 * 0.2, (36, 12, 44), RIBBON if m == 6 else (W.BLUE if i == 0 else GODS), "only one of them dared", 446, 1130)
    for i in range(5):
        for j in range(4 - i // 2):
            a = math.tau * j / 4
            fill(w, c + P(70 * math.cos(a), -40 - 74 * i, 70 * math.sin(a)), P(math.cos(a), 0.2, math.sin(a)), UP, (110, 50, 70), W.BLUE if i % 2 else GODS, "a rock", 446, 1130)
    for k in range(6):                                                       # all of them laughed except for one
        a = -0.95 + 0.30 * k
        q = P(860 * math.cos(a), -820, 690 * math.sin(a))
        man(w, q, UP, W.unit(-q * P(1, 0, 1)), GODS, 1.5, ((0.2, 1.1 if k % 2 else -0.1), (0.5, 0.1)), 0.2, hat=W.BLUE if k % 2 == 0 else None, part="all of them laughed")
    for i in range(-15, 16):
        for k in range(-13, 13):
            x, z = 62 * i, 62 * k
            q = P(x, -905 + 22 * math.sin(x / 150) * math.cos(z / 170), z)
            if np.linalg.norm(q) < 1095 and (i * 5 + k * 3) % 7:
                fill(w, q, UP, X, (58, 13, 58), W.BLUE if (i + 2 * k) % 3 else GODS, "an island", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his teeth", "only one of them dared", "limb", "his face", "all of them laughed", "a rock", "it is a ribbon", "his neck", "his legs", "he was a wolf", "an island")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hand": eye([-460, 360, -1130], [-260, 260, -600], 86),
    "ribbon": eye([780, 60, -900], [120, -40, -100], 96),
    "back": eye([-360, 460, 1000], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Knot", "membrane": "Pines", "cytoplasm": ("Snowflake", "even"), "sky": "Toedancers"}
FLORA = [
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Trilobite", "Space", 4), ("HorseshoeCrab", "Time", 4), ("Amblyrhynchus", "Charge", 4), ("WhaleShark", "Mass", 2), ("Balistoides", "Time", 4))]
HIVES = []
