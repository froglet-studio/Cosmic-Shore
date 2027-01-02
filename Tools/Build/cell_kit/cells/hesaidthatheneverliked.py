"""It is a lump of gold and it has gone, and he is so pleased.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidthatheneverliked"
SEED = 3364
NAME = "It Was Getting Heavy Anyway"
DESCRIPTION = "He had worked for seven years, and they gave him a lump of gold and it was as big as his head. And he put it in a hanky, and he set off home to see his mum. And it hurt his shoulder. And there was a man on a horse, and he said, you are lucky, you are sitting down. And the man said, I will swap you. And so he had a horse, and he said giddy up, and it did, and he was in a ditch. And there was a man with a cow, and he thought, milk. And he swapped. And it was hot, and he had a go at milking it and it was a hundred, and it kicked him in the head. And there was a man with a pig. And he thought, sausages. And then somebody said, that pig has been pinched, they are looking for it, I will take it off you, you can have this goose. And he said, you are so kind. And there was a man who sharpened scissors, and he was singing. And he said, if you want to be like me then all that you need is a stone, and I have got a spare one, and there is only a bit of it broken. And so he had a stone. It was two stones. And they were so heavy. And he got to a well and he leant over for a drink, and he just nudged them. And they went plop. And he jumped up, and he cried, he was that happy. And he said, there is nobody under the sun as lucky as I am. And he ran all of the way."
SUBJECT = "Hans in Luck, Brothers Grimm: Lucky Hans swaps a lump of gold for a horse, a cow, a pig, a goose and a grindstone that falls down the well, and walks home free to his mother."
ORIGIN = {
    "maker": "seven years of work",
    "today": "he has dropped it down the well",
    "needs": "nothing, he is fine",
}
HANKY, BEAST, GRASS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for h in range(9):                                                        # he put it in a hanky
        t = h / 8; el = math.radians(-84 + 84 * t); R = 540 * math.cos(el) + 6; y = 520 * math.sin(el); k = max(6, round(math.tau * R / 74)); [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a) * math.cos(el), math.sin(el), math.sin(a) * math.cos(el)), P(-math.sin(a), 0, math.cos(a)), (76, 17, math.tau * R / k * 0.94), W.BLUE if (i + h * 2) % 6 == 0 else HANKY, "he put it in a hanky", 446, 1130) for i, a in enumerate([math.tau * (z + 0.5 * (h % 2)) / k for z in range(k)])]
    for q in range(4):                                                        # four corners, and a knot
        a = math.radians(45 + 90 * q); e = P(math.cos(a), 0, math.sin(a)); s = P(-e[2], 0, e[0])
        for m in range(10): t = m / 9; R = 545 - 480 * t ** 1.7; y = 40 + 640 * t; wd = 400 * (1 - t) ** 0.9 + 60; d = W.unit(e * -(480 * 1.7 * t ** 0.7) + UP * 640); k = max(2, round(wd / 62)); [fill(w, e * R + UP * y + s * wd * ((i + 0.5) / k - 0.5) - e * 0.0012 * (wd * ((i + 0.5) / k - 0.5)) ** 2, np.cross(s, d), d, (wd / k * 0.93, 16, 70), W.BLUE if (i + m + q) % 4 == 0 else HANKY, "he put it in a hanky", 446, 1130) for i in range(k)]
        tube(w, [e * 60 + UP * 730, e * 190 + UP * 850, e * 330 + UP * 850], [44, 62, 34], HANKY, "and a knot", 8, 48, lambda t, k: W.BLUE if k % 3 == 1 else HANKY)
    ball(P(0, 712, 0), 96, HANKY, "and a knot", 40, 18)
    rod(P(-700, 610, 60), P(760, 900, -120) * 0.94, 46, GRASS, "it hurt his shoulder", 72, 5) if False else None
    ring = lambda a, R=800, y=-660: P(math.cos(a) * R, y, math.sin(a) * R)
    def leg4(c, f, k, dom, L=70): s = np.cross(UP, f); [rod(c + (f * a + s * b) * k + UP * L * k, c + (f * a + s * b) * k + UP * 6, 22 * k, dom, "and he swapped", 38) for a in (-56, 56) for b in (-24, 24)]
    a = math.radians(-168); c = ring(a); beast(w, c, UP, P(-math.sin(a), 0, math.cos(a)) * -1, BEAST, 1.7, part="and he swapped", trim=GRASS)      # so he had a horse
    a = math.radians(-128); c = ring(a); f = W.unit(P(math.sin(a), 0, -math.cos(a))); beast(w, c, UP, f, BEAST, 1.55, 60, (66, 30), 20, 46, part="and he swapped", horns=W.BLUE, trim=HANKY)      # so he had a cow
    a = math.radians(-34); c = ring(a); f = W.unit(P(math.sin(a), 0, -math.cos(a))); s = np.cross(UP, f); ball(c + UP * 100, (100, 76, 84), HANKY, "and he swapped", 34, 13, lambda q: W.BLUE if q[1] > 0.8 else HANKY); ball(c + f * 100 + UP * 106, 52, HANKY, "and he swapped", 25, 12); disc(c + f * 158 + UP * 100, f, 25, BEAST, "and he swapped", 17, 14); leg4(c, f, 1.0, HANKY, 50); [fill(w, c + f * 100 + UP * 162 + s * g * 32, f, UP + s * g * 0.6, (30, 12, 38), BEAST, "and he swapped", 446, 1130) for g in (-1, 1)]      # so he had a pig
    a = math.radians(6); c = ring(a); f = W.unit(P(math.sin(a), 0, -math.cos(a))); ball(c + UP * 84, (62, 52, 80), W.BLUE, "and he swapped", 28, 12, lambda q: GRASS if q @ f < -0.6 else W.BLUE); tube(w, [c + f * 60 + UP * 110, c + f * 96 + UP * 180, c + f * 92 + UP * 250], [24, 19, 17], W.BLUE, "and he swapped", 6, 32, lambda t, k: W.BLUE); ball(c + f * 100 + UP * 272, 28, W.BLUE, "and he swapped", 18, 12); rod(c + f * 122 + UP * 270, c + f * 172 + UP * 262, 18, HANKY, "and he swapped", 28); [rod(c + UP * 40 + np.cross(UP, f) * g * 24, c + UP * 4 + np.cross(UP, f) * g * 24, 13, HANKY, "and he swapped", 34) for g in (-1, 1)]      # so he had a goose
    a = math.radians(52); c = ring(a); [fill(w, c + UP * 150 + P(math.cos(b) * 116, math.sin(b) * 116, 20 * q), P(math.cos(b), math.sin(b), 0), Z, (44, 34, 38), W.BLUE if i % 4 == 0 else BEAST, "and so he had a stone", 446, 1130) for q in (-1, 1) for i, b in enumerate([math.tau * z / 16 for z in range(16)])]
    wl = P(120, -800, -640)                                                   # and he got to a well, and they went plop
    for h in range(4): [fill(w, wl + P(math.cos(b) * 170, 24 + 46 * h, math.sin(b) * 170), P(math.cos(b), 0, math.sin(b)), UP, (62, 34, 42), W.BLUE if (i + h) % 5 == 0 else BEAST, "they went plop", 446, 1130) for i, b in enumerate([math.tau * (z + 0.5 * (h % 2)) / 16 for z in range(16)])]
    for g in (-1, 1): rod(wl + P(g * 170, 200, 0), wl + P(g * 170, 390, 0), 30, HANKY, "they went plop", 48)
    for g in (-1, 1): [fill(w, wl + P(x * 62, 420 + 0 - 26 * r, g * (26 + 44 * r)), P(0, 1, g * 0.6), X, (58, 16, 50), W.BLUE if (x + r) % 3 == 0 else HANKY, "they went plop", 446, 1130) for x in range(-3, 4) for r in range(3)]
    for q in range(2): [fill(w, wl + P(-40 + 90 * q + x * 32, 250 + 40 * q + y * 32, -20), -Z, UP + X * 0.4, (30, 54, 30), GRASS, "they went plop", 446, 1130) for x in (-0.5, 0.5) for y in (-0.5, 0.5)]
    c = P(-250, -740, -640); man(w, c, W.unit(UP + X * 0.12), P(0.5, 0, -1), HANKY, 1.9, ((0.4, 1.4), (0.5, 1.5)), 1.4, BEAST, part="as lucky as I am")      # he jumped up, he was that happy
    for r in range(7):
        R = 90 + 128 * r; k = max(6, round(math.tau * R / 118)); [fill(w, P(math.cos(a) * R, -826 + (140 if R > 600 else 140 * max(0, (R - 420) / 200)) * (0.35 if math.sin(a) < -0.5 else 1), math.sin(a) * R), UP + P(0.2 * math.sin(i * 2), 0, 0.2 * math.cos(i * 3)), P(-math.sin(a), 0, math.cos(a)), (118, 22, math.tau * R / k * 0.93), W.BLUE if (i + r) % 4 == 0 else GRASS, "he ran all of the way", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R, -800, math.sin(a) * R)) < 1110]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "as lucky as I am", "they went plop", "and he swapped", "and so he had a stone", "limb", "and a knot")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-60, -420, -1500], [-60, -620, 0], 60),
    "horse": eye([-1120, -60, -900], [-100, -360, 0], 82),
    "pig": eye([1080, 40, -960], [160, -360, 0], 82),
}
PARTS = {"nucleus": "Druse", "membrane": "Wheat", "cytoplasm": ("Barley", "even"), "sky": "Nothingbutcoppers"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 4), ("Swift", "Space", 4), ("Hare", "Time", 2))]
HIVES = []
