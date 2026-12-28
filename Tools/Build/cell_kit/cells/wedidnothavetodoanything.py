"""It is a thing with three legs and it has got a cold.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "wedidnothavetodoanything"
SEED = 3142
NAME = "It Was Something That We Had Already Had"
DESCRIPTION = "They came in a big tin and it took all night to unscrew. And everybody went to look, and they took sandwiches. And then it had got a hot light and it set fire to them. And they built some machines, and they had three legs and they were as tall as a church, and they went over the houses, and they went, ulla. And the soldiers could not do anything. And there was a ship and it was called the Thunder Child, and it ran into one and knocked it over, and then it did it again and it blew up. But that was only two. And everybody ran away, and there was red weed growing all over the river. And he came to London and there was nobody in it. It was quiet. And there was just one of them, crying, and it went on and on and then it stopped. And they were all dead! And it was not anybody who did it. It was germs. It was only little ones, the ones that we have got all of the time. We do not even notice. And he said that we had paid for it, because millions of people had been ill, for ever, and so now it was ours, we were allowed to be here. And they had not got any where they came from. And I had a cold when dad read it to me. And I thought, good. And somebody did it on the radio like it was the news, and people went and hid. And it has got a statue. It is standing in the shopping centre, and it is only a few miles from where they landed."
SUBJECT = "The War of the Worlds by H G Wells, Martian tripod, heat ray, red weed, killed by bacteria, Woking"
ORIGIN = {
    "maker": "nobody here, it had come a very long way",
    "today": "it has stopped and it does not know why",
    "needs": "somebody to have told it about colds",
}
METAL, WEED, GERM = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for i, q in enumerate(W.fibonacci(330)):                                 # it was as tall as a church
        if q[1] < 0.12 or (q[2] < -0.42 and q[1] < 0.55):
            continue
        fill(w, q * P(620, 500, 620), q / P(620, 500, 620), P(-q[2], 0, q[0]), (74, 18, 74), W.BLUE if i % 11 == 0 or q[1] > 0.95 else METAL, "a thing with three legs", 446, 1130)
    for i in range(60):
        a = math.tau * i / 60
        o = P(math.cos(a), 0, math.sin(a))
        for h in range(2):
            fill(w, o * (640 - 40 * h) + UP * (34 - 58 * h), o + UP * (0.5 - h), P(-o[2], 0, o[0]), (56, 26, 62), W.BLUE if i % 5 == 0 else METAL, "a thing with three legs", 446, 1130)
    for k in range(3):
        a = math.pi / 2 + math.tau * k / 3
        o = P(math.cos(a), 0, math.sin(a))
        pts = [o * 610 - UP * 60, o * 800 + UP * 20, o * 830 - UP * 260, o * 700 - UP * 560, o * 690 - UP * 830]
        tube(w, pts, [62, 54, 46, 40, 34], METAL, "three legs", 9, 50, lambda t, g: W.BLUE if min(abs(t - 1), abs(t - 2), abs(t - 3)) < 0.12 else METAL)
        for j in range(3):
            g = a + 2.1 * (j - 1)
            fill(w, o * 690 - UP * 850 + P(math.cos(g), 0, math.sin(g)) * 60, UP, P(math.cos(g), 0, math.sin(g)), (52, 20, 90), METAL, "three legs", 446, 1130)
    for k in range(7):                                                       # and it has got arms that wave
        a = -2.7 + 0.36 * k
        o = P(math.cos(a), 0, math.sin(a))
        s = P(-o[2], 0, o[0])
        pts = [o * (520 + 14 * i + 30 * math.sin(i * 0.8 + k)) + s * 46 * math.sin(i * 0.9 + 1.7 * k) - UP * (110 + 62 * i) for i in range(6 + k % 3)]
        for i in range(len(pts) - 1):
            d = pts[i + 1] - pts[i]
            fill(w, (pts[i] + pts[i + 1]) / 2, o, d, (30 - 2.5 * i, 22 - 1.5 * i, np.linalg.norm(d) * 0.9), W.BLUE if i % 3 == 2 else WEED, "it has got arms", 446, 1130)
    hr = P(330, 160, -600)                                                   # it had got a hot light
    d = W.unit(P(0.62, -0.62, -0.26)); a, b = W.tangent_pair(d)
    for m in range(4):
        for i in range(9):
            g = math.tau * i / 9
            v = a * math.cos(g) + b * math.sin(g)
            fill(w, hr + d * 36 * m + v * (58 + 9 * m), v, d, (44, 18, 34), W.BLUE if m == 3 else METAL, "a hot light", 446, 1130)
    for i in range(13):
        q = hr + d * (180 + 60 * i)
        if np.linalg.norm(q) < 1085 and q[1] > -790:
            fill(w, q, a, d, (26 + 3 * i, 26 + 3 * i, 52), GERM if i % 3 else W.BLUE, "a hot light", 446, 1130)
    def germ(c, R, k):                                                       # it was only little ones
        for i, q in enumerate(W.fibonacci(int(12.6 * (R / 38) ** 2))):
            fill(w, c + q * R, q, W.tangent_pair(q)[0], (36, 15, 36), W.BLUE if i % 9 == 4 else GERM, "it was only little ones", 446, 1130)
        for q in W.fibonacci(k):
            for m in range(2):
                fill(w, c + q * (R + 28 + 34 * m), W.tangent_pair(q)[0], q, ((16, 38)[m], (16, 38)[m], (34, 18)[m]), GERM if m else W.BLUE, "it was only little ones", 446, 1130)
    for (x, y, z, R) in ((-470, 250, -640, 92), (-250, -470, -660, 78), (260, -560, -600, 100), (520, 440, -470, 70), (-760, -150, -330, 84), (60, 640, -440, 74), (-540, -640, -470, 66), (760, -90, 330, 88), (-420, 640, 330, 80)):
        germ(P(x, y, z), R, 20)
    for k in range(46):                                                      # there was red weed all over the river
        a = k * W.GOLDEN; r = 300 + 640 * math.sqrt((k * 0.7549) % 1)
        q0 = P(math.cos(a) * r, -840, math.sin(a) * r)
        for j in range(3 + k % 4):
            q = q0 + UP * 48 * j + P(16 * math.sin(j + k), 0, 12 * math.cos(j * 1.3 + k))
            if 430 < np.linalg.norm(q) < 1085:
                fill(w, q, P(math.cos(k), 0, math.sin(k)), UP + X * 0.4 * math.sin(j + k), (46 - 6 * j, 22, 45), W.BLUE if j == 5 else WEED, "red weed", 446, 1130)
                if j % 2:
                    for e in (-1, 1):
                        fill(w, q + P(-math.sin(k), 0.4, math.cos(k)) * e * 0 + P(-math.sin(k) * e, 0.5, math.cos(k) * e) * 42, P(math.cos(k), 0, math.sin(k)), P(-math.sin(k) * e, 0.7, math.cos(k) * e), (26, 16, 46), WEED, "red weed", 446, 1130)
    sp = P(640, -800, -430)                                                  # and there was a ship and it ran into one
    f = W.unit(P(-0.80, 0.10, 0.35)); s = W.unit(np.cross(UP, f))
    for i in range(-5, 6):
        hw = 78 * (1 - max(0, i / 5) ** 2 * 0.95) * (1 if i > -5 else 0.8)
        for j in range(3):
            for e in (-1, 1):
                fill(w, sp + f * 52 * i + s * e * hw * (0.75 + 0.14 * j) + UP * (30 + 42 * j), s * e + f * max(0, i) * 0.12, f, (39, 16, 49), W.BLUE if j == 2 else METAL, "the Thunder Child", 446, 1130)
        fill(w, sp + f * 52 * i + UP * 128, UP, f, (max(14, hw * 1.6), 13, 49), METAL, "the Thunder Child", 446, 1130)
    for x in (-70, 60):
        for j in range(4):
            fill(w, sp + f * x + UP * (160 + 44 * j), f, UP, (52, 52, 41), WEED if j != 3 else W.BLUE, "the Thunder Child", 446, 1130)
    for (x, z, up) in ((-120, -590, 1.5), (-330, -560, 0.6), (120, -610, 0.2)):      # and he came to London and there was nobody in it
        man(w, P(x, -842, z), UP, W.unit(P(-x, 0, -z)), W.BLUE, 1.15, ((0.5, up), (0.4, 0.1)), 0.4, part="somebody running")
    for i in range(-16, 17):
        for k in range(-16, 16):
            x, z = 64 * i, 64 * k
            q = P(x, -868, z)
            riv = abs(z + 0.5 * x + 160 * math.sin(x / 260)) < 170
            if np.linalg.norm(q) < 1105 and (riv or (i % 4 and k % 4)):
                fill(w, q, UP, X, (60, 13, 60), W.BLUE if riv else (GERM if (i // 4 + k // 4) % 3 == 0 else METAL if (i // 4 + k // 4) % 3 == 1 else WEED), "London", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a hot light", "somebody running", "limb", "it was only little ones", "the Thunder Child", "a thing with three legs", "three legs", "it has got arms", "red weed", "London")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "germs": eye([-420, -160, -1160], [-160, -160, -420], 92),
    "ship": eye([560, -340, -1130], [520, -600, -300], 90),
    "far": eye([960, 300, -640], [0, -100, 0], 100),
}
PARTS = {"nucleus": "Sundae", "membrane": "Germs", "cytoplasm": ("Phage", "even"), "sky": "Afterglow"}
FLORA = [
    {"species": "Muguet", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Skua", "Space", 4), ("Goose", "Time", 5), ("Cuttlefish", "Charge", 4), ("Albatross", "Mass", 1), ("Flyingfish", "Charge", 5))]
HIVES = []
