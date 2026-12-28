"""It is a queen in a parlour and there is a frog on her pillow.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youpromised"
SEED = 3071
NAME = "He Would Like to Eat Off Your Plate"
DESCRIPTION = "It is a well, and there is a gold ball at the bottom of it. And there is a girl, and she is crying. And there is a frog, and he says, what will you give me? And she says you can have my pearls. And he does not want the pearls. He says I want to sit next to you, and I want to eat off your little plate, and I want to sleep on your pillow. And she says yes yes yes. She did not mean it! And he got the ball, and she ran off home. And now it is dinner. And there is something coming up the stairs. It goes splish and it goes splash. And it is on the table. And her dad has got his crown on, and he says, did you promise? And that is all he says. So there is a frog on her plate and he is having a very nice time. And everybody thinks that she kissed him. She never did! In the real one she picked him up and she threw him at the wall as hard as she could. And that is what did it. And I said to my mum that is not a very good lesson. And she said no. But there was a man outside, and he had been so sad that he had put three iron bands round his heart so that it did not break. And they are going home, and there is a bang, and there is a bang. And it was not the wheel."
SUBJECT = "The Frog Prince Iron Henry, golden ball in the well, frog at the king's table, Brothers Grimm"
ORIGIN = {
    "maker": "a promise, and she did not mean it",
    "today": "he is on her plate, and he is having a very nice time",
    "needs": "to be thrown at a wall, as hard as you can",
}
FROG, HER, GILT = W.TEAMS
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
    f = W.unit(P(-0.05, 0.0, -1))
    R = P(560, 430, 450)                                                     # so there is a frog on her plate
    for k, q in enumerate(W.fibonacci(420)):
        o = q * R
        if q[2] < -0.1 and np.hypot(o[0], o[1] + 20) < 330 or q[1] < -0.93:
            continue
        nn = W.unit(q / R)
        spot = (math.sin(q[0] * 9 + 1) * math.cos(q[2] * 8) > 0.62) and q[1] > 0.1
        fill(w, o - UP * 30, nn, UP - nn * nn[1] + X * 0.01, (56, 15, 56), W.BLUE if q[1] < -0.35 and q[2] < 0.2 or spot else FROG, "a frog", 424, 1172)
    for e in (-1, 1):
        ec = P(255 * e, 440, -190)
        for q in W.fibonacci(90):
            slit = q[2] < -0.72 and abs(q[1]) < 0.22
            fill(w, ec + q * 122, q, W.tangent_pair(q)[0], (41, 14, 41), HER if slit else (GILT if q[2] < -0.42 else FROG), "his eyes", 424, 1172)
        tube(w, [P(420 * e, -120, 200), P(700 * e, 170, 120), P(640 * e, -160, -120), P(560 * e, -400, -260)], [150, 118, 88, 58], FROG, "his knees", 14, 48, lambda u, g: W.BLUE if 1.2 < u < 1.35 else FROG)
        for t in range(4):
            d = W.unit(P(0.55 * e * (t - 1), 0, -1))
            for i in range(5):
                fill(w, P(560 * e, -432, -290) + d * (22 + 42 * i), UP, d, (30 if i < 4 else 56, 20, 40), FROG if i < 4 else W.BLUE, "his toes", 424, 1172)
        tube(w, [P(300 * e, -60, -390), P(400 * e, -210, -540), P(290 * e, -405, -580)], [62, 52, 42], FROG, "his arms", 9, 40, None)
        for t in range(3):
            d = W.unit(P(0.6 * (t - 1) - 0.15 * e, 0, -1))
            for i in range(4):
                fill(w, P(290 * e, -428, -590) + d * (16 + 33 * i), UP, d, (22 if i < 3 else 42, 16, 31), FROG if i < 3 else W.BLUE, "his toes", 424, 1172)
    for i in range(25):                                                      # and he is having a very nice time
        g = math.pi * (1.06 + 0.88 * i / 24)
        fill(w, P(400 * math.cos(g), 170 + 190 * math.sin(g) * 0 + 230 + 60 * math.cos(2 * g) * 0 - 60 * abs(math.sin(g)), -330 - 130 * abs(math.sin(g))), Z, P(-math.sin(g), -0.35 * math.cos(g), 0), (17, 24, 50), HER, "his smile", 424, 1172)
    for m in range(8):                                                       # I want to eat off your little plate
        rr = 340 + 56 * m
        n = round(math.tau * rr / 56)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, o * rr + UP * (-462 + 0.00055 * max(0, rr - 520) ** 2), UP - o * 0.0011 * max(0, rr - 520), o, (math.tau * rr / n * 0.93, 15, 53), W.BLUE if m % 3 != 1 and m < 7 else GILT, "your little plate", 424, 1172)
    for i in range(-16, 17):                                                 # and now it is dinner
        for j in range(-16, 17):
            x, z = 56 * i, 56 * j
            rr = math.hypot(x, z)
            if rr > 900 or rr < 420:
                continue
            fill(w, P(x, -600, z), UP, X, (53, 13, 53), W.BLUE if (i % 4 == 0) != (j % 4 == 0) else HER, "the table", 424, 1172)
    bc = P(700, -390, -420)                                                  # and he got the ball
    for q in W.fibonacci(90):
        fill(w, bc + q * 128, q, W.tangent_pair(q)[0], (43, 15, 43), W.BLUE if abs(q[1]) < 0.1 else GILT, "a gold ball", 424, 1172)
    gc = P(-760, -590, 260)                                                  # and there is a girl
    gf = W.unit(P(0.8, 0, -0.6))
    man(w, gc, UP, gf, HER, 3.2, ((1.1, 1.0), (0.9, 1.2)), 0.2, part="she did not mean it")
    for m in range(6):
        r = 190 - 24 * m
        n = round(math.tau * r / 46)
        for i in range(n):
            g = math.tau * i / n
            v = P(math.cos(g), 0, math.sin(g))
            fill(w, gc + UP * (40 + 48 * m) + v * r, v + UP * 0.45, UP - v * 0.45, (math.tau * r / n * 0.92, 13, 47), W.BLUE if m == 0 else HER, "she did not mean it", 424, 1172)
    kc = P(690, -590, 400)                                                   # and her dad has got his crown on
    kf = W.unit(P(-0.75, 0, -0.65))
    man(w, kc, UP, kf, GILT, 3.7, ((0.6, 0.2), (1.2, 0.6)), 0.2, part="did you promise")
    for base, hh, col in ((gc, 3.2, GILT), (kc, 3.7, HER)):
        for i in range(12):
            g = math.tau * i / 12
            v = P(math.cos(g), 0, math.sin(g))
            for m in range(1 + 2 * (i % 2 == 0)):
                fill(w, base + UP * (hh * 208 + 27 * m) + v * hh * 23, v, UP, (hh * 11 - 9 * m, 14, 26), W.BLUE if m == 2 else col, "a crown", 424, 1172)
    for k in range(11):                                                      # it goes splish and it goes splash
        q = P(-170 + 62 * k * (1 if k % 2 else 0.7), -568, -690 - 12 * k)
        for i in range(7):
            g = math.tau * i / 7
            fill(w, q + P(24 * math.cos(g), 0, 24 * math.sin(g)), UP, P(math.cos(g), 0, math.sin(g)), (17, 9, 20), FROG, "splish", 424, 1172)
    for e in (-1, 1):                                                        # with a knife and fork
        for i in range(12):
            wd = 18 if i < 6 else (44 if e > 0 else 0)
            q = P(-60 + 0 * e, -566, 0) + P(e * 855 - 0, 0, -130 + 0) - Z * 0 + Z * (-24 * i + 120)
            if wd:
                fill(w, q, UP, Z, (wd, 13, 22), W.BLUE, "a knife and fork", 424, 1172)
            else:
                for j in (-1, 0, 1):
                    fill(w, q + X * 17 * j, UP, Z, (9, 12, 22), W.BLUE, "a knife and fork", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his eyes", "his smile", "his toes", "his arms", "a gold ball", "a crown", "did you promise", "she did not mean it", "limb", "his knees", "a frog", "splish", "a knife and fork", "your little plate", "the table")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 120, -1165], [0, -20, 0], 124),
    "him": eye([-420, 460, -1000], [0, 120, -200], 92),
    "ball": eye([640, -140, -1010], [560, -380, -300], 92),
    "above": eye([160, 1090, -330], [0, -100, 0], 106),
}
PARTS = {"nucleus": "Cakes", "membrane": "Lilypads", "cytoplasm": ("Waterside", "even"), "sky": "Windowopen"}
FLORA = [
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Crab", "Mass", 3), ("Lantern", "Charge", 3))]
HIVES = []
