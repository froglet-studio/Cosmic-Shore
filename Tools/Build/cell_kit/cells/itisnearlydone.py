"""It is a loom and it is going backwards.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisnearlydone"
SEED = 3123
NAME = "Every Night She Took It Out Again"
DESCRIPTION = "She said, I will marry one of you when I have finished this. And there were a hundred and eight of them, and they were all in her house, and they had eaten all of the pigs. And her husband was only late. He was twenty years late. So she sat there and she made it, and everyone could see her doing it. And in the night she got a lamp and she undid it. She did it for three years! And not one of them said, that is not getting any bigger. They did not know how long it takes. None of them had ever made anything. And one of her maids told on her. And I said to my nan, but it is a waste. She had to do it all and then she had to undo it all. And nan is on her third go at a sleeve. She said it is not the same as doing nothing. She said it is quicker taking it out, but not if you want the wool back, you have to go slow and wind it as you go. And you have to do it in the dark and not wake anybody up. So she would have been so tired. And he came home, and he looked like a tramp, and he told her how clever he had been. He had been in a wooden horse and he had been in a cave. And it is called after him, all of it, it is the longest one there is. And she was the only one in it who got the thing that she wanted by just sitting there. And there is a duck called after her. It is quite a nice duck."
SUBJECT = "Penelope weaving and unpicking the shroud for Laertes, suitors in Ithaca, Odysseus, loom at night, wigeon"
ORIGIN = {
    "maker": "a hundred and eight people who had not been asked",
    "today": "she has got down to the birds",
    "needs": "him to only be late",
}
WOOD, CLOTH, WOOL = W.TEAMS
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
    ZL = 250
    for e in (-1, 1):                                                        # it is a loom
        for i in range(30):
            q = P(810 * e, -760 + 56 * i, ZL)
            if np.linalg.norm(q) < 1110:
                fill(w, q, Z, UP, (86, 74, 53), W.BLUE if i % 6 == 0 else WOOD, "it is a loom", 446, 1130)
    for i in range(-14, 15):
        fill(w, P(60 * i, 770, ZL), UP, X, (76, 76, 57), W.BLUE if i % 5 == 0 else WOOD, "it is a loom", 446, 1130)
        fill(w, P(60 * i, -520, ZL + 70), UP, X, (46, 46, 57), WOOD, "it is a loom", 446, 1130)
    edge = lambda x: -60 + 90 * math.sin(x / 210 + 0.6) + (x + 700) * 0.12
    for i in range(-12, 13):
        x = 58 * i
        for j in range(22):                                                  # she is nearly done
            y = 700 - 40 * j
            q = P(x, y, ZL - 30)
            if y < edge(x) or np.linalg.norm(q) < 490:
                continue
            band = (j // 3) % 3
            z2 = ((i + 60) % 6, j % 6)
            motif = band == 1 and (z2[0] + z2[1]) % 6 in (0, 1) or band == 2 and (z2[0] - z2[1]) % 4 == 0
            fill(w, q, -Z, X, (37, 13, 55), WOOL if motif else (W.BLUE if j % 9 == 0 else CLOTH), "she is making it", 446, 1130)
        n = 0
        y = min(edge(x), 700)
        while y > -640:                                                      # and in the night she undid it
            q = P(x, y - 24, ZL - 20)
            if np.linalg.norm(q) > 470:
                fill(w, q, -Z, UP + X * 0.05 * math.sin(i), (12, 11, 46), W.BLUE if i % 2 else CLOTH, "threads", 446, 1130)
            y -= 50
        for m in range(2):
            fill(w, P(x, -680 - 34 * m, ZL - 20), Z, UP, (44 - 12 * m, 32, 32), WOOD if m else W.BLUE, "some stones to pull it straight", 446, 1130)
    for k in range(3):                                                       # you have to wind it as you go
        ax = W.unit((P(0.3, 1, 0.2), P(1, 0.25, -0.4), P(-0.6, 0.6, 0.55))[k])
        a, b = W.tangent_pair(ax)
        for h in range(-2, 3):
            r = math.sqrt(512 ** 2 - (58 * h) ** 2)
            n = 44
            for i in range(n):
                g = math.tau * i / n
                v = a * math.cos(g) + b * math.sin(g)
                q = v * (r + 14 * k) + ax * 58 * h
                if q[2] < -300 and abs(q[0]) < 330 and abs(q[1]) < 330:
                    continue
                fill(w, q, q, np.cross(ax, v), (34, 17, math.tau * r / n * 0.92), W.BLUE if h == 0 and i % 2 else WOOL, "wool", 446, 1130)
    c = P(560, -650, -520)
    f = W.unit(P(-0.72, 0, 0.55))
    man(w, c, UP, f, CLOTH, 2.5, ((0.75, 0.75), (0.95, 0.30)), 0.1, part="and she sat there")
    s = np.cross(UP, f)
    for m in range(9):
        r = 62 + 12 * m
        for i in range(13):
            a = math.tau * i / 13
            v = f * math.cos(a) + s * math.sin(a)
            fill(w, c + UP * (300 - 34 * m) + v * r, v, UP, (math.tau * r / 13 * 0.9, 11, 33), W.BLUE if m % 4 == 3 or i % 5 == 0 else CLOTH, "and she sat there", 446, 1130)
    hd = c + UP * 2.5 * 184
    for q in W.fibonacci(40):
        if q @ f < 0.2 or q[1] > 0.6:
            fill(w, hd + q * 80 - f * 6, q, UP - q * q[1] + s * 0.01, (40, 13, 44), WOOD if q[1] < 0.5 else W.BLUE, "and she sat there", 446, 1130)
    h0 = c + (f * 66 * 0.95 + UP * (134 + 20) - s * 44) * 2.5
    e0 = P(150, -60, 190)
    pts = [h0 + (P(-200, -330, -500) - h0) * t + UP * -70 * math.sin(math.pi * t) for t in np.linspace(0, 1, 14)]
    for i in range(13):                                                      # one thread, all the way out
        fill(w, (pts[i] + pts[i + 1]) / 2, UP, pts[i + 1] - pts[i], (13, 13, np.linalg.norm(pts[i + 1] - pts[i]) * 0.92), WOOL, "one thread", 446, 1130)
    lp = P(330, -470, -800)                                                  # she got a lamp
    for i in range(7):
        fill(w, P(330, -810 + 48 * i, -640), Z, UP, (18, 18, 45), WOOD if i % 3 else W.BLUE, "a lamp", 446, 1130)
    disc(P(330, -478, -640), UP, 62, WOOD, "a lamp", 30, 12)
    for i in range(4):
        fill(w, P(330, -440 + 30 * i, -640), Z, UP + X * 0.2 * math.sin(i * 2), (40 - 10 * i, 32 - 7 * i, 30), WOOL if i % 2 == 0 else W.BLUE, "a lamp", 446, 1130)
    for i in range(-15, 16):                                                 # and they had eaten all of the pigs
        for k in range(-12, 12):
            x, z = 62 * i, 62 * k
            q = P(x, -815, z)
            if np.linalg.norm(q) < 1095 and (i // 2 + k // 2) % 2 == 0:
                fill(w, q, UP, X, (58, 12, 58), W.BLUE if (i + k) % 2 else WOOD, "the floor", 446, 1130)
    for k in range(6):                                                       # and they were all asleep
        x, z = -760 + 118 * k, -420 - 70 * k if k < 4 else -760 + 20 * k
        c = P(-780 + 105 * k, -770, -300 - 82 * k)
        d = W.unit(P(0.55, 0, 0.8 if k % 2 else -0.7))
        for i in range(6):
            fill(w, c + d * (36 * i - 90), UP, d, (74 - 6 * abs(i - 2), 56 - 5 * i, 34), (WOOL, WOOD, CLOTH)[k % 3] if i % 3 else W.BLUE, "a hundred and eight of them", 446, 1130)
        ball(c + d * 130 + UP * 6, 34, W.BLUE, "a hundred and eight of them", 24, 11, lambda q, k=k: (WOOL, WOOD, CLOTH)[k % 3] if q[1] > 0.2 else W.BLUE)
        fill(w, c - d * 20 + UP * 62, UP, np.cross(UP, d), (30, 26, 60), WOOD, "a hundred and eight of them", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "one thread", "a lamp", "and she sat there", "limb", "a hundred and eight of them", "wool", "she is making it", "threads", "some stones to pull it straight", "it is a loom", "the floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([420, -160, -1120], [360, -300, -400], 90),
    "cloth": eye([-560, 640, -980], [-120, 380, 200], 84),
    "back": eye([420, 260, 1040], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Knittingball", "membrane": "Hourglasses", "cytoplasm": ("Pappus", "even"), "sky": "Seamstress"}
FLORA = [
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Mass", 4), ("Manis", "Space", 4), ("MoonMoth", "Time", 4), ("Apteryx", "Charge", 4), ("StarMole", "Space", 4))]
HIVES = []
