"""It is a chair and it goes to next week.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewasonlyaminute"
SEED = 3141
NAME = "He Was Back in Time for His Dinner"
DESCRIPTION = "He had some friends round for dinner every Thursday, and he told them that he had made it. And it was a chair and it had got brass on it and a bit of crystal, and there were two levers. And they said, oh yes. And they had seen a little one of it go, and they still thought it was a trick. And the next week he was late, and he came in and he had got no shoes on, and he was all cut, and he said, save me some of that mutton. And he said he had been gone for eight days. And it was eight hundred thousand years. And there were small people and they had fruit and they did not know anything. They could not even be bothered to save somebody who was drowning. And they were scared of the dark. And there were other ones, who came up out of the wells. And I do not want to do that bit. And then he went on. He went until it all stopped, and the sun was big and red and it did not move. And there was a beach, and there were no waves. And there was a crab on it as big as a table and it was coming to see him. And it got cold and it snowed. And there was one thing, it was about as big as a football, and it was hopping. And he had only got two flowers to show them. They were in his pocket and they were squashed. And they said, they are funny ones. And he went again the day after and he said, I will be half an hour. And that was three years ago."
SUBJECT = "The Time Machine by H G Wells, Eloi and Morlocks, giant crabs under a dying red sun, two white flowers"
ORIGIN = {
    "maker": "a man who had some friends round on Thursdays",
    "today": "he has got as far as he is going to go",
    "needs": "them to believe him about the flowers",
}
BRASS, CRAB, BEACH = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for (nx, R, wd, c2) in ((P(0.42, 0.90, -0.12), 500, 62, BRASS), (P(-0.80, 0.55, -0.25), 560, 54, BRASS), (P(0.10, 0.12, -1), 628, 50, W.BLUE)):   # it had got brass on it
        ax = W.unit(nx); a, b = W.tangent_pair(ax); n = round(math.tau * R / 58)
        for i in range(n):
            g = math.tau * i / n
            v = a * math.cos(g) + b * math.sin(g)
            fill(w, v * R, v, np.cross(ax, v), (wd, 20, math.tau * R / n * 0.92), W.BLUE if (i % 6 == 0) else BRASS, "he had made it", 446, 1130)
            if i % 6 == 3:
                fill(w, v * (R + 24), v, ax, (26, 22, wd * 0.8), CRAB if c2 is BRASS else BRASS, "he had made it", 446, 1130)
    for e in (-1, 1):                                                        # it is a sort of sledge
        for i in range(24):
            z = -700 + 58 * i
            q = P(300 * e, -585 + (0.0011 * (z + 420) ** 2 if z < -420 else 0), z)
            if np.linalg.norm(q) < 1080:
                fill(w, q, UP, Z - UP * (0.6 if z < -520 else 0), (54, 26, 55), W.BLUE if i % 5 == 0 else BRASS, "a sort of sledge", 446, 1130)
        for z in (-300, 0, 300):
            rod(P(300 * e, -570, z), P(350 * e, -330, z * 0.7), 24, BRASS, "a sort of sledge", 44)
    for i in range(-4, 5):
        for z in (-250, 60, 330):
            fill(w, P(60 * i, -575, z), UP, X, (62, 22, 57), W.BLUE if i % 4 == 0 else BRASS, "a sort of sledge", 446, 1130)
    c = P(0, -560, -560)                                                     # and it was a chair
    for i in range(-2, 3):
        for j in range(3):
            fill(w, c + P(54 * i, 42, 52 * j - 60), UP, X, (49, 30, 50), CRAB, "it was a chair", 446, 1130)
    for e in (-1, 1):                                                        # there were two levers
        rod(c + P(170 * e, -10, -70), c + P(190 * e, 230, -120), 18, W.BLUE, "two levers", 42)
        ball(c + P(192 * e, 262, -128), 34, CRAB if e > 0 else BRASS, "two levers", 24, 13)
    sit(w, c + UP * 56, -Z, BEACH, 1.75, ((0.95, 0.2), (0.95, 0.2)), part="he was gone for eight days")
    dish = P(0, 40, 0)
    sun = P(560, 330, 640)                                                   # the sun was big and red and it did not move
    sn = W.unit(-sun * P(0.6, 0.2, 1))
    for m in range(8):
        r = 26 + 50 * m
        n = max(5, round(math.tau * r / 56))
        a, b = W.tangent_pair(sn)
        for i in range(n):
            g = math.tau * i / n
            v = a * math.cos(g) + b * math.sin(g)
            q = sun + v * r
            if np.linalg.norm(q) < 1085:
                fill(w, q, sn, np.cross(sn, v), (47, 20, math.tau * r / n * 0.93), W.BLUE if m == 7 and i % 2 else CRAB, "it did not move", 446, 1130)
    k0 = P(-560, -640, -430)                                                 # there was a crab as big as a table
    f = W.unit(P(0.72, 0, -0.62)); s = W.unit(np.cross(UP, f))
    for i, q in enumerate(W.fibonacci(190)):
        fill(w, k0 + f * (q @ f) * 160 + s * (q @ s) * 262 + UP * q[1] * 88, f * (q @ f) / 160 + s * (q @ s) / 262 + UP * q[1] / 88, s + UP * 0.01, (48, 17, 48), W.BLUE if q[1] < -0.4 or i % 10 == 0 else CRAB, "a crab", 446, 1130)
    for e in (-1, 1):
        for k in range(4):
            d = W.unit(s * e + f * (0.45 - 0.40 * k))
            p0 = k0 + s * e * 210 + f * (90 - 60 * k)
            tube(w, [p0, p0 + d * 130 + UP * 110, p0 + d * 235 - UP * 40, p0 + d * 265 - UP * 165], [26, 23, 18, 13], CRAB, "a crab", 6, 42, lambda t, g: W.BLUE if 0.85 < t < 1.15 else CRAB)
        p = k0 + s * e * 170 + f * 130
        q1 = p + f * 130 + s * e * 90 + UP * 60
        tube(w, [p, q1], [40, 36], CRAB, "a crab", 7, 44)
        for h in (-1, 1):
            for m in range(5):
                d = W.unit(f + UP * h * (0.62 - 0.26 * m) - s * e * 0.12 * m)
                fill(w, q1 + f * (44 + 42 * m) + UP * h * (44 + 8 * m - 4 * m * m) - s * e * 10 * m, UP * h, d, (64 - 9 * m, 32 - 3 * m, 44), W.BLUE if m == 4 else CRAB, "a crab", 446, 1130)
        rod(k0 + s * e * 60 + f * 130 + UP * 50, k0 + s * e * 72 + f * 165 + UP * 165, 14, CRAB, "it was coming to see him", 38)
        ball(k0 + s * e * 73 + f * 168 + UP * 192, 26, W.BLUE, "it was coming to see him", 19, 13)
    bl = P(420, -770, -560)                                                  # it was as big as a football and it was hopping
    ball(bl + UP * 90, 62, BEACH, "it was hopping", 32, 14)
    for k in range(5):
        a = math.tau * k / 5
        for i in range(3):
            fill(w, bl + UP * (40 - 26 * i) + P(math.cos(a), 0, math.sin(a)) * (46 + 34 * i), UP, P(math.cos(a), -0.6, math.sin(a)), (16, 13, 38), W.BLUE if i == 2 else BEACH, "it was hopping", 446, 1130)
    for (x, z) in ((170, -760), (270, -700)):                                # he had only got two flowers
        q0 = P(x, -790, z)
        for i in range(4):
            fill(w, q0 + UP * 44 * i, Z, UP + X * 0.1, (14, 13, 41), BEACH, "two flowers", 446, 1130)
        for k in range(6):
            a = math.tau * k / 6
            for i in range(2):
                fill(w, q0 + UP * (186 + 20 * i) + P(math.cos(a), 0, math.sin(a)) * (28 + 34 * i), UP - P(math.cos(a), 0, math.sin(a)) * 0.6, P(math.cos(a), 0.5, math.sin(a)), (30 - 4 * i, 12, 35), W.BLUE, "two flowers", 446, 1130)
        fill(w, q0 + UP * 196, UP, X, (26, 20, 26), CRAB, "two flowers", 446, 1130)
    for i in range(-16, 17):                                                 # there was a beach and there were no waves
        for k in range(-16, 16):
            x, z = 64 * i, 64 * k
            sea = z > 150 + 0.35 * x + 60 * math.sin(x / 200)
            q = P(x, -850 + (0 if sea else 12 * math.sin((x + 2 * z) / 60)), z)
            if np.linalg.norm(q) < 1105 and (sea or (i * 3 + k) % 5):
                fill(w, q, UP, X, (60, 13, 60), W.BLUE if (sea and k % 3) or (not sea and (i + 3 * k) % 8 == 0) else BEACH, "no waves", 446, 1130)
    for k in range(60):                                                      # and it got cold and it snowed
        a = k * W.GOLDEN; t = (k * 0.7549) % 1
        q = P(math.cos(a) * (620 + 300 * t), -500 + 1100 * ((k * 0.5698) % 1), math.sin(a) * (620 + 300 * t))
        if np.linalg.norm(q) < 1085:
            fill(w, q, P(math.sin(k), 1, math.cos(k)), X, (24, 12, 24), W.BLUE if k % 2 else BEACH, "it snowed", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was coming to see him", "he was gone for eight days", "limb", "two levers", "it was a chair", "two flowers", "it was hopping", "a crab", "he had made it", "a sort of sledge", "it did not move", "it snowed", "no waves")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "crab": eye([-300, -300, -1160], [-420, -600, -440], 90),
    "him": eye([360, -260, -1160], [0, -460, -480], 86),
    "back": eye([-620, 420, 860], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Armchair", "membrane": "Hourglasses", "cytoplasm": ("Cog", "even"), "sky": "Notgettingup"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cabbage", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Skua", "Time", 4), ("Eunice", "Mass", 4), ("FanWorm", "Space", 4), ("Goose", "Time", 5), ("Stingray", "Charge", 2))]
HIVES = []
