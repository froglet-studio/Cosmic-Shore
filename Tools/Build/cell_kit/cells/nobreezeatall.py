"""It is a bird and it is round his neck.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nobreezeatall"
SEED = 3163
NAME = "He Tells It to One in Every Three"
DESCRIPTION = "There was going to be a wedding and he was nearly in. He could hear the music. And there was an old man on the wall and he had got hold of his sleeve, and he said, there was a ship. And he could not get off him, he had one of those eyes. And they had gone down to where it is all ice, and it was green, and it was as high as the mast and it was growling. And a bird came, a big white one. And it had biscuits. And it used to come when they called it, and the ice split and there was a wind, and it came for nine nights and it sat on the ropes. And he shot it. And they said, why did you? And he never said why. And I thought that there was going to be a why and I looked back for it. And then the wind stopped. And they were there for days and days and it was like a picture of a ship. And there was water everywhere, and you can not drink it. And they hung it on him so that he would remember. And everybody died, two hundred, and he could not. And there were things in the water that he did not like, all slimy. And then he was looking at them one night, and they had got lights in them, blue and green, and he said, oh, they are nice. He did not do it on purpose. And it fell off. And the man never went to the wedding. And I think that he did it to somebody else, the next day, at a bus stop."
SUBJECT = "The Rime of the Ancient Mariner by Coleridge, albatross, becalmed ship, water snakes, wedding guest, slimy sea"
ORIGIN = {
    "maker": "a lot of ice and one biscuit",
    "today": "there is no wind and it has not come off yet",
    "needs": "to tell somebody, it does not matter who",
}
BIRD, SHIP, SNAKES = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for i, q in enumerate(W.fibonacci(420)):                                 # a big white one
        if q[2] < -0.40 and abs(q[1]) < 0.72 or q[2] > 0.86:
            continue
        fill(w, q * P(468, 520, 480), q / P(468, 520, 480), UP - q * q[1] + X * 0.01, (54, 17, 76), W.BLUE if i % 9 == 0 else BIRD, "a big white one", 446, 1130)
    tube(w, [P(30, 500, -120), P(70, 640, -190), P(190, 700, -300), P(320, 610, -430)], [92, 66, 56, 58], BIRD, "a big white one", 11, 44, lambda t, g: BIRD)
    hd = P(370, 520, -500); f = W.unit(P(0.42, -0.85, -0.32)); s = W.unit(np.cross(Z, f)); u = np.cross(f, s)
    ball(hd, 82, BIRD, "a big white one", 32, 14)
    for m in range(6):
        for i in range(6):
            g = math.tau * i / 6
            r = 44 - 5 * m
            fill(w, hd + f * (84 + 36 * m) + (s * math.cos(g) + u * math.sin(g)) * r + s * (0 if m < 4 else -16 * (m - 3)), s * math.cos(g) + u * math.sin(g), f, (r * 0.95, 15, 34), W.BLUE if m == 5 else SNAKES, "a big white one", 446, 1130)
    for e in (-1, 1):
        fill(w, hd + s * e * 78 + f * 16, s * e, f, (13, 14, 44), SHIP, "a big white one", 446, 1130)
        fill(w, hd + s * e * 80 + f * 16, s * e, u, (13, 14, 44), SHIP, "a big white one", 446, 1130)
    for e in (-1, 1):                                                        # and it was round his neck
        J = [P(430 * e, 300, -60), P(700 * e, 380, -180), P(900 * e, 60, -260), P(860 * e, -330, -250)]
        tube(w, J, [92, 74, 54, 26], BIRD, "it hung down", 10, 48, lambda t, g: W.BLUE if g % 5 == 0 else BIRD)
        for i in range(27):
            t = i / 26 * 2.95
            k = min(2, int(t)); q = J[k] * (1 - t + k) + J[k + 1] * (t - k)
            L = 260 - 40 * abs(t - 1.2) - (90 if t > 2.4 else 0)
            d = W.unit(P(-0.42 * e + 0.12 * e * t, -1, 0.10))
            for m in range(round(L / 54)):
                fill(w, q + d * (70 + 54 * m) + Z * (10 * (m % 2)), Z + X * 0.3 * e, d, (33 - 2 * m, 13, 50), W.BLUE if m == round(L / 54) - 1 or (i % 6 == 0 and m) else BIRD, "it hung down", 446, 1130)
    for i in range(-4, 5):
        for m in range(5):
            fill(w, P(30 * i * (1 + 0.32 * m), -530 - 50 * m, 60 + 22 * m), P(0, 0.3, -1), P(0.16 * i, -1, 0), (34 + 4 * m, 14, 47), W.BLUE if m == 4 else BIRD, "it hung down", 446, 1130)
    for i in range(44):                                                      # they hung it on him so that he would remember
        t = i / 43
        a = 2 * math.pi * t
        q = P(-40 + 215 * math.sin(a), 640 - 215 * (1 - math.cos(a)) * -0.0 + 170 * math.cos(a) - 40, -240 - 190 * math.sin(a / 2))
        fill(w, q, P(0, 0, -1), P(math.cos(a), -0.8 * math.sin(a), 0), (22, 22, 33), SHIP if i % 2 else W.BLUE, "they hung it on him", 446, 1130)
    sx = P(0, -740, -470)                                                    # it was like a picture of a ship
    d = W.unit(P(1, 0, -0.14)); b = np.cross(UP, d)
    for i in range(-8, 9):
        hw = 96 * (1 - (abs(i) / 9.4) ** 2.4) + 6
        for j in range(3):
            for e in (-1, 1):
                fill(w, sx + d * 52 * i + b * e * hw * (0.72 + 0.14 * j) + UP * (48 * j - 70 + 1.0 * i * i + (30 if i < -5 else 0)), b * e - UP * 0.3, d, (45, 15, 49), W.BLUE if j == 2 and i % 2 else SHIP, "a picture of a ship", 446, 1130)
        if abs(i) < 8:
            fill(w, sx + d * 52 * i + UP * (46 + 1.0 * i * i), UP, d, (hw * 1.5, 14, 48), SHIP if i % 3 else W.BLUE, "a picture of a ship", 446, 1130)
    for m, (x, h) in enumerate(((-250, 5), (10, 6), (260, 5))):
        rod(sx + d * x + UP * 60, sx + d * x + UP * (90 + 48 * h), 22, SHIP, "a picture of a ship", 46)
        for j in range(h - 2):
            for i in range(-2, 3):
                fill(w, sx + d * (x + 44 * i) + UP * (150 + 46 * j - 10 * math.cos(i * 0.8)) - b * 22, b + UP * 0.12, UP, (40, 12, 42), W.BLUE if (i + j) % 3 else SNAKES, "there was no wind", 446, 1130)
    man(w, sx - d * 345 + UP * 96, UP, W.unit(P(-0.2, 0, -1)), SNAKES, 1.05, ((0.7, 1.5), (0.7, 1.5)), 0.2, part="and he never said why")
    man(w, sx + d * 130 + UP * 62 - b * 46, UP, P(0, 0, -1), W.BLUE, 0.8, ((0.3, -0.4), (0.3, -0.4)), 0.0, part="everybody died")
    man(w, sx - d * 110 + UP * 62 - b * 46, UP, P(0, 0, -1), W.BLUE, 0.8, ((0.3, -0.4), (0.3, -0.4)), 0.0, part="everybody died")
    for (x0, z0, x1, z1, hh, R) in ((-880, -80, -520, -520, 330, 44), (880, 60, 560, -460, 360, 48), (-640, 420, -160, 700, 400, 52), (660, 480, 240, 760, 380, 48), (-930, -330, -700, -500, 170, 34)):   # and they had got lights in them
        for r3 in range(2):
            ax, az = x0 + (x1 - x0) * 0.5 * r3, z0 + (z1 - z0) * 0.5 * r3
            bx, bz = ax + (x1 - x0) * 0.5, az + (z1 - z0) * 0.5
            tube(w, [P(ax, -870, az), P(ax * 0.8 + bx * 0.2, -870 + hh * (0.9 - 0.3 * r3), az * 0.8 + bz * 0.2), P(ax * 0.2 + bx * 0.8, -870 + hh * (0.9 - 0.3 * r3), az * 0.2 + bz * 0.8), P(bx, -870, bz)], [R, R, R * 0.95, R * 0.9], SNAKES, "they had got lights in them", 9, 42, lambda t, g: W.BLUE if int(t * 6) % 3 == 0 else SNAKES)
        sh = P(x0, -870 + hh * 0.75, z0); o = W.unit(P(-0.4 * np.sign(x0), 0.1, -1))
        tube(w, [P(x0, -880, z0) + P(40, 0, 40), sh, sh + o * 90 + UP * 20], [R * 0.9, R * 0.95, R], SNAKES, "they had got lights in them", 9, 40, lambda t, g: W.BLUE if int(t * 6) % 3 == 0 else SNAKES)
        ball(sh + o * 130 + UP * 24, R * 1.35, SNAKES, "they had got lights in them", 26, 13)
        for e in (-1, 1):
            ball(sh + o * 160 + UP * 46 + np.cross(UP, o) * e * R * 0.85, 15, W.BLUE, "they had got lights in them", 13, 11)
    for i in range(-16, 17):                                                 # there was water everywhere
        for k in range(-15, 16):
            q = P(63 * i, 0, 63 * k)
            q[1] = -880 + 9 * math.sin(q[0] / 60) * math.sin(q[2] / 70)
            if np.linalg.norm(q) < 1110 and (i * 2 + 5 * k) % 7:
                fill(w, q, UP, X, (57, 13, 57), W.BLUE if (i + 3 * k) % 8 == 0 else (SHIP if (i // 3 + k // 3) % 3 else SNAKES), "there was water everywhere", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and he never said why", "everybody died", "limb", "there was no wind", "a picture of a ship", "they hung it on him", "it hung down", "a big white one", "they had got lights in them", "there was water everywhere")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "head": eye([420, 560, -1180], [260, 460, -400], 82),
    "ship": eye([-160, -420, -1260], [20, -660, -440], 88),
    "snakes": eye([-860, 80, 860], [-200, -480, 240], 100),
}
PARTS = {"nucleus": "Cupid", "membrane": "Rigging", "cytoplasm": ("Fishhook", "even"), "sky": "Heavysea"}
FLORA = [
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Skua", "Space", 4), ("Amblyrhynchus", "Mass", 4), ("Albatross", "Space", 2), ("Puffin", "Charge", 4), ("Narwhal", "Charge", 2))]
HIVES = []
