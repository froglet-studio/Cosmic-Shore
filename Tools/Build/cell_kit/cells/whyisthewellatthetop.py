"""It is a hill, and they have gone up it, and there is not any reason to.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "whyisthewellatthetop"
SEED = 3052
NAME = "Why Is the Well at the Top"
DESCRIPTION = "There is a hill, and there is a well, and it is at the top. And that is what I would like to know! Water goes down. Everybody knows that. Nobody puts a well up there. So somebody has told them a lie, and they have gone all the way up with a bucket. And he is coming down it now, on his head, and he has broken his crown, and that is only the top of you, he was not a king. And she is coming after. She is all petticoats. And the bucket is coming as well, and it has got more sense than both of them, and all of the water is in the air. And my auntie lives near there. It is a real place. There is a real hill, and there is a school at the bottom, and it is a hard hill, and the water does come out at the top of it. It is a spring. It is because it is all sponge on the top and there is some clay in it, like a plate, so it can not get down. So it gets out at the side. So they were not silly! And there are some who say that it is two spots on the moon. A man on the moon ate them, and it was a boy and a girl with a pail. And if the moon gets smaller then they fall down, one of them and then the other one. And my mum put vinegar on it."
SUBJECT = "Jack and Jill tumbling down a hill with a pail, hilltop spring on a perched water table, Hjuki and Bil on the moon"
ORIGIN = {
    "maker": "some sponge, with a bit of clay in it like a plate",
    "today": "the bucket has got more sense than both of them",
    "needs": "vinegar, and brown paper",
}
HILL, WATER, THEM = W.TEAMS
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
    prof = [(-830, 780), (-700, 760), (-420, 690), (-100, 575), (200, 455), (420, 330), (560, 215), (620, 150)]
    rad = lambda y: float(np.interp(y, [a for a, _ in prof], [b for _, b in prof]))
    m = 29
    for j in range(m):                                                       # there is a hill
        y = -830 + 1450 * (j + 0.5) / m
        r = rad(y)
        sl = (rad(y + 8) - rad(y - 8)) / 16
        n = round(math.tau * r / 55)
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            o = P(math.cos(g), 0, math.sin(g))
            d = abs(((g + math.pi / 2 + math.pi) % math.tau) - math.pi)
            if d < 0.86 + 0.10 * math.sin(j * 1.3) and -270 < y < 430:       # and it is all sponge on the top
                continue
            rr = r * (1 + 0.03 * math.sin(3 * g + j * 0.4))
            path = abs(((g * 1.0 - 0.0045 * y * 1.6 + 1.2 + math.pi) % math.tau) - math.pi) < 0.16
            fill(w, o * rr + UP * y, o - UP * sl, UP + o * sl, (math.tau * r / n * 0.92, 17, 1470 / m * math.hypot(1, sl) * 0.92), W.BLUE if path else HILL, "a hill", 424, 1172)
    for k, y in enumerate((-300, -360)):                                     # and there is some clay in it, like a plate
        for r in range(8):
            rr = 330 + 52 * r
            if rr > rad(y) - 30 or rr * rr + y * y < 450 ** 2:
                continue
            n = round(math.tau * rr / 54)
            for i in range(n):
                g = math.tau * i / n
                fill(w, P(rr * math.cos(g), y - 0.00006 * (600 - rr) ** 2, rr * math.sin(g)), UP, P(math.cos(g), 0, math.sin(g)), (math.tau * rr / n * 0.92, 22, 49), W.BLUE if k else WATER, "a plate", 424, 1172)
    for k in range(120):                                                     # so it can not get down
        g = math.tau * ((k * 0.618) % 1)
        y = 470 - 760 * ((k * 0.7549) % 1)
        r = min(rad(y) - 46, 100 + 640 * ((k * 0.5698) % 1))
        q = P(r * math.cos(g), y, r * math.sin(g))
        if np.linalg.norm(q) < 446:
            q = q / np.linalg.norm(q) * 446
        for i in range(3):
            fill(w, q + UP * (17 * i - 14), P(math.cos(g), 0, math.sin(g)), UP, (26 - 8 * i, 24 - 7 * i, 16), WATER if k % 5 else W.BLUE, "drips", 424, 1172)
    wc = P(0, 640, 0)                                                        # and there is a well, and it is at the top
    for j in range(4):
        ring(w, wc + UP * 42 * j, UP, 128, 16, (30, 39), W.BLUE if j == 3 else THEM, "the well")
    for e in (-1, 1):
        for i in range(6):
            fill(w, wc + P(122 * e, 180 + 44 * i, 0), X, UP, (28, 28, 41), W.BLUE, "the well", 424, 1172)
    for e in (-1, 1):
        for i in range(4):
            for j in range(5):
                fill(w, wc + P(e * (24 + 48 * i), 480 - 34 * i, -96 + 48 * j), P(0.6 * e, 1, 0), Z, (54, 14, 45), THEM if (i + j) % 4 else W.BLUE, "the well", 424, 1172)
    for i in range(7):
        fill(w, wc + P(-100 + 34 * i, 330, 0), UP, X, (30, 30, 32), THEM, "the well", 424, 1172)
    man(w, P(-690, 150, -480), W.unit(P(-0.62, -0.76, -0.1)), W.unit(P(-0.5, 0.35, -0.8)), THEM, 2.0, ((0.9, 0.9), (-0.5, 0.9)), 0.9, part="on his head")          # and he is coming down it now
    cr = P(-690, 150, -480) + W.unit(P(-0.62, -0.76, -0.1)) * 440
    for i in range(9):                                                       # and he has broken his crown
        d = W.fibonacci(9)[i]
        for m2 in range(2):
            fill(w, cr + d * (52 + 34 * m2), W.tangent_pair(d)[0], d, (13, 13, 27), W.BLUE, "his crown", 424, 1172)
    jc = P(560, 120, -520)                                                   # she is all petticoats
    ju, jf = W.unit(P(0.55, 0.45, -0.7)), W.unit(P(0.6, -0.7, 0))
    man(w, jc, ju, jf, THEM, 1.8, ((0.8, 0.95), (0.3, 1.0)), 0.7, part="coming after")
    s = np.cross(ju, W.unit(jf - ju * (jf @ ju)))
    f2 = np.cross(s, ju)
    for m2 in range(4):
        r = (46 + 19 * m2) * 1.7
        n = round(math.tau * r / 40)
        for i in range(n):
            g = math.tau * i / n
            v = f2 * math.cos(g) + s * math.sin(g)
            fill(w, jc + ju * (104 - 19 * m2) * 1.8 + v * r, v + ju * 0.6, ju - v * 0.6, (math.tau * r / n * 0.9, 13, 40), W.BLUE if m2 % 2 else THEM, "petticoats", 424, 1172)
    bc = P(-160, 250, -760)                                                  # and the bucket is coming as well
    ax = W.unit(P(-0.85, 0.15, -0.5))
    x, y0 = W.tangent_pair(ax)
    for m2 in range(5):
        r = 58 + 9 * m2
        for i in range(11):
            g = math.tau * i / 11
            o = x * math.cos(g) + y0 * math.sin(g)
            fill(w, bc + ax * (30 * m2) + o * r, o - ax * 0.3, ax + o * 0.3, (math.tau * r / 11 * 0.9, 14, 28), W.BLUE if m2 in (1, 4) else THEM, "the bucket", 424, 1172)
    for k in range(64):                                                      # and all of the water is in the air
        v = (k + 0.5) / 64
        q = bc + ax * (150 + 420 * v) + P(60 * math.sin(k * 2.4) * (0.3 + v), 120 * math.sin(math.pi * v * 0.9) - 260 * v * v + 50 * math.cos(k * 1.7) * v, 70 * math.cos(k * 2.4) * v)
        sz = 40 - 22 * v
        fill(w, q, W.unit(P(math.sin(k), 1, 0)), ax + UP * (0.5 - v), (sz, sz * 0.7, sz * 1.3), W.BLUE if k % 4 == 0 else WATER, "in the air", 424, 1172)
    for k in range(3):                                                       # and the water does come out at the top of it
        g = 0.5 + 1.0 * k
        for i in range(20):
            y = -330 - 25 * i
            r = rad(y) * 1.03 + 26
            g2 = g + 0.05 * math.sin(i * 0.8)
            fill(w, P(r * math.cos(g2), y, r * math.sin(g2)), P(math.cos(g2), 0.3, math.sin(g2)), P(-0.3 * math.cos(g2), 1, -0.3 * math.sin(g2)), (54 - 0.8 * i, 17, 25), W.BLUE if i % 4 == 0 else WATER, "a spring", 424, 1172)
    for k in range(13):                                                      # and there is a school at the bottom
        g = math.tau * k / 13 + 0.24
        o = P(math.cos(g), 0, math.sin(g))
        t = P(-o[2], 0, o[0])
        c = o * 850 - UP * 700
        if o[2] < -0.9:
            continue
        for i in range(-1, 2):
            for j in range(2 + k % 2):
                fill(w, c + t * 48 * i + UP * 50 * j, o, UP, (45, 84, 47), THEM if (i + j) % 2 else W.BLUE, "the village", 424, 1172)
        for e in (-1, 1):
            for i in range(-1, 2):
                fill(w, c + t * 48 * i + o * 24 * e + UP * (50 * (2 + k % 2) + 4), UP + o * 0.8 * e, t, (62, 13, 46), HILL, "the village", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his crown", "on his head", "coming after", "limb", "petticoats", "the bucket", "in the air", "the well", "a plate", "drips", "a spring", "a hill", "the village")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 60, -1165], [0, 0, 0], 122),
    "jack": eye([-1010, 420, -640], [-560, 0, -400], 88),
    "well": eye([420, 980, -480], [0, 640, 0], 96),
    "behind": eye([300, -160, 1090], [0, -100, 0], 110),
}
PARTS = {"nucleus": "Pumice", "membrane": "Drizzle", "cytoplasm": ("Drop", "even"), "sky": "Foothills"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clubmoss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Otter", "Mass", 2), ("Heron", "Charge", 4), ("Podiceps", "Time", 4), ("Argyroneta", "Space", 4), ("Ankylosaur", "Time", 2))]
HIVES = []
