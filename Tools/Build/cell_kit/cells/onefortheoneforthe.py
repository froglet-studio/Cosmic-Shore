"""It is a sheep, and it has got three bags, and they are all full.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onefortheoneforthe"
SEED = 3069
NAME = "One for the Little Boy Who Lives Down the Lane"
DESCRIPTION = "It is a black sheep, and somebody has asked it a question. And it said yes sir, yes sir. And there are three bags, and they are bigger than it is. And they are all full. And that is for the master and that is for the dame, and there is one for the little boy who lives down the lane. And it did not keep one! It has got no coat on now, and it is standing there with its knees showing. And it is a black one, and nobody wanted those. You can not dye it. You can make white wool be any colour in the world, but if it is black it is black. So they gave the farmer less for it. And you only got one now and again, and it was always a surprise, because both of its mums and dads were white. It was hiding in both of them. You have to get it off your mum and off your dad as well, and then it comes out. And that is what they call you, if you are the one in the family who is not like the rest. And I like it. Because you can see which one it is from right over the other side of the hill. And there is always one in with the others, and the farmer counts by it. If you can see all of the black ones, then you have got all of them."
SUBJECT = "Baa Baa Black Sheep, three bags full of wool, recessive black fleece, marker sheep"
ORIGIN = {
    "maker": "both of its mums and dads, and they were white",
    "today": "it has said yes sir, yes sir",
    "needs": "a coat, it has given it all away",
}
SACK, SHEEP, HILL = W.TEAMS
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


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    r2 = np.random.default_rng(4)
    R = P(640, 480, 500)                                                     # it is a black sheep
    for k, q in enumerate(W.fibonacci(170)):
        o = q * R
        if q[2] < -0.12 and np.hypot(o[0] - 20, o[1]) < 350:
            continue
        nn = W.unit(q / R)
        a, b = W.tangent_pair(nn)
        for m in range(3):                                                   # every bit of it is a curl
            for i in range(6 if m == 1 else (1 if m == 2 else 6)):
                g = math.tau * i / 6 + 0.5 * m + k
                rr = (44, 24, 0)[m]
                v = a * math.cos(g) + b * math.sin(g)
                fill(w, o + nn * (0, 26, 44)[m] + v * rr, nn * (0.5 + 0.5 * m) + v, a * -math.sin(g) + b * math.cos(g), ((30, 22, 26)[m], 13, (44, 25, 26)[m]), W.BLUE if m == 2 and k % 3 == 0 else SHEEP, "a black sheep", 424, 1172)
    h = P(-660, 330, -300)
    f = W.unit(P(-0.55, -0.12, -0.83))
    s = W.unit(np.cross(UP, f))
    u = np.cross(f, s)
    tube(w, [P(-430, 180, -160), P(-560, 270, -230), h - f * 60], [170, 140, 112], SHEEP, "a black sheep", 15, 48, None)
    for i in range(9):
        r = 122 - 7 * i
        for k in range(11):
            g = math.tau * k / 11
            v = s * math.cos(g) * 0.86 + u * math.sin(g)
            fill(w, h + f * (-60 + 40 * i) - u * 6 * i + v * r, v, f, (math.tau * r / 11 * 0.92, 15, 38), W.BLUE if i == 8 else HILL, "its face", 424, 1172)
    for m in range(2):                                                       # and it has got a very soft nose
        for i in range(1 + 6 * m):
            g = math.tau * i / 6
            fill(w, h + f * 285 - u * 48 + (s * math.cos(g) * 0.86 + u * math.sin(g)) * 38 * m, f, u, (34, 14, 34), SHEEP if m and i in (1, 2) else W.BLUE, "its face", 424, 1172)
    for q in W.fibonacci(40):
        if q @ u > 0.1:
            fill(w, h - f * 40 + u * 90 + q * P(100, 60, 100), q, W.tangent_pair(q)[0], (38, 14, 38), SHEEP, "its face", 424, 1172)
    for e in (-1, 1):
        for i in range(5):
            fill(w, h - f * 20 + s * e * (118 + 34 * i) + u * (40 - 10 * i), u + f * 0.3, s * e - u * 0.3, (62 - 9 * i, 20, 32), HILL, "its face", 424, 1172)
        fill(w, h + f * 90 + s * e * 92 + u * 44, s * e + f * 0.4, f, (32, 24, 44), W.BLUE, "its face", 424, 1172)
        fill(w, h + f * 92 + s * e * 106 + u * 44, s * e + f * 0.4, f, (13, 18, 32), SHEEP, "its face", 424, 1172)
    for x, z in ((-360, -300), (-330, 280), (380, -300), (400, 260)):        # with its knees showing
        tube(w, [P(x, -400, z), P(x * 1.02, -560, z * 1.04), P(x * 1.0, -790, z)], [58, 50, 42], HILL, "its knees", 9, 44, lambda t, g: W.BLUE if 0.85 < t < 1.15 else HILL)
        fill(w, P(x, -815, z - 14), UP, Z, (92, 28, 100), SHEEP, "its knees", 424, 1172)
    hill = lambda x, z: -842 + 0.00005 * x * z + 10 * math.sin(x / 90) + 10 * math.cos(z / 80)
    for i in range(-14, 15):
        for j in range(-14, 15):
            x, z = 56 * i, 56 * j
            if math.hypot(x, z) < 790:
                fill(w, P(x, hill(x, z), z), UP, X, (53, 11, 53), W.BLUE if (i * 5 + j * 3) % 11 == 0 else HILL, "the hill", 424, 1172)
    for k, (x, z, R2, H) in enumerate(((-230, -660, 120, 270), (90, -690, 130, 310), (400, -620, 120, 285))):      # and there are three bags, and they are all full
        c = P(x, -800, z)
        for j in range(9):
            v = (j + 0.5) / 9
            r = R2 * (0.80 + 0.32 * math.sin(math.pi * (v * 0.9 + 0.05))) * (1 if v < 0.80 else 0.72 - 1.6 * (v - 0.80))
            n = max(6, round(math.tau * r / 46))
            for i in range(n):
                g = math.tau * (i + 0.5 * (j % 2)) / n
                o = P(math.cos(g), 0, math.sin(g))
                fill(w, c + o * r + UP * H * v, o, UP, (math.tau * r / n * 0.93, 15, H / 9 * 0.92), W.BLUE if (j == 7 or (j + i) % 11 == 0) else SACK, "three bags full", 424, 1172)
        for q in W.fibonacci(22):
            if q[1] > -0.3:
                fill(w, c + UP * (H + 24) + q * P(82, 62, 82), q, W.tangent_pair(q)[0], (36, 14, 36), SHEEP, "all full", 424, 1172)
        man(w, c + P((-165, 160, 170)[k], (0, 0, 0)[k], (30, 20, 40)[k]), UP, W.unit(P(-0.2, 0, 1)) if k != 1 else W.unit(P(-0.8, 0, -0.5)), SACK, (1.35, 1.3, 0.9)[k], ((0.9, 0.9), (0.6, 0.4)), 0.5, hat=W.BLUE if k == 0 else None, part=("the master", "the dame", "the little boy")[k])
    for k in range(9):                                                       # and there is always one in with the others
        g = 0.35 + 0.33 * k
        c = P(1000 * math.cos(g) * 0.93, -560 + 90 * math.sin(k * 1.9), 930 * math.sin(g))
        if np.linalg.norm(c) > 1080:
            c *= 1080 / np.linalg.norm(c)
        for q in W.fibonacci(22):
            fill(w, c + q * P(66, 48, 50), q, W.tangent_pair(q)[0], (32, 13, 32), W.BLUE, "the others", 424, 1172)
        fill(w, c + P(-78, 26, -14), Z, X, (34, 32, 44), SHEEP, "the others", 424, 1172)
        for e in (-1, 1):
            fill(w, c + P(30 * e, -66, 0), Z, UP, (13, 13, 42), SHEEP, "the others", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the little boy", "the dame", "the master", "limb", "all full", "three bags full", "its face", "its knees", "a black sheep", "the others", "the hill")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 40, -1168], [0, -30, 0], 124),
    "face": eye([-760, 420, -960], [-560, 260, -200], 92),
    "bags": eye([240, -420, -1130], [200, -680, -600], 96),
    "side": eye([1080, 260, -360], [0, -20, 0], 106),
}
PARTS = {"nucleus": "Sheepdog", "membrane": "Barn", "cytoplasm": ("Clover", "even"), "sky": "Sierra"}
FLORA = [
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Equus", "Time", 2), ("Ichneumon", "Space", 4), ("Panorpa", "Charge", 4), ("Shieldbug", "Mass", 4), ("SwordBill", "Space", 4))]
HIVES = []
