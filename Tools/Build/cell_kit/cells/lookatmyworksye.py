"""It is only his feet and they are still very big.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "lookatmyworksye"
SEED = 3242
NAME = "There Is Nobody Left to Be Impressed"
DESCRIPTION = "Somebody went a long way and he came back and he told somebody else, and that one wrote it down. He said, there are two legs, in the desert. They are stone and they are enormous and there is no rest of him on the top. And there is a face, and it has come off, and it is half gone in the sand. And you can still see that he was not nice. He has got a frown, and his lip goes up on one side. The man who carved it had noticed. And there is writing on the bottom bit, and it says who he is, and he is the king of all of the kings, and it says look at everything that I have made and be miserable. And you look. And there is not anything. There is only sand, and it is flat, and it goes on for ever in every direction. And there were two of them who wrote a poem about it, for a competition, and nobody remembers the other one."
SUBJECT = "Ozymandias by Percy Bysshe Shelley: two vast trunkless legs of stone standing in the desert, the shattered face of Ramesses half sunk in the sand with its sneer, the pedestal and the lone and level sands"
ORIGIN = {
    "maker": "a king who told everybody to look",
    "today": "the sand has got up to his nose",
    "needs": "somebody to read it out",
}
SAND, KING, SCRIPT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for e in (-1, 1):                                                        # there are two legs in the desert
        for m in range(23):
            y = -640 + 54 * m; t = m / 22; r = 150 + 34 * math.sin(math.pi * min(1, t * 1.5)) + 40 * max(0, t - 0.6); z = 40 - 90 * t * (e < 0); cx = e * (640 - 30 * t); n = 17
            for i in range(n):
                a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); p = P(cx, y, z) + v * r
                if y > 330 + 150 * math.sin(2 * a + e) + 60 * math.sin(5 * a): continue
                if (i * 7 + m * 5 + e) % 41 == 0: continue
                if 480 < np.linalg.norm(p) < 1112: fill(w, p, v, UP, (math.tau * r / n * 0.95, 22 if (i + m) % 5 == 0 else 15, 51), SCRIPT if m in (4, 10, 11, 17) else W.BLUE if m % 6 == 5 else KING, "they are stone and they are enormous", 446, 1130)
        for i in range(12):                                                  # knees, and a broken top
            a = math.tau * i / 12; fill(w, P(e * 610, 430 + 150 * math.sin(2 * a + e), 0) + P(math.cos(a) * 150, 0, math.sin(a) * 150) + P(-e * 46, 0, -46 * (e < 0)), P(math.cos(a) * -0.6, 1, math.sin(a) * -0.6), P(-math.sin(a), 0, math.cos(a)), (72, 44, 72), W.BLUE if i % 3 == 0 else KING, "there is no rest of him on the top", 446, 1130)
        for k in range(5):                                                   # toes
            for j in range(3): fill(w, P(e * 640 + 54 * (k - 2), -690 + 20 * (1 - j), -190 - 58 * j + 12 * abs(k - 2)), UP + Z * -0.4 * j, Z, (50, 50, 56), W.BLUE if j == 2 else KING, "they are stone and they are enormous", 446, 1130)
    for m in range(4):                                                       # and there is writing on the bottom bit
        for i in range(-9, 10):
            p = P(56 * i * (1 + 0.03 * m), -610 - 54 * m, -300 - 26 * m)
            if m < 3: fill(w, p, -Z, UP, (54, 44, 51), W.BLUE if m == 0 else SCRIPT if (i * 5 + m * 7) % 3 else KING if (i + m) % 2 else W.BLUE, "there is writing on the bottom bit", 446, 1130)
            for k in range(6): 
                if m == 0: fill(w, P(56 * i, -585, -260 + 62 * k), UP, X, (52, 26, 58), W.BLUE if (i + k) % 5 == 0 else KING, "there is writing on the bottom bit", 446, 1130) if abs(i) < 7 or k < 5 else None
    fc = P(-520, -660, -640); fw = W.unit(P(0.30, 0.42, -0.85)); up = W.unit(P(0.55, 0.75, 0.55)); up = W.unit(up - fw * (up @ fw)); sd = np.cross(up, fw)      # there is a face and it has come off
    def at(a, b, c): return fc + sd * a + up * b + fw * c
    for q in W.fibonacci(230):
        p = at(q[0] * 190, q[1] * 230, q[2] * 170); n0 = sd * q[0] + up * q[1] + fw * q[2]
        if p[1] < -900 + 40 or not 500 < np.linalg.norm(p) < 1112: continue
        if q[0] < -0.72 and q[1] > 0: continue
        fill(w, p, n0, up, (46, 16, 48), SCRIPT if q[1] > 0.45 and int((q[0] + 1) * 6) % 2 else W.BLUE if (round(q[1] * 9) + round(q[0] * 9)) % 9 == 0 else KING, "there is a face and it is half gone in the sand", 446, 1130)
    for g in (-1, 1):
        for k in range(4): fill(w, at(g * (36 + 30 * k), 58 + (18 if k in (1, 2) else 4), 176 - 12 * k), fw, sd, (18, 26, 28), W.BLUE, "he had got a frown", 446, 1130)
        for k in range(4): fill(w, at(g * (24 + 34 * k), 92 + 12 * k, 180 - 14 * k), fw, sd + up * g * 0.35, (22, 30, 34), SCRIPT, "he had got a frown", 446, 1130)
        for k in range(3): fill(w, at(g * (14 + 30 * k), -104 + (16 * k if g > 0 else -6 * k), 170 - 14 * k), fw, sd + up * g * (0.4 if g > 0 else -0.1), (20, 34, 30), SCRIPT, "his lip goes up on one side", 446, 1130)
    for k in range(3): fill(w, at(0, 40 - 34 * k, 186 + 13 * k), fw, up, (30 + 10 * k, 34, 33), W.BLUE if k == 2 else KING, "he had got a frown", 446, 1130)
    for i in range(-16, 17):                                                 # there is only sand
        for k in range(-16, 17):
            x, z = 62 * i, 62 * k; h = 34 * math.sin(0.011 * x + 0.006 * z) + 20 * math.sin(0.019 * z - 0.008 * x + 1); p = P(x, -850 + h + 0.00012 * (x * x + z * z) * -0.6, z)
            if 560 < np.linalg.norm(p) < 1112: fill(w, p, UP - X * 0.40 * math.cos(0.011 * x + 0.006 * z), P(0.5, 0, -0.9), (56, 26, 66), W.BLUE if (i * 2 + k * 3 + int(h / 9)) % 7 == 0 else SAND, "there is only sand and it goes on for ever", 446, 1130)
    cm = P(430, -790, -560); f = W.unit(P(-0.9, 0, 0.1)); beast(w, cm, UP, f, SAND, 1.25, legs=92, neck=(46, 74), ears=10, nose=28, tail=((-12, -14), (-14, -44)), horns=None, trim=W.BLUE, part="somebody went a long way", head_turn=0.0)
    ball(cm + UP * 185, (44, 38, 34), SAND, "somebody went a long way", 24, 14, lambda q: W.BLUE if q[1] > 0.7 else SAND)
    man(w, P(230, -840, -640), UP, W.unit(P(-0.6, 0, 0.5)), SCRIPT, 1.35, ((0.4, 1.3), (0.4, 0.4)), 0.2, hat=W.BLUE, part="somebody went a long way")
    for n in range(17):                                                      # bits of him
        a = 0.2 + math.pi * ((n * 0.7549) % 1) ; r = 620 + 330 * ((n * 0.5698) % 1); p = P(math.cos(a) * r, -760, math.sin(a) * r); p = p * min(1, 1060 / np.linalg.norm(p)); s0 = 40 + 14 * (n % 4)
        fill(w, p, P(math.sin(n), 1.2, math.cos(n)), P(math.cos(2 * n), 0.3, math.sin(2 * n)), (s0 * 1.3, s0, s0 * 1.6), KING if n % 4 else SCRIPT, "there is no rest of him on the top", 446, 1130)
    for i in range(20): a = 0.7 + 1.7 * i / 19; [fill(w, P(math.cos(a) * (760 + 70 * k), -420 + 60 * k + 40 * math.sin(3 * a + k), math.sin(a) * (760 + 70 * k)), UP + P(math.cos(a), 0, math.sin(a)) * 0.5, P(-math.sin(a), 0, math.cos(a)), (30, 13, 74), SAND, "there is only sand and it goes on for ever", 446, 1130) for k in range(3) if (i + k) % 3]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got a frown", "his lip goes up on one side", "somebody went a long way", "limb", "there is a face and it is half gone in the sand", "there is writing on the bottom bit", "they are stone and they are enormous", "there is no rest of him on the top", "there is only sand and it goes on for ever")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-300, -380, -1290], [-300, -560, -300], 82),
    "traveller": eye([760, -480, -1080], [160, -420, -150], 88),
    "behind": eye([260, 240, 1240], [0, -100, 0], 98),
}
PARTS = {"nucleus": "Nolanding", "membrane": "Ripples", "cytoplasm": ("Grain", "even"), "sky": "Sundown"}
FLORA = [
    {"species": "DragonTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Baobab", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Harlequin", "Time", 4), ("HorseshoeCrab", "Mass", 4), ("WhaleShark", "Space", 2), ("Starfish", "Mass", 4), ("SlipperLobster", "Charge", 4))]
HIVES = []
