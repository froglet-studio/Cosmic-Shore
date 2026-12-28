"""It is a skull on a stick and it is the only light that there is.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "askthedollfirst"
SEED = 3165
NAME = "It Was Only Looking at Two of Them"
DESCRIPTION = "Her mum gave her a doll, and she said, keep it in your pocket, and do not show anybody, and if it all goes wrong then give it something to eat. And then she died. And there was a stepmother, and there were two sisters, and one night they let all of the candles go out on purpose. And they said, go and get a light, from the witch. And she went. And the doll's eyes were like two candles, and it said, go on then. And the fence was made of bones and it had skulls on the top. And the witch gave her jobs, she had to pick all of the black bits out of the wheat, and the doll did it. The doll always did it. And the witch said, how did you do all of that? And she did not say about the doll. She only said, my mum's blessing. And the witch said, I do not want any of that in here, and she pushed her out, and she gave her a skull off the fence with the eyes lit up. And she was going to throw it in the hedge. And it said, do not throw me. And she took it home. And it looked at the stepmother, and it looked at the sisters, and it would not stop looking. They hid and it still looked. And in the morning there were only three little heaps. And it never even looked at her once. I have got something in my pocket and I am not telling you what. My nan said that it is better if you do not."
SUBJECT = "Vasilisa the Beautiful, doll in her pocket, Baba Yaga's fence of bones, skull lantern with burning eyes"
ORIGIN = {
    "maker": "a fence, and before that it was somebody",
    "today": "it has seen the stepmother",
    "needs": "to go home and be put on the step",
}
SKULL, DOLL, HOUSE = W.TEAMS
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
    def hole(q):                                                             # it was only looking at two of them
        for e in (-1, 1):
            if q[2] < 0 and ((q[0] - 0.40 * e) / 0.27) ** 2 + ((q[1] - 0.16) / 0.25) ** 2 < 1:
                return True
        return q[2] < 0 and -0.42 < q[1] < -0.13 and abs(q[0]) < 0.17 * (0.1 - q[1]) / 0.4 + 0.02
    A = P(500, 520, 540)
    for i, q in enumerate(W.fibonacci(560)):
        if q[1] < -0.36 and (q[2] < 0.3 or q[1] < -0.62) or hole(q):
            continue
        fill(w, q * A, q / A, UP - q * q[1] + X * 0.01, (56, 18, 60), W.BLUE if i % 13 == 0 else SKULL, "it is a skull", 446, 1130)
    for e in (-1, 1):
        for i in range(18):                                                  # its eyes were lit up
            g = math.tau * i / 18
            fill(w, P(e * 205 + 148 * math.cos(g), 84 + 138 * math.sin(g), -468 + 40 * abs(math.cos(g))), P(math.cos(g) * 0.6, math.sin(g) * 0.6, -1), P(-math.sin(g), math.cos(g), 0), (36, 34, 48), HOUSE if i % 6 else W.BLUE, "its eyes were lit up", 446, 1130)
        for i in range(5):
            fill(w, P(e * (440 + 14 * i), -90 - 42 * i, -200 + 40 * i), P(e, 0, -0.5), UP, (90, 30, 40), W.BLUE if i == 2 else SKULL, "it is a skull", 446, 1130)
    for i in range(13):                                                      # and it had got all of its teeth
        a = math.pi * (0.16 + 0.68 * i / 12)
        o = P(math.cos(a), 0, -math.sin(a))
        r = 455
        for m in range(2):
            fill(w, o * r + UP * (-236 - 46 * m), o, UP, (74 - 8 * m, 28, 44), W.BLUE if m else SKULL, "all of its teeth", 446, 1130)
            fill(w, o * (r + 6) + UP * (-392 - 44 * m), o, UP, (74, 28, 42), SKULL if m else W.BLUE, "all of its teeth", 446, 1130)
        if 1 < i < 11:
            fill(w, o * (r - 10) + UP * -478, o - UP * 0.7, UP, (74, 28, 46), SKULL, "all of its teeth", 446, 1130)
    rod(P(0, -470, 0), P(0, -890, 0), 58, HOUSE, "it is on a stick", 50, 4)
    g0 = P(-250, -872, -330)                                                 # she had to go and get a light
    man(w, g0, UP, W.unit(P(0.8, 0, -0.1)), DOLL, 2.1, ((1.4, 0.35), (1.35, -0.25)), 0.3, part="go and get a light")
    for m in range(5):
        r = 62 + 17 * m
        for i in range(11):
            a = math.tau * i / 11
            v = P(math.cos(a), 0, math.sin(a))
            fill(w, g0 + UP * (222 - 44 * m) + v * r, v, UP, (math.tau * r / 11 * 0.9, 13, 41), W.BLUE if (m + i) % 4 == 0 else DOLL, "go and get a light", 446, 1130)
    d0 = P(300, -800, -600)                                                  # keep it in your pocket
    hd = sit(w, d0, P(-0.25, 0, -1), DOLL, 1.9, ((0.4, 0.9), (0.4, 0.9)), "keep it in your pocket")
    for e in (-1, 1):
        ball(hd + P(e * 30, 12, -56), 17, HOUSE, "keep it in your pocket", 14, 12)
        for m in range(4):
            fill(w, hd + P(e * (62 + 10 * m), -10 - 30 * m, 6), P(e, 0, -0.3), UP, (26, 24, 27), HOUSE if m % 2 else W.BLUE, "keep it in your pocket", 446, 1130)
    for i in range(12):
        a = math.tau * i / 12
        v = P(math.cos(a), 0, math.sin(a))
        fill(w, hd + UP * 34 + v * 58, v + UP, UP - v, (30, 16, 44), HOUSE if i % 3 else W.BLUE, "keep it in your pocket", 446, 1130)
    for k in range(17):                                                      # the fence was made of bones
        a = math.pi * (-0.17 + 1.34 * k / 16)
        o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a))
        b = o * 860
        H = 430 + 60 * (k % 2)
        rod(b - UP * 620, b + UP * (-620 + H), 34, HOUSE, "the fence was made of bones", 52, 5)
        for e in (-1, 1):
            ball(b + UP * (-616 + H) + t * 22 * e, 27, W.BLUE, "the fence was made of bones", 24, 13)
        for y in (-520, -360):
            for i in range(4):
                fill(w, o * 850 + t * (40 + 40 * i) + UP * (y + 10 * math.sin(i + k)), o, t, (28, 22, 38), HOUSE if (i + k) % 3 else W.BLUE, "the fence was made of bones", 446, 1130)
        s0 = b + UP * (-540 + H + 20); n = -o
        for q in W.fibonacci(38):                                            # and it had skulls on the top
            if q @ n > 0.45 and abs(abs(q @ t) - 0.42) < 0.24 and -0.15 < q[1] < 0.35:
                continue
            if q[1] > -0.65:
                fill(w, s0 + q * P(62, 70, 62), q, UP - q * q[1] + X * 0.01, (32, 13, 34), SKULL if k % 2 else HOUSE, "skulls on the top", 446, 1130)
        for i in range(-1, 2):
            fill(w, s0 + n * 52 + t * 24 * i - UP * 66, n, UP, (20, 14, 28), W.BLUE, "skulls on the top", 446, 1130)
    for k, (x, z) in enumerate(((-560, -480), (-400, -640), (-620, -250))):  # there were only three little heaps
        for m in range(4):
            r = 88 - 24 * m
            for i in range(max(3, 12 - 3 * m)):
                a = math.tau * i / max(3, 12 - 3 * m) + m
                v = P(math.cos(a), 0, math.sin(a))
                fill(w, P(x, -838 + 24 * m, z) + v * r, v + UP * 0.8, UP - v, (40, 16, 34), W.BLUE if (i + m) % 3 == 0 else HOUSE, "three little heaps", 446, 1130)
    for i in range(-15, 16):
        for k in range(-14, 14):
            q = P(64 * i, -876, 64 * k)
            if np.linalg.norm(q) < 1100 and (i * i + 2 * k) % 5:
                fill(w, q, UP, X, (59, 14, 59), W.BLUE if (i + 3 * k) % 9 == 0 else DOLL, "the floor", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "its eyes were lit up", "keep it in your pocket", "go and get a light", "limb", "all of its teeth", "it is a skull", "it is on a stick", "skulls on the top", "three little heaps", "the fence was made of bones", "the floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "doll": eye([120, -520, -1220], [120, -700, -440], 88),
    "face": eye([-420, 160, -1120], [0, 0, -200], 96),
    "fence": eye([420, 360, 1020], [0, -240, 0], 104),
}
PARTS = {"nucleus": "Lamp", "membrane": "Bats", "cytoplasm": ("Bone", "even"), "sky": "Nowherefast"}
FLORA = [
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("BarnOwl", "Space", 4), ("Duskbat", "Mass", 4), ("StarMole", "Charge", 4), ("Ichneumon", "Time", 4), ("Anglerfish", "Charge", 2))]
HIVES = []
