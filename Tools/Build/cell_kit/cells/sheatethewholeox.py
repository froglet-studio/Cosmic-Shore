"""There is something funny about the bride.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheatethewholeox"
SEED = 3215
NAME = "She Has Not Slept for a Week, She Was So Excited"
DESCRIPTION = "Somebody had stolen his hammer, and it was a giant, and he said, you can have it back if I can marry the pretty one. And she said no. She said it so hard that her necklace broke. So they thought, well, somebody has got to go. And they put a dress on him. And he had got a big red beard so they put a veil on him, and they put the keys on his belt and they did his hair. And he said, everybody is going to laugh at me. And at the party he ate a whole ox. And eight salmon. And he ate all of the things that were for the ladies, and he drank three barrels. And the giant said, I have never seen a bride with such a big bite. And his friend was dressed up too, and he said, she has not eaten for a week, because she was so excited. And then the giant peeped under the veil, and he jumped backwards. And he said, why are her eyes so red. And his friend said, she has not slept. And then they got the hammer out, and they put it on her knee. That was silly."
SUBJECT = "Thor dressed as a bride to get his hammer Mjolnir back from the giant Thrym, Loki as the bridesmaid, veil, whole ox and eight salmon"
ORIGIN = {
    "maker": "somebody who wanted to marry the pretty one",
    "today": "she has eaten a whole ox",
    "needs": "his hammer back",
}
DRESS, BEARD, HALL = W.TEAMS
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
    for i in range(300):                                                     # so they put a veil on him
        g = i * W.GOLDEN; y = 1 - 1.25 * (i + 0.5) / 300; r = math.sqrt(max(0, 1 - y * y)); q = P(math.cos(g) * r, y, math.sin(g) * r)
        if q[2] < -0.25 and y < 0.80 and abs(q[0]) < 0.80: continue
        fill(w, q * P(530, 640, 520), q, UP - q * q[1], (72, 13, 74), W.BLUE if i % 4 == 0 else DRESS, "they put a veil on him", 446, 1130)
    for e in (-1, 1):
        for i in range(8):
            for m in range(15):
                u = i / 7; a = -math.pi / 2 + e * (0.92 + 1.1 * u); R = 545 + 14 * m; fold = 26 * math.sin(8 * u + 0.3 * m)
                p = P(math.cos(a) * (R + fold), 40 - 62 * m, math.sin(a) * (R + fold))
                if np.linalg.norm(p) < 1112: fill(w, p, P(math.cos(a), 0.05, math.sin(a)), UP, (74, 13, 60), W.BLUE if m == 14 or fold > 21 else DRESS, "they put a veil on him", 446, 1130)
    for i in range(15):                                                      # they did his hair, with flowers
        a = math.tau * i / 15; c = P(math.cos(a) * 455, 455 + 60 * math.sin(a) * -1, math.sin(a) * 440)
        for g in range(5):
            b = math.tau * g / 5; x, y = W.tangent_pair(W.unit(c)); fill(w, c * 1.10 + (x * math.cos(b) + y * math.sin(b)) * 32, W.unit(c), x * math.cos(b) + y * math.sin(b), (28, 14, 38), HALL if i % 2 else W.BLUE, "they did his hair", 446, 1130)
    for e in (-1, 1):                                                        # why are her eyes so red
        c = P(e * 190, 330, -430)
        ball(c, (84, 66, 52), W.BLUE, "why are her eyes so red", 26, 14, lambda q: HALL if q[2] < -0.70 else W.BLUE)
        for i in range(7):
            t = i / 6; p = c + P(e * (-96 + 210 * t), 104 + 40 * math.sin(math.pi * t) - 26 * t, -40 + 60 * t)
            fill(w, p, -Z + UP * 0.4, X * e + UP * (0.5 - t), (48, 30, 40), BEARD, "he had got a big red beard", 446, 1130)
    for i in range(21):                                                      # he had got a big red beard
        a = -math.pi / 2 + (i - 10) * 0.098; x0 = math.cos(a) * 520
        n = 12 - abs(i - 10) // 2
        for m in range(n):
            t = m / 11; k = 1 - 0.55 * t
            p = P(x0 * k * (1.02 + 0.22 * math.sin(math.pi * t)), -330 - 50 * m - 6 * (10 - abs(i - 10)), math.sin(a) * 520 - 30 * math.sin(math.pi * t) + 16 * math.sin(i * 2 + m))
            if 460 < np.linalg.norm(p) < 1112: fill(w, p, P(math.cos(a), 0.1, math.sin(a)), UP + X * 0.35 * math.sin(m * 0.9 + i), (46 * k + 6, 20, 50), W.BLUE if (i % 5 == 0 and m % 2) else BEARD, "he had got a big red beard", 446, 1130)
    for e in (-1, 1):
        for i in range(9):
            t = i / 8; p = P(e * (40 + 400 * t), -300 - 90 * math.sin(2.6 * t) + 150 * t * t, -520 + 200 * t * t)
            fill(w, p, -Z + X * e * 0.7 * t, X * e + UP * (0.9 * t - 0.5), (74 - 38 * t, 34, 54), W.BLUE if i == 8 else BEARD, "he had got a big red beard", 446, 1130)
        pts = [P(e * 640, -420, 60), P(e * 900, -330, -150), P(e * 800, -560, -430), P(e * (430 if e > 0 else 520), -640, -600)]     # and arms
        tube(w, pts, [140, 138, 104, 66], W.BLUE, "everybody is going to laugh at me", 13, 54, lambda t, g: HALL if 0.55 < t < 0.75 or 2.3 < t < 2.5 else DRESS if t < 0.5 else W.BLUE if g % 3 else BEARD)
        for k in range(-1, 3): fill(w, pts[-1] + P(-e * 74, 26 * k - 10, -20), -Z, X * e, (24, 40, 78), W.BLUE, "everybody is going to laugh at me", 446, 1130)
    hm = P(60, -640, -700)                                                    # and then they got the hammer out
    for i in range(-3, 4):
        for (dy, dz) in ((56, 0), (-56, 0), (0, 52), (0, -52)):
            fill(w, hm + P(54 * i, dy, dz), UP * dy + Z * dz, X, (100, 26, 51), W.BLUE if abs(i) == 3 or (i == 0) else HALL, "they got the hammer out", 446, 1130)
    for e in (-1, 1): fill(w, hm + X * 200 * e, X * e, UP, (92, 24, 98), W.BLUE if e < 0 else HALL, "they got the hammer out", 446, 1130)
    for i in range(5): fill(w, hm - UP * (96 + 42 * i), Z, UP, (34, 34, 40), HALL if i % 2 else W.BLUE, "they got the hammer out", 446, 1130)
    for i in range(-9, 10):                                                  # he ate a whole ox
        for kk in range(2):
            a = -math.pi / 2 + i * 0.125; R = 760 + 66 * kk; fill(w, P(math.cos(a) * R, -800, math.sin(a) * R), UP, P(math.cos(a), 0, math.sin(a)), (R * 0.125 * 0.95, 26, 62), W.BLUE if i % 4 == 0 else HALL, "she ate a whole ox", 446, 1130)
    for n in range(8):                                                       # and eight salmon
        a = -math.pi / 2 + (n - 3.5) * 0.28; c = P(math.cos(a) * 800, -765, math.sin(a) * 800); d = P(-math.sin(a), 0, math.cos(a))
        if abs(n - 3.5) < 1: continue
        for i in range(-2, 3): fill(w, c + d * 26 * i, UP, d, (40 - 9 * abs(i), 22, 25), BEARD if n % 2 else W.BLUE, "and eight salmon", 446, 1130)
        fill(w, c + d * 72, UP, d, (40, 14, 22), W.BLUE, "and eight salmon", 446, 1130)
    for n, (x, z) in enumerate(((-820, -240), (-740, -420), (820, -250))):    # three barrels
        c = P(x, -720, z)
        for m in range(4):
            r = 62 + 8 * (m in (1, 2))
            for i in range(11):
                a = math.tau * i / 11; fill(w, c + P(math.cos(a) * r, 42 * (m - 1.5), math.sin(a) * r), P(math.cos(a), 0, math.sin(a)), UP, (math.tau * r / 11 * 0.92, 18, 39), W.BLUE if m % 3 == 0 else HALL, "he drank three barrels", 446, 1130)
    c = P(680, -200, -640); f = W.unit(P(-0.8, 0, 0.3))                      # and he jumped backwards
    man(w, P(560, -860, -500), UP, f, BEARD, 1.55, ((0.2, 1.5), (0.3, 1.4)), 0.6, hat=HALL, part="he jumped backwards")
    f2 = W.unit(P(0.7, 0, -0.6)); c = P(-520, -860, -520)                    # his friend was dressed up too
    man(w, c, UP, f2, DRESS, 1.45, ((0.5, 1.1), (0.2, 0.2)), 0.1, hat=W.BLUE, part="his friend was dressed up too")
    for m in range(3):
        for i in range(11):
            a = math.tau * i / 11; r = 60 + 24 * m; fill(w, c + P(math.cos(a) * r, 126 - 48 * m, math.sin(a) * r), P(math.cos(a), 0.3, math.sin(a)), UP, (math.tau * r / 11 * 0.92, 13, 46), W.BLUE if m == 2 else DRESS, "his friend was dressed up too", 446, 1130)
    for i in range(-14, 15):
        for k in range(-13, 14):
            p = P(66 * i, -925, 66 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, Z, (62, 14, 62), W.BLUE if i % 4 == 0 else HALL if (i + k) % 3 else DRESS, "at the party", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they got the hammer out", "why are her eyes so red", "everybody is going to laugh at me", "he jumped backwards", "his friend was dressed up too", "limb", "she ate a whole ox", "and eight salmon", "he drank three barrels", "they did his hair", "he had got a big red beard", "they put a veil on him", "at the party")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hammer": eye([260, -420, -1300], [60, -560, -400], 84),
    "eyes": eye([-520, 420, -1150], [0, 180, -200], 84),
    "table": eye([1000, -380, -740], [200, -480, -200], 94),
}
PARTS = {"nucleus": "Itisagiant", "membrane": "Weddingday", "cytoplasm": ("Petal", "even"), "sky": "Chapel"}
FLORA = [
    {"species": "Frond", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.65},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonbill", "Time", 3), ("ViolinBeetle", "Charge", 4), ("PeacockSpider", "Space", 4), ("Macaw", "Time", 3), ("Skunk", "Mass", 2))]
HIVES = []
