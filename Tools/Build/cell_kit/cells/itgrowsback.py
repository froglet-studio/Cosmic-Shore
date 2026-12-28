"""It is a man on a rock and there is a bird who comes every day.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itgrowsback"
SEED = 3114
NAME = "He Carried It in a Stick"
DESCRIPTION = "It was because it was cold. He had made everybody, he made them out of mud, and there was nothing left over. The others had got fur and they had got claws, and these ones had got nothing on. So he went up to where the sun gets put away. And he took a bit of it. And he hid it in a stalk, it is a plant that is all soft in the middle, and it burns inside very slowly and it does not show. And that is true, sailors did it, they took a fire from one island to another one like that. And he walked straight out with it. And they looked down that night and there were little lights on all over. And they were so cross. They put him on a mountain with a chain, and there was an eagle, and it came every day and it ate his liver. And it grew back every night. So it was never finished. And my uncle gave my auntie half of his. He did! He had it cut in half, he has got a big scar like a letter. And I said, but now you have only got a half, and he said, feel that. And it had all grown back, it took about two months. And hers did as well. So there are two whole ones now. And there is not any other bit of you that can do it. And they did not know that, when they told it, nobody could have known. They just picked the right bit."
SUBJECT = "Prometheus stealing fire in a fennel stalk, chained to the rock, eagle eating his liver, liver regeneration, living donor"
ORIGIN = {
    "maker": "mud, and it was cold",
    "today": "the bird has just come round again",
    "needs": "one night, every night",
}
ROCK, HIM, BIRD = W.TEAMS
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
    r2 = np.random.default_rng(12)
    for i, q in enumerate(W.fibonacci(620)):                                 # it is a rock
        if q[2] < 0.02 and not (q[1] < -0.62):
            continue
        r = 640 + 120 * abs(math.sin(4 * q[0] + 1)) * (0.4 + 0.6 * abs(math.sin(5 * q[1]))) + 130 * max(0, q[1])
        fill(w, q * r + Z * 60, q + 0.3 * r2.normal(size=3), W.tangent_pair(q)[0], (88, 7, 84), W.BLUE if i % 3 == 0 else ROCK, "a rock", 446, 1130)
    for i in range(48):                                                      # and it ate his liver
        a = math.tau * i / 48
        o = P(math.cos(a), math.sin(a), 0)
        for h in range(5):
            fill(w, P(o[0] * (490 + 22 * h), o[1] * (500 + 26 * h), -210 + 84 * h), o - Z * (0.7 - 0.2 * h), P(-o[1], o[0], 0), (74, 6, 62), W.BLUE if h in (0, 3) else HIM, "him", 446, 1130)
    for e in (-1, 1):                                                        # they put him on a mountain
        tube(w, [P(300 * e, 500, -90), P(520 * e, 540, -70), P(720 * e, 610, -80), P(790 * e, 760, -110)], [116, 100, 76, 54], HIM, "his arms", 12, 48, lambda t, g: W.BLUE if 1.0 < t < 1.25 or int(t * 5) % 4 == 1 else HIM)
        for i in range(-2, 3):
            fill(w, P(800 * e + 24 * i, 836, -110), -Z, UP + X * 0.12 * i, (20, 22, 62), HIM, "his arms", 446, 1130)
        for m in range(2):
            for i in range(12):
                a = math.tau * i / 12
                fill(w, P(785 * e, 700 + 34 * m, -105) + P(math.cos(a), 0, math.sin(a)) * 78, P(math.cos(a), 0, math.sin(a)), UP, (38, 20, 30), BIRD, "a chain", 446, 1130)
        for i in range(8):                                                   # with a chain
            q = P((870 + 15 * i) * e, 690 - 52 * i, -60 + 34 * i)
            for h in (-1, 1):
                fill(w, q + (X if i % 2 else Z) * 18 * h, Z if i % 2 else X, UP - 0.5 * Z, (13, 15, 50), W.BLUE if i % 3 == 0 else BIRD, "a chain", 446, 1130)
        tube(w, [P(210 * e, -520, -90), P(330 * e, -640, -260), P(300 * e, -800, -330), P(290 * e, -960, -300)], [132, 112, 88, 58], HIM, "his legs", 12, 48, lambda t, g: W.BLUE if 1.0 < t < 1.2 or int(t * 5) % 4 == 1 else HIM)
    h = P(40, 630, -330)
    f = W.unit(P(0.34, -0.42, -0.84)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    ball(h, (128, 152, 128), HIM, "his face", 38, 13)
    for e in (-1, 1):
        fill(w, h + f * 130 + s * 46 * e + u * 26, f, s, (22, 14, 40), W.BLUE, "his face", 446, 1130)
        fill(w, h + f * 132 + s * 48 * e + u * 62, f, s - u * 0.3 * e, (13, 16, 54), ROCK, "his face", 446, 1130)
    for i in range(3):
        fill(w, h + f * (142 + 4 * i) + u * (10 - 24 * i), f, u, (22 + 6 * i, 20, 23), HIM, "his face", 446, 1130)
    for i in range(42):
        a = math.pi * (i % 14) / 13
        m = i // 14
        v = s * math.cos(a) * -1 - u * math.sin(a) * 0.8
        fill(w, h + f * (96 - 26 * m) + v * (112 + 14 * m) - u * (30 + 22 * m), v + f * 0.4, -u + v * 0.3, (32, 13, 52), ROCK if (i + m) % 4 else W.BLUE, "his beard", 446, 1130)
    for q in W.fibonacci(70):
        if q @ u > 0.2 and q @ f < 0.62:
            fill(w, h + q * P(152, 178, 152), q, s + 0.4 * u, (38, 14, 46), ROCK, "his beard", 446, 1130)
    b = P(650, 40, -560)                                                     # there was an eagle
    f = W.unit(P(-0.82, -0.10, -0.32)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in W.fibonacci(130):
        fill(w, b + f * q[0] * 170 + u * q[1] * 96 + s * q[2] * 96, f * q[0] / 170 + u * q[1] / 96 + s * q[2] / 96, f + u * 0.01, (38, 14, 46), W.BLUE if q[1] < -0.55 else BIRD, "an eagle", 446, 1130)
    h2 = b + f * 196 + u * 74
    ball(h2, 66, W.BLUE, "an eagle", 30, 12)
    for i in range(5):
        fill(w, h2 + f * (66 + 22 * i) - u * (4 + 4.5 * i * i), u + f * 0.2 * i, f - u * 0.34 * i, (40 - 6 * i, 34 - 5 * i, 24), BIRD, "an eagle", 446, 1130)
    for e in (-1, 1):
        fill(w, h2 + f * 40 + s * 50 * e + u * 18, s * e + f * 0.6, f, (16, 12, 24), HIM, "an eagle", 446, 1130)
        for i in range(12):
            q = b + s * e * (70 + 40 * i) * (1.0 if e < 0 else 0.55) + u * (60 + 250 * math.sin(i * 0.16)) - f * 6 * i
            for j in range(5 if i < 9 else 4):
                fill(w, q - f * 44 * j - u * 10 * j, u - s * e * 0.4, f + s * e * -0.12 * i * 0.4, (38, 12, 43), W.BLUE if j in (2, 4) else BIRD, "its wings", 446, 1130)
        for i in range(3):
            fill(w, b + f * (40 + 20 * i) - u * (110 + 14 * i) + s * 44 * e, s, f - u * 0.6, (15, 15, 30), BIRD, "an eagle", 446, 1130)
    for i in range(-2, 3):
        for j in range(3):
            fill(w, b - f * (186 + 40 * j) + s * i * (24 + 8 * j), u, f - s * 0.14 * i, (27 + 4 * j, 11, 38), W.BLUE if j == 1 else BIRD, "an eagle", 446, 1130)
    st, sd = P(-560, -640, -560), W.unit(P(-0.25, 0.95, -0.10))              # and he hid it in a stalk
    for i in range(12):
        fill(w, st + sd * 36 * i, Z, sd, (40, 40, 33), ROCK if i % 3 else W.BLUE, "a stalk", 446, 1130)
    for m in range(6):
        for i in range(max(3, 9 - 2 * m)):
            a = math.tau * i / max(3, 9 - 2 * m) + m
            v = P(math.cos(a), 0, math.sin(a))
            fill(w, st + sd * (450 + 38 * m) + v * (52 - 9 * m), v + UP * 0.3, UP + v * 0.2 * math.sin(m * 2), (34, 13, 54), BIRD if (i + m) % 3 else W.BLUE, "a bit of it", 446, 1130)
    for k in range(9):                                                       # and there were little lights on all over
        a = math.pi * (1.0 + 0.125 * k)
        c = P(860 * math.cos(a), -740 + 90 * abs(math.cos(a)), 690 * math.sin(a) + 60)
        if abs(c[0]) < 260 and k % 2:
            continue
        for i in range(6):
            b2 = math.tau * i / 6
            fill(w, c + P(math.cos(b2), 0, math.sin(b2)) * 44, UP * 0.3 + P(math.cos(b2), 0, math.sin(b2)), UP - P(math.cos(b2), 0, math.sin(b2)), (24, 24, 58), ROCK, "little lights", 446, 1130)
        for m in range(3):
            fill(w, c + UP * (44 + 34 * m), Z, UP + X * 0.3 * math.sin(k + m), (46 - 13 * m, 40 - 11 * m, 34), BIRD, "little lights", 446, 1130)
        if k % 2 == 0:
            man(w, c + W.unit(c * P(1, 0, 1)) * -95, UP, W.unit(c * P(1, 0, 1)), HIM, 0.85, ((0.9, 0.1), (0.9, 0.2)), 0.1, part="everybody")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his face", "his beard", "an eagle", "a bit of it", "a stalk", "limb", "little lights", "everybody", "its wings", "a chain", "his arms", "his legs", "him", "a rock")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bird": eye([700, 160, -1130], [420, 60, -480], 88),
    "stick": eye([-620, -200, -1080], [-460, -420, -480], 86),
    "above": eye([420, 980, -520], [0, 60, 0], 104),
}
PARTS = {"nucleus": "Helikesit", "membrane": "Flames", "cytoplasm": ("Spark", "even"), "sky": "Forthebirds"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Ant", "Mass", 5), ("Swift", "Space", 4), ("Lantern", "Charge", 4))]
HIVES = []
