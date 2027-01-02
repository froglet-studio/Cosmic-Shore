"""It is a man and he is making himself some wings.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidhewouldneedthefeathers"
SEED = 3333
NAME = "The King Wanted Him to Stay In"
DESCRIPTION = "He was the best one at making things. He could make a sword that would cut a bit of wool that was floating down a river. And there was a king who wanted all of it for himself. So he got him when he was asleep, and he had the backs of his legs cut so that he could not walk away, and he put him on an island, with a fire and an anvil, and he said, now make me things. And he made him some cups. And he made him some very nice cups. And it was what they were made out of. But that is not for now. And he had a brother who was good with a bow. And he said, get me some birds. Get me swans, and big ones. And he had all of the feathers in a heap, and he sorted them, long ones and short ones. And nobody asked. They thought that it was for a pillow. And he did it in iron, with the little hinges, and he did it at night. And the king was having his breakfast, and there was somebody on his roof. And he had never seen him higher up than his knees. And he had got them on. And he told him about the cups. And he was laughing. And the king said, shoot him, to the brother. And the brother shot, and he hit the bag that they had said that he would hit. And he went off over the sea, and he did not need any legs."
SUBJECT = "Wayland the Smith, Volund: the lamed master smith on his island forge makes himself wings of swan feathers and flies away from King Nithad, anvil and hammer, his brother Egil the archer"
ORIGIN = {
    "maker": "a smith, and his brother",
    "today": "one of them still needs its feathers",
    "needs": "somebody to look up",
}
FEATHER, SEA, IRON = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for r, R in enumerate((474, 520)): k = 40; [fill(w, P(math.cos(a) * R, math.sin(a) * R * 0.98, 20), Z if r else P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (44, 34, math.tau * R / k * 0.92), W.BLUE if i % 5 == 0 else IRON, "with the little hinges", 446, 1130) for i, a in enumerate([math.tau * j / k for j in range(k)])]
    for g in (-1, 1):                                                         # he is making himself some wings
        bone = lambda t: P(g * (500 + 500 * t), 120 + 420 * math.sin(math.pi * (0.12 + 0.62 * t)) - 60 * t, -60 - 150 * t + 60 * t * t)
        tube(w, [bone(t) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)], [44, 42, 38, 32, 26, 16], IRON, "with the little hinges", 9, 46, lambda t, k: W.BLUE if k % 4 == 0 else IRON)
        for t in (0.02, 0.3, 0.62): ball(bone(t), 62 - 24 * t, IRON, "with the little hinges", 28, 14, lambda q: W.BLUE if abs(q[2]) < 0.25 else IRON)
        for i in range(17):                                                   # long ones and short ones
            t = 0.04 + 0.94 * i / 16; b = bone(t); d = W.unit(P(g * (0.12 + 0.75 * t ** 1.6), -1, -0.12)); L = 330 + 420 * math.sin(math.pi * min(1, 0.25 + 0.6 * t)); s = W.unit(np.cross(d, Z))
            if g > 0 and i not in (0, 1, 2, 4, 5, 8):
                rod(b, b + d * L * 0.5, 13, IRON, "one of them still needs its feathers", 48, 3); continue
            for row, (f0, z0) in enumerate(((1.0, 0), (0.56, -34))):
                n = int(L * f0 / 50)
                for m in range(n): wd = 38 * (0.75 + 0.5 * math.sin(math.pi * (m + 0.6) / n)); p = b + d * (44 + 50 * m) + Z * z0; [fill(w, p + s * e * wd * 0.5, P(0.16 * e, 0, -1), d + s * e * 0.12, (wd * 0.94, 13, 47), W.BLUE if m == n - 1 or (row and m % 3 == 0) else FEATHER, "long ones and short ones", 446, 1130) for e in (-1, 1)] if np.linalg.norm(p) < 1105 else None
    isl = lambda x, z: -820 + 60 * math.exp(-((x / 420) ** 2 + (z / 420) ** 2)) + 12 * math.sin(x * 0.02) * math.cos(z * 0.017)      # he put him on an island
    for x in range(-11, 12):
        for z in range(-9, 8):
            p = P(x * 84, 0, z * 84); r = math.hypot(p[0] / 1.15, p[2]); p[1] = isl(p[0], p[2]) if r < 540 else -880 + 26 * math.sin(p[0] * 0.03 + p[2] * 0.02)
            if np.linalg.norm(p) < 1112: fill(w, p, UP + P(0.1 * math.sin(x), 0, 0.1 * math.cos(z)), X, (79, 24, 79), W.BLUE if (x * 3 + z) % 8 == 0 else IRON if r < 540 and (x + z) % 3 == 0 else SEA, "he put him on an island", 446, 1130)
    c = P(-150, -720, -560); sit(w, c, P(0.9, 0, -0.45), IRON, 1.95, ((1.6, 0.4), (0.9, 2.2)), "he did it at night"); [fill(w, c + P(x, -40, z), UP, X, (58, 60, 58), SEA, "he did it at night", 446, 1130) for x in (-30, 30) for z in (-30, 30)]
    an = P(110, -640, -640)                                                   # with a fire and an anvil
    for h, (w0, y) in enumerate(((150, 0), (96, -46), (70, -88), (124, -130))): [fill(w, an + P(q * w0 / 2 - w0 / 4, y, z), UP, X, (44, 40, w0 / 2 * 0.92), W.BLUE if h == 0 else IRON, "with a fire and an anvil", 446, 1130) for q in (0, 1) for z in (-24, 24)]
    [fill(w, an + P(94 + 30 * m, 4 + 4 * m, 0), UP, X, (62 - 18 * m, 32 - 6 * m, 28), IRON, "with a fire and an anvil", 446, 1130) for m in range(3)]
    hm = c + P(150, 300, -120); rod(hm + P(-70, 40, 20), hm + P(60, -10, -10), 14, W.BLUE, "with a fire and an anvil", 40); [fill(w, hm + P(74, -14 + 30 * q, -12), P(1, 0, 0), UP, (46, 46, 29), FEATHER, "with a fire and an anvil", 446, 1130) for q in (-1, 0, 1)]
    for n, (x, z, k) in enumerate(((-520, -520, 26), (380, -660, 20))):       # all of the feathers in a heap
        for i in range(k): a = i * W.GOLDEN; r = 120 * math.sqrt((i + 0.5) / k); p = P(x + math.cos(a) * r, -780 + 90 * (1 - r / 120), z + math.sin(a) * r); d = W.unit(P(math.cos(a * 3), 0.3, math.sin(a * 3))); [fill(w, p + d * 40 * (m - 0.5), UP, d, (24, 12, 38), W.BLUE if m else FEATHER, "all of the feathers in a heap", 446, 1130) for m in (0, 1)] if np.linalg.norm(p) < 1100 else None
    tw = P(800, -760, -260)                                                   # the king was having his breakfast
    for h in range(6): R = 100 if h < 5 else 122; k = 9; [fill(w, tw + P(math.cos(a) * R, 62 * h, math.sin(a) * R), P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / k * 0.92, 24, 58), W.BLUE if (i + h) % 4 == 0 else SEA, "the king was having his breakfast", 446, 1130) for i, a in enumerate([math.tau * (j + 0.5 * (h % 2)) / k for j in range(k)]) if h < 5 or i % 2]
    disc(tw + UP * 290, UP, 88, SEA, "the king was having his breakfast", 34, 16); kg = tw + UP * 304; man(w, kg, UP, P(-0.8, 0, -0.5), FEATHER, 0.95, ((0.7, 1.9), (0.3, 0.3)), part="shoot him he said"); [fill(w, kg + UP * 216 * 0.95 + P(math.cos(a) * 25, 0, math.sin(a) * 25), P(math.cos(a), 0, math.sin(a)), UP, (16, 12, 28), IRON, "shoot him he said", 446, 1130) for a in [math.tau * i / 7 for i in range(7)]]
    ar = P(560, -790, -560); man(w, ar, UP, P(-0.5, 0, -0.85), SEA, 1.4, ((1.4, 1.6), (0.6, 1.2)), 0.3, part="he had a brother who was good with a bow"); bw = ar + P(-90, 260, -130); [fill(w, bw + P(0.6, 0, -0.35) * 0 + P(-math.cos(b) * 40, math.sin(b) * 120, -math.cos(b) * 60), P(-0.5, 0, -0.85), P(math.sin(b) * 40, math.cos(b) * 120, math.sin(b) * 60), (14, 14, 31), W.BLUE if m % 3 == 0 else IRON, "he had a brother who was good with a bow", 446, 1130) for m, b in enumerate([-1.4 + 2.8 * j / 9 for j in range(10)])]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "with the little hinges", "he had a brother who was good with a bow", "shoot him he said", "with a fire and an anvil", "limb", "one of them still needs its feathers")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "smith": eye([140, -420, -1420], [20, -580, 0], 66),
    "frame": eye([900, 260, -1240], [420, 60, 0], 80),
    "feathers": eye([-1040, 360, -1060], [-420, 60, 0], 84),
}
PARTS = {"nucleus": "Sunheads", "membrane": "Swans", "cytoplasm": ("Feather", "even"), "sky": "Coal"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Time", 4), ("Flyingfish", "Charge", 5), ("MantisShrimp", "Space", 4), ("Cotylorhiza", "Mass", 4), ("Fregata", "Space", 4))]
HIVES = []
